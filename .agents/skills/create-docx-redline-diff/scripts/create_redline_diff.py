#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import difflib
import hashlib
import json
import re
import sys
import unicodedata
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

try:
    from lxml import etree
except ImportError as exc:  # pragma: no cover - environment-specific failure
    raise SystemExit("Missing dependency: lxml is required") from exc


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14_NS = "http://schemas.microsoft.com/office/word/2010/wordml"
XML_NS = "http://www.w3.org/XML/1998/namespace"
W = f"{{{W_NS}}}"
W14 = f"{{{W14_NS}}}"
NS = {"w": W_NS}
TEXT_PART_RE = re.compile(
    r"^word/(document|footnotes|endnotes|header\d+|footer\d+)\.xml$"
)
TOKEN_RE = re.compile(r"\s+|[^\W_]+(?:[-'][^\W_]+)*|_+|[^\w\s]", re.UNICODE)
CITATION_CANDIDATE_RE = re.compile(
    r"\([^()\n]*?\b(?:18|19|20)\d{2}[a-z]?\b[^()\n]*?\)", re.IGNORECASE
)
CITATION_MARKERS = (
    "citation",
    "csl_citation",
    "zotero",
    "mendeley",
    "endnote",
    "en.cite",
    "en.reflist",
)
TOP_LEVEL_PARAGRAPH_PARENTS = {"body", "hdr", "ftr", "footnote", "endnote"}
PARAGRAPH_PAIR_THRESHOLD = 0.5
MIN_ALIGNMENT_CONFIDENCE = 0.5
UNSAFE_TAGS = {
    "altChunk",
    "bookmarkEnd",
    "bookmarkStart",
    "commentRangeEnd",
    "commentRangeStart",
    "commentReference",
    "customXml",
    "drawing",
    "endnoteReference",
    "fldSimple",
    "footnoteReference",
    "hyperlink",
    "object",
    "permEnd",
    "permStart",
    "smartTag",
}


class RedlineError(RuntimeError):
    code = "RedlineError"


class InputError(RedlineError):
    code = "InputError"


class StructuralMismatch(RedlineError):
    code = "StructuralMismatch"


class CitationProtected(RedlineError):
    code = "CitationProtected"


class UnsupportedMarkup(RedlineError):
    code = "UnsupportedMarkup"


class ValidationFailed(RedlineError):
    code = "ValidationFailed"


@dataclass
class Token:
    value: str
    rpr: etree._Element | None = None
    citation: etree._Element | None = None

    @property
    def is_citation(self) -> bool:
        return self.citation is not None


@dataclass
class CitationMatch:
    index: int
    original: etree._Element
    original_display: str
    revised_display: str | None
    status: str
    start: int | None
    end: int | None
    score: float

    def as_report(self, part: str, paragraph_index: int) -> dict[str, object]:
        return {
            "part": part,
            "paragraph_index": paragraph_index,
            "citation_index": self.index,
            "status": self.status,
            "original_display": self.original_display,
            "revised_display": self.revised_display,
            "match_score": round(self.score, 3),
        }


@dataclass
class CitationPlan:
    matches: list[CitationMatch]
    original_field_count: int
    revised_field_count: int
    extra_revised_fields: int

    @property
    def unresolved(self) -> list[CitationMatch]:
        return [match for match in self.matches if match.status == "unmatched"]

    @property
    def conflicts(self) -> list[CitationMatch]:
        return [
            match
            for match in self.matches
            if match.status in {"content-changed", "formatting-changed"}
        ]


def w_el(name: str, **attrs: str) -> etree._Element:
    return etree.Element(W + name, attrs)


def set_w_attr(el: etree._Element, name: str, value: str) -> None:
    el.set(W + name, value)


def local_name(el: etree._Element) -> str:
    return etree.QName(el).localname


def paragraph_alignment_id(p: etree._Element) -> str | None:
    return p.get(W14 + "paraId")


def accepted_text(el: etree._Element) -> str:
    parts: list[str] = []
    for node in el.iter():
        name = local_name(node)
        ancestors = {local_name(a) for a in node.iterancestors()}
        if name == "t" and "del" not in ancestors:
            parts.append(node.text or "")
        elif name == "tab" and "del" not in ancestors:
            parts.append("\t")
        elif name in {"br", "cr"} and "del" not in ancestors:
            parts.append("\n")
    return "".join(parts)


def revision_view_text(el: etree._Element, accept: bool) -> str:
    parts: list[str] = []
    for node in el.iter():
        name = local_name(node)
        ancestors = {local_name(a) for a in node.iterancestors()}
        in_ins = "ins" in ancestors
        in_del = "del" in ancestors
        if name == "t":
            if (accept and not in_del) or (not accept and not in_ins and not in_del):
                parts.append(node.text or "")
        elif name == "delText" and not accept and in_del:
            parts.append(node.text or "")
        elif name == "tab":
            if (accept and not in_del) or (not accept and not in_ins):
                parts.append("\t")
        elif name in {"br", "cr"}:
            if (accept and not in_del) or (not accept and not in_ins):
                parts.append("\n")
    return "".join(parts)


def citation_metadata(el: etree._Element) -> str:
    values: list[str] = []
    if local_name(el) == "fldSimple":
        values.extend(str(v) for v in el.attrib.values())
    for node in el.iter():
        name = local_name(node)
        if name in {"tag", "alias", "dataBinding", "instrText"}:
            values.extend(str(v) for v in node.attrib.values())
            if node.text:
                values.append(node.text)
    return " ".join(values).lower()


def is_citation_container(el: etree._Element) -> bool:
    name = local_name(el)
    if name not in {"sdt", "fldSimple"}:
        return False
    metadata = citation_metadata(el)
    return any(marker in metadata for marker in CITATION_MARKERS)


def top_level_citations(p: etree._Element) -> list[etree._Element]:
    result: list[etree._Element] = []
    for el in p.iter():
        if not is_citation_container(el):
            continue
        if any(is_citation_container(a) for a in el.iterancestors() if a is not p):
            continue
        result.append(el)
    return result


def canonical_fragment(el: etree._Element) -> bytes:
    clone = copy.deepcopy(el)
    for node in clone.iter():
        for attr in list(node.attrib):
            if etree.QName(attr).localname.startswith("rsid"):
                del node.attrib[attr]
    return etree.tostring(clone, method="c14n", with_comments=False)


def citation_digest(el: etree._Element) -> str:
    return hashlib.sha256(canonical_fragment(el)).hexdigest()


def normalize_citation_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).lower()
    normalized = normalized.replace("’", "'").replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", normalized).strip()


def citation_core(text: str) -> str:
    match = CITATION_CANDIDATE_RE.search(text)
    return match.group(0) if match else text.strip()


def citation_author_tokens(text: str) -> set[str]:
    before_year = re.split(r"\b(?:18|19|20)\d{2}[a-z]?\b", text, maxsplit=1)[0]
    words = {
        word.lower()
        for word in re.findall(r"[^\W\d_]{2,}", before_year, flags=re.UNICODE)
    }
    return words - {"and", "et", "al", "the", "de", "van", "von"}


def citation_similarity(original_display: str, revised_core: str) -> float:
    original_core = citation_core(original_display)
    original_norm = normalize_citation_text(original_core)
    revised_norm = normalize_citation_text(revised_core)
    if original_norm == revised_norm:
        return 1.0
    authors_old = citation_author_tokens(original_core)
    authors_new = citation_author_tokens(revised_core)
    if authors_old and authors_new and not authors_old.intersection(authors_new):
        return 0.0
    return difflib.SequenceMatcher(a=original_norm, b=revised_norm, autojunk=False).ratio()


def expand_candidate_span(
    paragraph_text: str,
    start: int,
    end: int,
    original_display: str,
) -> tuple[int, int]:
    core = citation_core(original_display)
    core_pos = original_display.find(core)
    prefix = original_display[:core_pos] if core_pos >= 0 else ""
    suffix = original_display[core_pos + len(core) :] if core_pos >= 0 else ""

    expanded_start = start
    if prefix and prefix.isspace():
        while expanded_start > 0 and paragraph_text[expanded_start - 1].isspace():
            expanded_start -= 1

    expanded_end = end
    if suffix:
        if suffix.isspace():
            while expanded_end < len(paragraph_text):
                char = paragraph_text[expanded_end]
                if char.isalnum() or char in "([\"'":
                    break
                expanded_end += 1
        else:
            punctuation = suffix.rstrip()
            if paragraph_text.startswith(punctuation, expanded_end):
                expanded_end += len(punctuation)
            if suffix[-1:].isspace():
                while expanded_end < len(paragraph_text) and paragraph_text[
                    expanded_end
                ].isspace():
                    expanded_end += 1
    return expanded_start, expanded_end


def classify_citation_match(original_display: str, revised_display: str) -> str:
    if normalize_citation_text(original_display) == normalize_citation_text(revised_display):
        return "unchanged"
    if normalize_citation_text(citation_core(original_display)) == normalize_citation_text(
        citation_core(revised_display)
    ):
        return "formatting-changed"
    return "content-changed"


def plan_citation_preservation(
    original_p: etree._Element,
    revised_p: etree._Element,
) -> CitationPlan:
    original_citations = top_level_citations(original_p)
    revised_citations = top_level_citations(revised_p)
    revised_text = accepted_text(revised_p)
    candidates = list(CITATION_CANDIDATE_RE.finditer(revised_text))
    matches: list[CitationMatch] = []
    candidate_cursor = 0

    for index, citation in enumerate(original_citations):
        original_display = accepted_text(citation)
        best_index: int | None = None
        best_score = 0.0
        for candidate_index in range(candidate_cursor, len(candidates)):
            candidate = candidates[candidate_index]
            score = citation_similarity(original_display, candidate.group(0))
            if score > best_score:
                best_score = score
                best_index = candidate_index
            if score == 1.0:
                break

        if best_index is None or best_score < 0.55:
            matches.append(
                CitationMatch(
                    index=index,
                    original=citation,
                    original_display=original_display,
                    revised_display=None,
                    status="unmatched",
                    start=None,
                    end=None,
                    score=best_score,
                )
            )
            continue

        candidate = candidates[best_index]
        start, end = expand_candidate_span(
            revised_text, candidate.start(), candidate.end(), original_display
        )
        revised_display = revised_text[start:end]
        matches.append(
            CitationMatch(
                index=index,
                original=citation,
                original_display=original_display,
                revised_display=revised_display,
                status=classify_citation_match(original_display, revised_display),
                start=start,
                end=end,
                score=best_score,
            )
        )
        candidate_cursor = best_index + 1

    return CitationPlan(
        matches=matches,
        original_field_count=len(original_citations),
        revised_field_count=len(revised_citations),
        extra_revised_fields=max(0, len(revised_citations) - len(original_citations)),
    )


def has_unwrapped_citation_field(p: etree._Element) -> bool:
    instruction = " ".join(p.xpath(".//w:instrText/text()", namespaces=NS)).lower()
    return any(marker in instruction for marker in CITATION_MARKERS)


def containing_run_properties(node: etree._Element) -> etree._Element | None:
    run = node if local_name(node) == "r" else next(
        (a for a in node.iterancestors() if local_name(a) == "r"), None
    )
    if run is None:
        return None
    rpr = run.find("w:rPr", NS)
    return copy.deepcopy(rpr) if rpr is not None else None


def tokenise_text(text: str, rpr: etree._Element | None) -> list[Token]:
    return [Token(m.group(0), copy.deepcopy(rpr)) for m in TOKEN_RE.finditer(text)]


def paragraph_tokens(
    p: etree._Element,
    citation_mode: str,
    citation_markers: list[str],
) -> list[Token]:
    tokens: list[Token] = []
    citation_index = 0

    def walk(node: etree._Element) -> None:
        nonlocal citation_index
        if is_citation_container(node) and citation_mode == "preserve":
            if citation_index >= len(citation_markers):
                raise CitationProtected("Citation field could not be assigned a stable marker")
            marker = citation_markers[citation_index]
            citation_index += 1
            tokens.append(Token(marker, citation=copy.deepcopy(node)))
            return

        name = local_name(node)
        if name == "t":
            ancestors = {local_name(a) for a in node.iterancestors()}
            if "del" not in ancestors:
                tokens.extend(tokenise_text(node.text or "", containing_run_properties(node)))
            return
        if name == "tab":
            tokens.append(Token("\t", containing_run_properties(node)))
            return
        if name in {"br", "cr"}:
            tokens.append(Token("\n", containing_run_properties(node)))
            return
        for child in node:
            walk(child)

    for child in p:
        if local_name(child) != "pPr":
            walk(child)
    return tokens


def find_token_subsequence(
    haystack: list[Token],
    needle_values: list[str],
    start: int,
) -> tuple[int, int] | None:
    if not needle_values:
        return None
    values = [token.value for token in haystack]
    limit = len(values) - len(needle_values) + 1
    for index in range(start, max(start, limit)):
        if values[index : index + len(needle_values)] == needle_values:
            return index, index + len(needle_values)
    return None


def revised_tokens_with_citation_markers(
    revised_p: etree._Element,
    plan: CitationPlan,
    markers: list[str],
) -> list[Token]:
    plain_tokens = paragraph_tokens(revised_p, "include", [])
    result: list[Token] = []
    cursor = 0
    for match, marker in zip(plan.matches, markers):
        if match.revised_display is None:
            raise CitationProtected(
                f"Citation field {match.index + 1} could not be matched to revised text"
            )
        needle_values = [
            token.value for token in tokenise_text(match.revised_display, rpr=None)
        ]
        span = find_token_subsequence(plain_tokens, needle_values, cursor)
        if span is None:
            raise CitationProtected(
                f"Citation field {match.index + 1} matched during preflight but its token range "
                "could not be resolved"
            )
        start, end = span
        result.extend(plain_tokens[cursor:start])
        result.append(Token(marker, citation=copy.deepcopy(match.original)))
        cursor = end
    result.extend(plain_tokens[cursor:])
    return result


def effective_target_text(revised_text: str, plan: CitationPlan) -> str:
    result = revised_text
    resolved = [
        match
        for match in plan.matches
        if match.start is not None and match.end is not None
    ]
    for match in reversed(resolved):
        result = (
            result[: match.start]
            + match.original_display
            + result[match.end :]
        )
    return result


def format_signature(rpr: etree._Element | None) -> bytes:
    return b"" if rpr is None else etree.tostring(rpr, method="c14n")


def append_run_content(
    run: etree._Element,
    value: str,
    text_tag: str,
) -> None:
    if value == "\t":
        run.append(w_el("tab"))
    elif value == "\n":
        run.append(w_el("br"))
    else:
        text = w_el(text_tag)
        if value[:1].isspace() or value[-1:].isspace():
            text.set(f"{{{XML_NS}}}space", "preserve")
        text.text = value
        run.append(text)


def append_text_run(
    parent: etree._Element,
    value: str,
    text_tag: str,
    rpr: etree._Element | None,
) -> None:
    if not value:
        return
    run = w_el("r")
    if rpr is not None:
        run.append(copy.deepcopy(rpr))
    append_run_content(run, value, text_tag)
    parent.append(run)


def append_format_revision_run(
    parent: etree._Element,
    tokens: list[Token],
    text_tag: str,
    revised_rpr: etree._Element | None,
    original_rpr: etree._Element | None,
    revision_id: int,
    author: str,
    date: str,
) -> int:
    """Append one run whose current properties have a tracked old value.

    Word stores a formatting revision as ``w:rPrChange`` inside the current
    run properties.  The properties nested in ``w:rPrChange`` are the
    rejected/original value; the surrounding ``w:rPr`` is the accepted/new
    value.  Keeping both values in the run is important for italic,
    superscript, subscript, and combinations of direct run formatting.
    """
    if not tokens:
        return revision_id
    if any(token.is_citation for token in tokens):
        raise CitationProtected("A formatting change crosses a protected citation boundary")

    run = w_el("r")
    current_rpr = copy.deepcopy(revised_rpr) if revised_rpr is not None else w_el("rPr")
    change = w_el("rPrChange")
    set_w_attr(change, "id", str(revision_id))
    set_w_attr(change, "author", author)
    set_w_attr(change, "date", date)
    change.append(copy.deepcopy(original_rpr) if original_rpr is not None else w_el("rPr"))
    current_rpr.append(change)
    run.append(current_rpr)
    for token in tokens:
        append_run_content(run, token.value, text_tag)
    parent.append(run)
    return revision_id + 1


def append_plain_tokens(parent: etree._Element, tokens: Iterable[Token], text_tag: str) -> None:
    buffered: list[str] = []
    current_rpr: etree._Element | None = None
    current_sig: bytes | None = None

    def flush() -> None:
        nonlocal buffered
        if buffered:
            append_text_run(parent, "".join(buffered), text_tag, current_rpr)
            buffered = []

    for token in tokens:
        if token.is_citation:
            flush()
            parent.append(copy.deepcopy(token.citation))
            current_rpr = None
            current_sig = None
            continue
        sig = format_signature(token.rpr)
        if token.value in {"\t", "\n"} or (current_sig is not None and sig != current_sig):
            flush()
        if token.value in {"\t", "\n"}:
            append_text_run(parent, token.value, text_tag, token.rpr)
            current_rpr = None
            current_sig = None
            continue
        if current_sig is None:
            current_rpr = token.rpr
            current_sig = sig
        buffered.append(token.value)
    flush()


def append_equal_tokens_with_formatting(
    parent: etree._Element,
    original_tokens: list[Token],
    revised_tokens: list[Token],
    revision_id: int,
    author: str,
    date: str,
) -> int:
    """Append equal text while tracking direct run-property changes."""
    if len(original_tokens) != len(revised_tokens):
        raise ValidationFailed("Equal token ranges have different lengths")

    index = 0
    while index < len(original_tokens):
        old_token = original_tokens[index]
        new_token = revised_tokens[index]
        if old_token.value != new_token.value:
            raise ValidationFailed("Equal token ranges contain different text")

        if old_token.is_citation or new_token.is_citation:
            if not old_token.is_citation or not new_token.is_citation:
                raise CitationProtected("A formatting change crosses a protected citation boundary")
            parent.append(copy.deepcopy(old_token.citation))
            index += 1
            continue

        old_signature = format_signature(old_token.rpr)
        new_signature = format_signature(new_token.rpr)
        end = index + 1
        while end < len(original_tokens):
            old_next = original_tokens[end]
            new_next = revised_tokens[end]
            if old_next.value != new_next.value or old_next.is_citation or new_next.is_citation:
                break
            if (
                format_signature(old_next.rpr) != old_signature
                or format_signature(new_next.rpr) != new_signature
            ):
                break
            end += 1

        if old_signature == new_signature:
            append_plain_tokens(parent, original_tokens[index:end], "t")
        else:
            revision_id = append_format_revision_run(
                parent,
                revised_tokens[index:end],
                "t",
                new_token.rpr,
                old_token.rpr,
                revision_id,
                author,
                date,
            )
        index = end
    return revision_id


def paragraph_formatting_changed(
    original_p: etree._Element,
    revised_p: etree._Element,
) -> bool:
    """Return whether shared visible text has different direct run properties."""
    original_tokens = paragraph_tokens(original_p, "include", [])
    revised_tokens = paragraph_tokens(revised_p, "include", [])
    matcher = difflib.SequenceMatcher(
        a=[token.value for token in original_tokens],
        b=[token.value for token in revised_tokens],
        autojunk=False,
    )
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag != "equal":
            continue
        for old, new in zip(original_tokens[i1:i2], revised_tokens[j1:j2]):
            if (
                not old.is_citation
                and not new.is_citation
                and format_signature(old.rpr) != format_signature(new.rpr)
            ):
                return True
    return False


def append_revision(
    parent: etree._Element,
    kind: str,
    tokens: list[Token],
    revision_id: int,
    author: str,
    date: str,
) -> int:
    if not tokens:
        return revision_id
    if any(token.is_citation for token in tokens):
        raise CitationProtected("A text change crosses a protected citation boundary")
    wrapper = w_el(kind)
    set_w_attr(wrapper, "id", str(revision_id))
    set_w_attr(wrapper, "author", author)
    set_w_attr(wrapper, "date", date)
    append_plain_tokens(wrapper, tokens, "delText" if kind == "del" else "t")
    parent.append(wrapper)
    return revision_id + 1


def boundary_bookmarks(
    p: etree._Element,
) -> tuple[list[etree._Element], list[etree._Element]]:
    content = [child for child in p if local_name(child) != "pPr"]
    direct_bookmarks = [
        child
        for child in content
        if local_name(child) in {"bookmarkStart", "bookmarkEnd"}
    ]
    all_bookmarks = p.xpath(".//w:bookmarkStart | .//w:bookmarkEnd", namespaces=NS)
    starts = [child for child in content if local_name(child) == "bookmarkStart"]
    ends = [child for child in content if local_name(child) == "bookmarkEnd"]
    text_positions = [
        index
        for index, child in enumerate(content)
        if child.xpath(".//w:t | .//w:tab | .//w:br | .//w:cr", namespaces=NS)
    ]
    if (
        starts
        and len(direct_bookmarks) == len(all_bookmarks)
        and text_positions
        and all(content.index(start) < text_positions[0] for start in starts)
        and all((start.get(W + "name") or "").startswith("_Toc") for start in starts)
    ):
        return starts, ends

    non_bookmark_positions = [
        index
        for index, child in enumerate(content)
        if local_name(child) not in {"bookmarkStart", "bookmarkEnd"}
    ]
    if not non_bookmark_positions:
        return [], []
    first = non_bookmark_positions[0]
    last = non_bookmark_positions[-1]
    leading = [
        child
        for index, child in enumerate(content)
        if index < first and local_name(child) in {"bookmarkStart", "bookmarkEnd"}
    ]
    trailing = [
        child
        for index, child in enumerate(content)
        if index > last and local_name(child) in {"bookmarkStart", "bookmarkEnd"}
    ]
    return leading, trailing


def paragraph_risky_markup(p: etree._Element, citation_mode: str) -> list[str]:
    risky: set[str] = set()
    citation_nodes = set(top_level_citations(p))
    leading_bookmarks, trailing_bookmarks = boundary_bookmarks(p)
    safe_bookmarks = set(leading_bookmarks + trailing_bookmarks)
    allow_unwrapped_citation = citation_mode == "include" and has_unwrapped_citation_field(p)
    for el in p.iter():
        name = local_name(el)
        if name in {"ins", "del", "moveFrom", "moveTo", "rPrChange", "pPrChange"}:
            risky.add("pre-existing revision")
        elif name == "sdt" and el not in citation_nodes:
            risky.add("non-citation content control")
        elif (
            name == "instrText"
            and not any(c in el.iterancestors() for c in citation_nodes)
            and not allow_unwrapped_citation
        ):
            risky.add("unsupported field code")
        elif name in UNSAFE_TAGS and el not in safe_bookmarks and el not in citation_nodes and not any(
            c in el.iterancestors() for c in citation_nodes
        ):
            risky.add(name)
    return sorted(risky)


def rebuild_paragraph(
    original_p: etree._Element,
    revised_p: etree._Element,
    citation_mode: str,
    citation_conflicts: str,
    revision_id: int,
    author: str,
    date: str,
) -> tuple[int, int, int, str, list[dict[str, object]]]:
    markers: list[str] = []
    plan = plan_citation_preservation(original_p, revised_p)
    skipped_citation_changes: list[dict[str, object]] = []

    if citation_mode == "preserve":
        if has_unwrapped_citation_field(original_p) or has_unwrapped_citation_field(revised_p):
            raise CitationProtected(
                "A citation uses an unwrapped complex field that cannot be preserved safely"
            )
        if plan.unresolved:
            raise CitationProtected(
                f"{len(plan.unresolved)} original citation field(s) could not be matched to "
                "revised display text"
            )
        if plan.extra_revised_fields:
            raise CitationProtected(
                f"The revised paragraph contains {plan.extra_revised_fields} new citation "
                "field(s) that do not exist in the original"
            )
        if plan.conflicts and citation_conflicts == "error":
            changes = "; ".join(
                f"{match.original_display.strip()} -> "
                f"{(match.revised_display or '').strip()}"
                for match in plan.conflicts[:3]
            )
            raise CitationProtected(
                f"{len(plan.conflicts)} citation display change(s) require a decision: {changes}"
            )
        markers = [f"\ufdd0CITATION:{idx}\ufdd1" for idx in range(len(plan.matches))]
        skipped_citation_changes = [
            {
                "citation_index": match.index,
                "status": match.status,
                "original_display": match.original_display,
                "revised_display": match.revised_display,
            }
            for match in plan.conflicts
        ]

    risky = set(paragraph_risky_markup(original_p, citation_mode)) | set(
        paragraph_risky_markup(revised_p, citation_mode)
    )
    if risky:
        raise UnsupportedMarkup("Changed paragraph contains: " + ", ".join(sorted(risky)))

    original_tokens = paragraph_tokens(original_p, citation_mode, markers)
    if citation_mode == "preserve":
        revised_tokens = revised_tokens_with_citation_markers(revised_p, plan, markers)
        target_text = effective_target_text(accepted_text(revised_p), plan)
    else:
        revised_tokens = paragraph_tokens(revised_p, citation_mode, markers)
        target_text = accepted_text(revised_p)
    matcher = difflib.SequenceMatcher(
        a=[token.value for token in original_tokens],
        b=[token.value for token in revised_tokens],
        autojunk=False,
    )

    leading_bookmarks, trailing_bookmarks = boundary_bookmarks(original_p)
    leading_copies = [copy.deepcopy(bookmark) for bookmark in leading_bookmarks]
    trailing_copies = [copy.deepcopy(bookmark) for bookmark in trailing_bookmarks]
    ppr = original_p.find("w:pPr", NS)
    ppr_copy = copy.deepcopy(ppr) if ppr is not None else None
    for child in list(original_p):
        original_p.remove(child)
    if ppr_copy is not None:
        original_p.append(ppr_copy)
    for bookmark in leading_copies:
        original_p.append(bookmark)

    insertions = 0
    deletions = 0
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        old = original_tokens[i1:i2]
        new = revised_tokens[j1:j2]
        if tag == "equal":
            revision_id = append_equal_tokens_with_formatting(
                original_p,
                old,
                new,
                revision_id,
                author,
                date,
            )
        elif tag == "delete":
            revision_id = append_revision(original_p, "del", old, revision_id, author, date)
            deletions += 1
        elif tag == "insert":
            revision_id = append_revision(original_p, "ins", new, revision_id, author, date)
            insertions += 1
        elif tag == "replace":
            revision_id = append_revision(original_p, "del", old, revision_id, author, date)
            revision_id = append_revision(original_p, "ins", new, revision_id, author, date)
            deletions += 1
            insertions += 1
    for bookmark in trailing_copies:
        original_p.append(bookmark)
    return revision_id, insertions, deletions, target_text, skipped_citation_changes


def paragraph_similarity(a: str, b: str) -> float:
    if a == b:
        return 1.0
    matcher = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    if matcher.real_quick_ratio() < PARAGRAPH_PAIR_THRESHOLD:
        return 0.0
    if matcher.quick_ratio() < PARAGRAPH_PAIR_THRESHOLD:
        return 0.0
    return matcher.ratio()


def pair_replace_block(
    old_texts: list[str],
    new_texts: list[str],
    old_offset: int,
    new_offset: int,
    old_ids: list[str | None] | None = None,
    new_ids: list[str | None] | None = None,
) -> list[tuple[str, int | None, int | None]]:
    m, n = len(old_texts), len(new_texts)
    sims = [
        [
            (
                1.0
                if old_ids is not None
                and new_ids is not None
                and old_ids[i] is not None
                and old_ids[i] == new_ids[j]
                else paragraph_similarity(old_texts[i], new_texts[j])
            )
            for j in range(n)
        ]
        for i in range(m)
    ]
    score = [[0.0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            best = max(score[i - 1][j], score[i][j - 1])
            if sims[i - 1][j - 1] >= PARAGRAPH_PAIR_THRESHOLD:
                best = max(best, score[i - 1][j - 1] + sims[i - 1][j - 1])
            score[i][j] = best

    ops: list[tuple[str, int | None, int | None]] = []
    i, j = m, n
    while i > 0 or j > 0:
        if (
            i > 0
            and j > 0
            and sims[i - 1][j - 1] >= PARAGRAPH_PAIR_THRESHOLD
            and score[i][j] == score[i - 1][j - 1] + sims[i - 1][j - 1]
        ):
            ops.append(("match", old_offset + i - 1, new_offset + j - 1))
            i -= 1
            j -= 1
        elif i > 0 and score[i][j] == score[i - 1][j]:
            ops.append(("delete", old_offset + i - 1, None))
            i -= 1
        else:
            ops.append(("insert", None, new_offset + j - 1))
            j -= 1
    ops.reverse()
    return ops


def align_paragraphs(
    old_texts: list[str],
    new_texts: list[str],
    old_ids: list[str | None] | None = None,
    new_ids: list[str | None] | None = None,
) -> list[tuple[str, int | None, int | None]]:
    matcher = difflib.SequenceMatcher(a=old_texts, b=new_texts, autojunk=False)
    ops: list[tuple[str, int | None, int | None]] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            ops.extend(("match", i1 + k, j1 + k) for k in range(i2 - i1))
        elif tag == "delete":
            ops.extend(("delete", i, None) for i in range(i1, i2))
        elif tag == "insert":
            ops.extend(("insert", None, j) for j in range(j1, j2))
        else:
            ops.extend(
                pair_replace_block(
                    old_texts[i1:i2],
                    new_texts[j1:j2],
                    i1,
                    j1,
                    old_ids[i1:i2] if old_ids is not None else None,
                    new_ids[j1:j2] if new_ids is not None else None,
                )
            )

    # Equal paragraph counts can still hide offsetting insertions and deletions.
    # Prefer the structural alignment when it is reliable, but retain the
    # established positional behavior for a complete same-size rewrite where
    # no paragraph pair reaches the similarity threshold.
    if len(old_texts) == len(new_texts):
        summary = alignment_summary(ops, len(old_texts), len(new_texts))
        if summary["confidence"] < MIN_ALIGNMENT_CONFIDENCE:
            return [("match", i, i) for i in range(len(old_texts))]
    return ops


def alignment_summary(
    ops: list[tuple[str, int | None, int | None]], n_old: int, n_new: int
) -> dict[str, object]:
    matched = sum(1 for kind, _, _ in ops if kind == "match")
    deleted = sum(1 for kind, _, _ in ops if kind == "delete")
    inserted = sum(1 for kind, _, _ in ops if kind == "insert")
    denominator = max(n_old, n_new)
    confidence = matched / denominator if denominator else 1.0
    return {
        "original_paragraphs": n_old,
        "revised_paragraphs": n_new,
        "matched": matched,
        "deleted": deleted,
        "inserted": inserted,
        "confidence": round(confidence, 3),
    }


def paragraph_container_key(p: etree._Element) -> tuple[tuple[str, str | int], ...]:
    parent = p.getparent()
    if parent is None:
        return (("missing-parent", 0),)

    chain: list[tuple[str, str | int]] = []
    node: etree._Element | None = parent
    while node is not None:
        name = local_name(node)
        if name in TOP_LEVEL_PARAGRAPH_PARENTS:
            identity: str | int = node.get(W + "id", 0)
            chain.append((name, identity))
            break
        ancestor = node.getparent()
        if ancestor is None:
            chain.append((name, 0))
            break
        same_name = [child for child in ancestor if local_name(child) == name]
        chain.append((name, same_name.index(node)))
        node = ancestor
    chain.reverse()
    return tuple(chain)


def enforce_alignment(
    part_name: str,
    ops: list[tuple[str, int | None, int | None]],
    summary: dict[str, object],
    old_paragraphs: list[etree._Element],
    new_paragraphs: list[etree._Element],
) -> None:
    if summary["confidence"] < MIN_ALIGNMENT_CONFIDENCE:
        raise StructuralMismatch(
            f"Paragraph alignment confidence too low in {part_name}: "
            f"{summary['confidence']} < {MIN_ALIGNMENT_CONFIDENCE} "
            f"(matched {summary['matched']} paragraphs of "
            f"{summary['original_paragraphs']} original / "
            f"{summary['revised_paragraphs']} revised). Verify that the correct "
            "original manuscript was selected."
        )
    olds = [i for _, i, _ in ops if i is not None]
    news = [j for _, _, j in ops if j is not None]
    if olds != list(range(summary["original_paragraphs"])) or news != list(
        range(summary["revised_paragraphs"])
    ):
        raise ValidationFailed(
            f"Paragraph alignment did not cover {part_name} monotonically"
        )
    for kind, i, j in ops:
        if kind != "match":
            continue
        if paragraph_container_key(old_paragraphs[i]) != paragraph_container_key(
            new_paragraphs[j]
        ):
            raise StructuralMismatch(
                f"Aligned paragraphs cross structural containers in {part_name}: "
                f"original paragraph {i}, revised paragraph {j}"
            )


def is_top_level_paragraph(p: etree._Element) -> bool:
    parent = p.getparent()
    return parent is not None and local_name(parent) in TOP_LEVEL_PARAGRAPH_PARENTS


def top_level_block(p: etree._Element) -> etree._Element | None:
    node = p
    parent = node.getparent()
    while parent is not None:
        if local_name(parent) in TOP_LEVEL_PARAGRAPH_PARENTS:
            return node
        node = parent
        parent = node.getparent()
    return None


def find_top_level_parent(
    root: etree._Element, key: tuple[str, str | int]
) -> etree._Element | None:
    name, identity = key
    candidates = [root, *root.iterdescendants()]
    for candidate in candidates:
        if local_name(candidate) != name:
            continue
        candidate_identity: str | int = candidate.get(W + "id", 0)
        if candidate_identity == identity:
            return candidate
    return None


def has_section_properties(p: etree._Element) -> bool:
    return p.find("w:pPr/w:sectPr", NS) is not None


def check_whole_paragraph_revision(
    p: etree._Element, role: str, citation_mode: str
) -> None:
    risky = paragraph_risky_markup(p, citation_mode)
    if risky:
        raise UnsupportedMarkup(f"{role} paragraph contains: " + ", ".join(risky))
    if has_section_properties(p):
        raise UnsupportedMarkup(f"{role} paragraph defines a section break")
    if not is_top_level_paragraph(p):
        raise UnsupportedMarkup(
            f"{role} paragraph is nested inside a table or text box; only top-level "
            "paragraphs can be added or removed as whole-paragraph revisions"
        )
    if citation_mode == "preserve" and (
        top_level_citations(p) or has_unwrapped_citation_field(p)
    ):
        raise CitationProtected(
            f"A {role.lower()} paragraph contains citation fields; preserve mode cannot "
            "add or remove citation fields as part of whole-paragraph revisions"
        )


def add_paragraph_mark_revision(
    p: etree._Element, kind: str, revision_id: int, author: str, date: str
) -> int:
    ppr = p.find("w:pPr", NS)
    if ppr is None:
        ppr = w_el("pPr")
        p.insert(0, ppr)
    rpr = ppr.find("w:rPr", NS)
    if rpr is None:
        rpr = w_el("rPr")
        anchor = ppr.find("w:sectPr", NS)
        if anchor is None:
            anchor = ppr.find("w:pPrChange", NS)
        if anchor is not None:
            anchor.addprevious(rpr)
        else:
            ppr.append(rpr)
    revision = w_el(kind)
    set_w_attr(revision, "id", str(revision_id))
    set_w_attr(revision, "author", author)
    set_w_attr(revision, "date", date)
    rpr.insert(0, revision)
    return revision_id + 1


def mark_paragraph_deleted(
    p: etree._Element,
    citation_mode: str,
    revision_id: int,
    author: str,
    date: str,
) -> int:
    check_whole_paragraph_revision(p, "Deleted", citation_mode)
    tokens = paragraph_tokens(p, "include", [])
    ppr = p.find("w:pPr", NS)
    ppr_copy = copy.deepcopy(ppr) if ppr is not None else None
    for child in list(p):
        p.remove(child)
    if ppr_copy is not None:
        p.append(ppr_copy)
    revision_id = append_revision(p, "del", tokens, revision_id, author, date)
    return add_paragraph_mark_revision(p, "del", revision_id, author, date)


def build_inserted_paragraph(
    revised_p: etree._Element,
    citation_mode: str,
    revision_id: int,
    author: str,
    date: str,
) -> tuple[etree._Element, int]:
    check_whole_paragraph_revision(revised_p, "Inserted", citation_mode)
    p = w_el("p")
    ppr = revised_p.find("w:pPr", NS)
    if ppr is not None:
        p.append(copy.deepcopy(ppr))
    tokens = paragraph_tokens(revised_p, "include", [])
    revision_id = append_revision(p, "ins", tokens, revision_id, author, date)
    revision_id = add_paragraph_mark_revision(p, "ins", revision_id, author, date)
    return p, revision_id


def generated_paragraph_mark_kind(
    p: etree._Element, first_revision_id: int
) -> str | None:
    for kind in ("ins", "del"):
        revision = p.find(f"w:pPr/w:rPr/w:{kind}", NS)
        if revision is None:
            continue
        try:
            if int(revision.get(W + "id", "-1")) >= first_revision_id:
                return kind
        except ValueError:
            continue
    return None


def revision_view_paragraph_records(
    root: etree._Element, accept: bool, first_revision_id: int
) -> list[tuple[tuple[tuple[str, str | int], ...], str]]:
    records: list[tuple[tuple[tuple[str, str | int], ...], str]] = []
    for p in root.xpath("//w:p", namespaces=NS):
        mark = generated_paragraph_mark_kind(p, first_revision_id)
        if (accept and mark == "del") or (not accept and mark == "ins"):
            continue
        records.append((paragraph_container_key(p), revision_view_text(p, accept)))
    return records


def ensure_track_revisions(settings_xml: bytes) -> bytes:
    root = etree.fromstring(settings_xml)
    if root.find("w:trackRevisions", NS) is None:
        root.insert(0, w_el("trackRevisions"))
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes")


def validate_docx_path(path: Path, role: str) -> None:
    if path.suffix.lower() != ".docx":
        raise InputError(f"{role} must be a .docx file: {path}")
    if not path.is_file():
        raise InputError(f"{role} does not exist: {path}")
    if not zipfile.is_zipfile(path):
        raise InputError(f"{role} is not a valid OOXML ZIP package: {path}")


def read_package(path: Path) -> tuple[list[zipfile.ZipInfo], dict[str, bytes]]:
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        return infos, {info.filename: archive.read(info.filename) for info in infos}


def text_parts(parts: dict[str, bytes]) -> list[str]:
    return sorted(name for name in parts if TEXT_PART_RE.match(name))


def max_revision_id(parts: dict[str, bytes]) -> int:
    maximum = 0
    for name, data in parts.items():
        if not name.endswith(".xml"):
            continue
        try:
            root = etree.fromstring(data)
        except etree.XMLSyntaxError:
            continue
        for el in root.xpath("//*[@w:id]", namespaces=NS):
            try:
                maximum = max(maximum, int(el.get(W + "id")))
            except (TypeError, ValueError):
                pass
    return maximum


def write_package(
    output: Path,
    infos: list[zipfile.ZipInfo],
    original_parts: dict[str, bytes],
    replacements: dict[str, bytes],
) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name(output.name + ".tmp")
    try:
        with zipfile.ZipFile(temp, "w") as archive:
            for info in infos:
                # Reusing source ZipInfo objects also reuses stale producer
                # metadata, including malformed Zip64 and NTFS extra records.
                clean = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                clean.external_attr = info.external_attr
                clean.compress_type = (
                    zipfile.ZIP_STORED
                    if info.compress_type == zipfile.ZIP_STORED
                    else zipfile.ZIP_DEFLATED
                )
                archive.writestr(
                    clean,
                    replacements.get(info.filename, original_parts[info.filename]),
                )
        temp.replace(output)
    finally:
        if temp.exists():
            temp.unlink()


def preflight_documents(original: Path, revised: Path) -> dict[str, object]:
    validate_docx_path(original, "original")
    validate_docx_path(revised, "revised")
    _, original_parts = read_package(original)
    _, revised_parts = read_package(revised)
    original_text_parts = text_parts(original_parts)
    revised_text_parts = text_parts(revised_parts)
    if original_text_parts != revised_text_parts:
        raise StructuralMismatch(
            "Text-bearing package parts differ: "
            f"original={original_text_parts}, revised={revised_text_parts}"
        )

    counts = {
        "unchanged": 0,
        "formatting-changed": 0,
        "content-changed": 0,
        "unmatched": 0,
    }
    original_fields = 0
    revised_fields = 0
    extra_revised_fields = 0
    changed_paragraph_count = 0
    formatting_changed_paragraph_count = 0
    paragraph_count = 0
    unwrapped_paragraphs: list[dict[str, object]] = []
    citation_details: list[dict[str, object]] = []
    unsupported_changed_paragraphs: list[dict[str, object]] = []

    part_alignments: list[dict[str, object]] = []
    inserted_paragraph_count = 0
    deleted_paragraph_count = 0
    for part_name in original_text_parts:
        old_root = etree.fromstring(original_parts[part_name])
        new_root = etree.fromstring(revised_parts[part_name])
        old_paragraphs = old_root.xpath("//w:p", namespaces=NS)
        new_paragraphs = new_root.xpath("//w:p", namespaces=NS)
        old_texts = [accepted_text(p) for p in old_paragraphs]
        new_texts = [accepted_text(p) for p in new_paragraphs]
        ops = align_paragraphs(
            old_texts,
            new_texts,
            [paragraph_alignment_id(p) for p in old_paragraphs],
            [paragraph_alignment_id(p) for p in new_paragraphs],
        )
        summary = alignment_summary(ops, len(old_paragraphs), len(new_paragraphs))
        enforce_alignment(
            part_name, ops, summary, old_paragraphs, new_paragraphs
        )
        part_alignments.append({"part": part_name, **summary})
        paragraph_count += len(old_paragraphs)

        for kind, i, j in ops:
            if kind == "match":
                old_p = old_paragraphs[i]
                new_p = new_paragraphs[j]
                text_changed = old_texts[i] != new_texts[j]
                formatting_changed = paragraph_formatting_changed(old_p, new_p)
                if text_changed or formatting_changed:
                    changed_paragraph_count += 1
                    if formatting_changed:
                        formatting_changed_paragraph_count += 1
                    risky = sorted(
                        set(paragraph_risky_markup(old_p, "include"))
                        | set(paragraph_risky_markup(new_p, "include"))
                    )
                    if risky:
                        unsupported_changed_paragraphs.append(
                            {
                                "part": part_name,
                                "paragraph_index": i,
                                "markup": risky,
                            }
                        )
                plan = plan_citation_preservation(old_p, new_p)
                original_fields += plan.original_field_count
                revised_fields += plan.revised_field_count
                extra_revised_fields += plan.extra_revised_fields
                for match in plan.matches:
                    counts[match.status] += 1
                    citation_details.append(match.as_report(part_name, i))
                if has_unwrapped_citation_field(old_p) or has_unwrapped_citation_field(
                    new_p
                ):
                    unwrapped_paragraphs.append(
                        {"part": part_name, "paragraph_index": i}
                    )
            elif kind == "delete":
                old_p = old_paragraphs[i]
                check_whole_paragraph_revision(old_p, "Deleted", "include")
                changed_paragraph_count += 1
                deleted_paragraph_count += 1
                removed = len(top_level_citations(old_p))
                original_fields += removed
                counts["unmatched"] += removed
                if has_unwrapped_citation_field(old_p):
                    unwrapped_paragraphs.append(
                        {"part": part_name, "paragraph_index": i, "role": "deleted"}
                    )
            else:
                new_p = new_paragraphs[j]
                check_whole_paragraph_revision(new_p, "Inserted", "include")
                changed_paragraph_count += 1
                inserted_paragraph_count += 1
                added = len(top_level_citations(new_p))
                revised_fields += added
                extra_revised_fields += added
                if has_unwrapped_citation_field(new_p):
                    unwrapped_paragraphs.append(
                        {
                            "part": part_name,
                            "revised_paragraph_index": j,
                            "role": "inserted",
                        }
                    )

    if unsupported_changed_paragraphs:
        samples = "; ".join(
            f"{item['part']} paragraph {item['paragraph_index']}: "
            f"{', '.join(item['markup'])}"
            for item in unsupported_changed_paragraphs[:5]
        )
        raise UnsupportedMarkup(
            f"{len(unsupported_changed_paragraphs)} changed paragraph(s) contain "
            f"unsupported markup. {samples}"
        )

    conflict_count = counts["formatting-changed"] + counts["content-changed"]
    preserve_possible = (
        counts["unmatched"] == 0
        and extra_revised_fields == 0
        and not unwrapped_paragraphs
    )
    if not preserve_possible:
        preserve_option = "unavailable"
    elif conflict_count:
        preserve_option = "available-with-held-differences"
    else:
        preserve_option = "available"

    return {
        "status": "ok",
        "mode": "preflight",
        "original": str(original),
        "revised": str(revised),
        "structure_compatible": True,
        "paragraph_count": paragraph_count,
        "changed_paragraph_count": changed_paragraph_count,
        "formatting_changed_paragraph_count": formatting_changed_paragraph_count,
        "inserted_paragraph_count": inserted_paragraph_count,
        "deleted_paragraph_count": deleted_paragraph_count,
        "paragraph_alignment": {
            "min_confidence": MIN_ALIGNMENT_CONFIDENCE,
            "parts": part_alignments,
        },
        "citation_summary": {
            "original_field_count": original_fields,
            "revised_field_count": revised_fields,
            "matched_unchanged": counts["unchanged"],
            "formatting_changes": counts["formatting-changed"],
            "content_changes": counts["content-changed"],
            "unmatched_original_fields": counts["unmatched"],
            "extra_revised_fields": extra_revised_fields,
            "unwrapped_complex_field_paragraphs": len(unwrapped_paragraphs),
            "preserve_possible": preserve_possible,
            "requires_user_decision": False,
            "recommendation": "include",
            "preserve_option": preserve_option,
        },
        "citation_details": citation_details,
        "unwrapped_citation_paragraphs": unwrapped_paragraphs,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a granular tracked-changes DOCX from original and revised DOCX files."
    )
    parser.add_argument("original", type=Path)
    parser.add_argument("revised", type=Path)
    parser.add_argument("--preflight", action="store_true", help="Inspect without writing a DOCX")
    parser.add_argument("--output", type=Path)
    author_group = parser.add_mutually_exclusive_group()
    author_group.add_argument(
        "--author",
        help="Explicit Word revision display name",
    )
    author_group.add_argument(
        "--word-user-name",
        help="Word user name obtained by the caller through a read-only query",
    )
    parser.add_argument(
        "--citation-fields",
        choices=("preserve", "include"),
        default="include",
        help="Preserve citation fields or include their display text in the diff",
    )
    parser.add_argument(
        "--citation-conflicts",
        choices=("error", "keep-original"),
        default="error",
        help="What to do when revised citation display text differs in preserve mode",
    )
    parser.add_argument("--report", type=Path, help="Optional JSON validation report")
    return parser.parse_args()


def run(args: argparse.Namespace) -> dict[str, object]:
    original = args.original.expanduser().resolve()
    revised = args.revised.expanduser().resolve()
    if args.output is None:
        raise InputError("--output is required unless --preflight is used")
    output = args.output.expanduser().resolve()
    validate_docx_path(original, "original")
    validate_docx_path(revised, "revised")
    if output in {original, revised}:
        raise InputError("--output must differ from both input paths")
    if args.author is not None:
        author = args.author.strip()
        author_source = "explicit"
    elif args.word_user_name is not None:
        author = args.word_user_name.strip()
        author_source = "word-user-name"
    else:
        raise InputError(
            "A revision author is required: pass the value returned by Word through "
            "--word-user-name, or use --author after an explicit user override."
        )
    if not author:
        raise InputError("The revision author name must not be empty")

    infos, original_parts = read_package(original)
    _, revised_parts = read_package(revised)
    original_text_parts = text_parts(original_parts)
    revised_text_parts = text_parts(revised_parts)
    if original_text_parts != revised_text_parts:
        raise StructuralMismatch(
            "Text-bearing package parts differ: "
            f"original={original_text_parts}, revised={revised_text_parts}"
        )

    replacements: dict[str, bytes] = {}
    revision_id = max_revision_id(original_parts) + 1
    started_revision_id = revision_id
    changed_paragraphs: list[dict[str, object]] = []
    insertion_groups = 0
    deletion_groups = 0
    formatting_revision_groups = 0
    formatting_changed_paragraph_count = 0
    accepted_matches_revised = True
    skipped_citation_changes: list[dict[str, object]] = []
    citation_fields_touched = False
    date = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    part_alignments: list[dict[str, object]] = []
    inserted_paragraph_count = 0
    deleted_paragraph_count = 0
    for part_name in original_text_parts:
        old_root = etree.fromstring(original_parts[part_name])
        new_root = etree.fromstring(revised_parts[part_name])
        old_paragraphs = old_root.xpath("//w:p", namespaces=NS)
        new_paragraphs = new_root.xpath("//w:p", namespaces=NS)
        old_texts = [accepted_text(p) for p in old_paragraphs]
        new_texts = [accepted_text(p) for p in new_paragraphs]
        effective_new_texts = list(new_texts)
        ops = align_paragraphs(
            old_texts,
            new_texts,
            [paragraph_alignment_id(p) for p in old_paragraphs],
            [paragraph_alignment_id(p) for p in new_paragraphs],
        )
        summary = alignment_summary(ops, len(old_paragraphs), len(new_paragraphs))
        enforce_alignment(
            part_name, ops, summary, old_paragraphs, new_paragraphs
        )
        part_alignments.append({"part": part_name, **summary})

        part_changed = False
        last_anchor: etree._Element | None = None
        for op_index, (kind, i, j) in enumerate(ops):
            if kind == "match":
                old_p = old_paragraphs[i]
                new_p = new_paragraphs[j]
                last_anchor = old_p
                old_text = old_texts[i]
                new_text = new_texts[j]
                formatting_changed = paragraph_formatting_changed(old_p, new_p)
                if old_text == new_text and not formatting_changed:
                    continue
                if formatting_changed:
                    formatting_changed_paragraph_count += 1

                citation_fields_touched = citation_fields_touched or bool(
                    top_level_citations(old_p)
                    or top_level_citations(new_p)
                    or has_unwrapped_citation_field(old_p)
                    or has_unwrapped_citation_field(new_p)
                )

                formatting_before = len(
                    old_p.xpath(".//w:rPrChange", namespaces=NS)
                )
                revision_id, ins, dels, effective_target, skipped = rebuild_paragraph(
                    old_p,
                    new_p,
                    args.citation_fields,
                    args.citation_conflicts,
                    revision_id,
                    author,
                    date,
                )
                formatting_groups = len(
                    old_p.xpath(".//w:rPrChange", namespaces=NS)
                ) - formatting_before
                formatting_revision_groups += formatting_groups
                effective_new_texts[j] = effective_target
                accepted = revision_view_text(old_p, accept=True)
                rejected = revision_view_text(old_p, accept=False)
                if accepted != effective_target or rejected != old_text:
                    raise ValidationFailed(
                        f"Revision-view mismatch in {part_name} paragraph {i}: "
                        f"accepted={accepted == effective_target}, "
                        f"rejected={rejected == old_text}"
                    )
                for item in skipped:
                    skipped_citation_changes.append(
                        {"part": part_name, "paragraph_index": i, **item}
                    )
                insertion_groups += ins
                deletion_groups += dels
                changed_paragraphs.append(
                    {
                        "part": part_name,
                        "op": "changed",
                        "paragraph_index": i,
                        "revised_paragraph_index": j,
                        "insertions": ins,
                        "deletions": dels,
                        "formatting_changes": formatting_groups,
                    }
                )
                part_changed = True
            elif kind == "delete":
                old_p = old_paragraphs[i]
                citation_fields_touched = citation_fields_touched or bool(
                    top_level_citations(old_p) or has_unwrapped_citation_field(old_p)
                )
                revision_id = mark_paragraph_deleted(
                    old_p, args.citation_fields, revision_id, author, date
                )
                accepted = revision_view_text(old_p, accept=True)
                rejected = revision_view_text(old_p, accept=False)
                if accepted != "" or rejected != old_texts[i]:
                    raise ValidationFailed(
                        f"Revision-view mismatch for deleted paragraph {i} in {part_name}"
                    )
                deletion_groups += 1
                deleted_paragraph_count += 1
                changed_paragraphs.append(
                    {
                        "part": part_name,
                        "op": "deleted",
                        "paragraph_index": i,
                        "insertions": 0,
                        "deletions": 1,
                    }
                )
                last_anchor = old_p
                part_changed = True
            else:
                new_p = new_paragraphs[j]
                citation_fields_touched = citation_fields_touched or bool(
                    top_level_citations(new_p) or has_unwrapped_citation_field(new_p)
                )
                built, revision_id = build_inserted_paragraph(
                    new_p, args.citation_fields, revision_id, author, date
                )
                target_parent_key = paragraph_container_key(new_p)[0]
                if (
                    last_anchor is not None
                    and paragraph_container_key(last_anchor)[0] == target_parent_key
                ):
                    anchor_block = top_level_block(last_anchor)
                    if anchor_block is None:
                        raise UnsupportedMarkup(
                            f"Cannot locate a top-level insertion anchor in {part_name}"
                        )
                    anchor_block.addnext(built)
                else:
                    following = next(
                        (
                            old_paragraphs[ii]
                            for _, ii, _ in ops[op_index + 1 :]
                            if ii is not None
                            and paragraph_container_key(old_paragraphs[ii])[0]
                            == target_parent_key
                        ),
                        None,
                    )
                    if following is not None:
                        following_block = top_level_block(following)
                        if following_block is None:
                            raise UnsupportedMarkup(
                                f"Cannot locate a top-level insertion anchor in {part_name}"
                            )
                        following_block.addprevious(built)
                    else:
                        parent = find_top_level_parent(old_root, target_parent_key)
                        if parent is None:
                            raise UnsupportedMarkup(
                                f"Cannot locate the target paragraph container in {part_name}"
                            )
                        section_properties = parent.find("w:sectPr", NS)
                        if section_properties is not None:
                            section_properties.addprevious(built)
                        else:
                            parent.append(built)
                accepted = revision_view_text(built, accept=True)
                rejected = revision_view_text(built, accept=False)
                if accepted != new_texts[j] or rejected != "":
                    raise ValidationFailed(
                        f"Revision-view mismatch for inserted paragraph {j} in {part_name}"
                    )
                insertion_groups += 1
                inserted_paragraph_count += 1
                changed_paragraphs.append(
                    {
                        "part": part_name,
                        "op": "inserted",
                        "revised_paragraph_index": j,
                        "insertions": 1,
                        "deletions": 0,
                    }
                )
                last_anchor = built
                part_changed = True

        accepted_paragraphs = revision_view_paragraph_records(
            old_root, accept=True, first_revision_id=started_revision_id
        )
        rejected_paragraphs = revision_view_paragraph_records(
            old_root, accept=False, first_revision_id=started_revision_id
        )
        effective_new_records = [
            (paragraph_container_key(p), text)
            for p, text in zip(new_paragraphs, effective_new_texts)
        ]
        original_records = [
            (paragraph_container_key(p), text)
            for p, text in zip(old_paragraphs, old_texts)
        ]
        if accepted_paragraphs != effective_new_records:
            raise ValidationFailed(
                f"Accepted paragraph sequence does not match the effective target in {part_name}"
            )
        if rejected_paragraphs != original_records:
            raise ValidationFailed(
                f"Rejected paragraph sequence does not match the original in {part_name}"
            )
        accepted_matches_revised = (
            accepted_matches_revised
            and accepted_paragraphs
            == [
                (paragraph_container_key(p), text)
                for p, text in zip(new_paragraphs, new_texts)
            ]
        )

        if part_changed:
            replacements[part_name] = etree.tostring(
                old_root, xml_declaration=True, encoding="UTF-8", standalone="yes"
            )

    if "word/settings.xml" in original_parts:
        replacements["word/settings.xml"] = ensure_track_revisions(
            original_parts["word/settings.xml"]
        )

    write_package(output, infos, original_parts, replacements)
    report: dict[str, object] = {
        "status": "ok",
        "original": str(original),
        "revised": str(revised),
        "output": str(output),
        "author": author,
        "author_source": author_source,
        "citation_fields": args.citation_fields,
        "citation_conflicts": args.citation_conflicts,
        "changed_paragraph_count": len(changed_paragraphs),
        "inserted_paragraph_count": inserted_paragraph_count,
        "deleted_paragraph_count": deleted_paragraph_count,
        "paragraph_alignment": {
            "min_confidence": MIN_ALIGNMENT_CONFIDENCE,
            "parts": part_alignments,
        },
        "insertion_groups": insertion_groups,
        "deletion_groups": deletion_groups,
        "formatting_revision_groups": formatting_revision_groups,
        "formatting_changed_paragraph_count": formatting_changed_paragraph_count,
        "revision_count": revision_id - started_revision_id,
        "accepted_text_matches_revised": accepted_matches_revised,
        "accepted_text_matches_effective_target": True,
        "rejected_text_matches_original": True,
        "skipped_citation_changes": skipped_citation_changes,
        "changed_paragraphs": changed_paragraphs,
        "warnings": (
            ([
                "Citation fields in changed paragraphs may have been flattened to display text; "
                "citation-manager functionality is not guaranteed."
            ] if args.citation_fields == "include" and citation_fields_touched else [])
            + ([
                "Citation display changes were not applied because original citation fields were "
                "kept. Accepted text intentionally differs from the revised document at the "
                "reported citation ranges."
            ] if skipped_citation_changes else [])
        ),
    }
    return report


def main() -> int:
    args = parse_args()
    try:
        if args.preflight:
            report = preflight_documents(
                args.original.expanduser().resolve(),
                args.revised.expanduser().resolve(),
            )
        else:
            report = run(args)
    except (RedlineError, etree.XMLSyntaxError, zipfile.BadZipFile, OSError) as exc:
        code = exc.code if isinstance(exc, RedlineError) else exc.__class__.__name__
        error_report = {"status": "error", "error": code, "message": str(exc)}
        rendered = json.dumps(error_report, ensure_ascii=False, indent=2)
        print(rendered, file=sys.stderr)
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(rendered + "\n", encoding="utf-8")
        return 2

    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
