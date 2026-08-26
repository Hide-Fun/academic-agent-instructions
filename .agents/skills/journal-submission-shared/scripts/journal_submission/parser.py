from __future__ import annotations

import re
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from .models import Heading, ManuscriptDocument, Paragraph
from .util import normalize_heading, normalize_space

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
CP_NS = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC_NS = "http://purl.org/dc/elements/1.1/"
W = f"{{{W_NS}}}"
NS = {"w": W_NS, "cp": CP_NS, "dc": DC_NS}

COMMON_HEADINGS = {
    "summary",
    "abstract",
    "keywords",
    "background and aims",
    "background",
    "methods",
    "materials and methods",
    "key results",
    "results",
    "discussion",
    "conclusions",
    "conclusion",
    "acknowledgements",
    "competing interests",
    "conflicts of interest",
    "author contributions",
    "data availability",
    "availability of data and materials",
    "references",
    "supplementary information",
    "funding",
    "ai assistance",
    "ethics approval and consent to participate",
    "consent for publication",
    "authors' contributions",
    "authors’ contributions",
    "declarations",
    "statements and declarations",
}


def parse_manuscript(path: Path) -> ManuscriptDocument:
    suffix = path.suffix.casefold()
    if suffix == ".docx":
        return _parse_docx(path)
    if suffix in {".md", ".qmd", ".rmd", ".txt", ".markdown"}:
        return _parse_markdown(path)
    if suffix in {".tex", ".latex", ".ltx"}:
        return _parse_tex(path)
    if suffix == ".pdf":
        return _parse_pdf_optional(path)
    raise ValueError(f"Unsupported manuscript format: {path.suffix}")


def load_manuscript(path: Path) -> ManuscriptDocument:
    return parse_manuscript(path)


def _on(element: ET.Element | None) -> bool:
    if element is None:
        return False
    value = element.get(f"{W}val")
    return value not in {"0", "false", "off"}


def _style_map(archive: zipfile.ZipFile) -> dict[str, dict[str, Any]]:
    if "word/styles.xml" not in archive.namelist():
        return {}
    root = ET.fromstring(archive.read("word/styles.xml"))
    result: dict[str, dict[str, Any]] = {}
    for style in root.findall(f"{W}style"):
        style_id = style.get(f"{W}styleId", "")
        if not style_id:
            continue
        name_element = style.find(f"{W}name")
        based_on = style.find(f"{W}basedOn")
        name = name_element.get(f"{W}val", style_id) if name_element is not None else style_id
        outline = style.find(f".//{W}outlineLvl")
        level = None
        if outline is not None and outline.get(f"{W}val") is not None:
            try:
                level = int(outline.get(f"{W}val", "0")) + 1
            except ValueError:
                level = None
        if level is None:
            match = re.search(r"heading\s*([1-9])", name, re.IGNORECASE)
            if match:
                level = int(match.group(1))
        result[style_id] = {
            "name": name,
            "heading_level": level,
            "based_on": based_on.get(f"{W}val") if based_on is not None else None,
            "element": style,
        }
    return result


def _resolve_style_value(
    styles: dict[str, dict[str, Any]], style_id: str | None, key: str
) -> Any:
    visited: set[str] = set()
    current = style_id
    while current and current not in visited:
        visited.add(current)
        record = styles.get(current, {})
        value = record.get(key)
        if value is not None:
            return value
        current = record.get("based_on")
    return None


def _paragraph_text_and_italics(element: ET.Element) -> tuple[str, list[tuple[int, int]]]:
    pieces: list[str] = []
    italic_ranges: list[tuple[int, int]] = []
    position = 0
    for run in element.findall(f".//{W}r"):
        run_parts: list[str] = []
        for child in run:
            if child.tag == f"{W}t":
                run_parts.append(child.text or "")
            elif child.tag == f"{W}tab":
                run_parts.append("\t")
            elif child.tag in {f"{W}br", f"{W}cr"}:
                run_parts.append("\n")
        run_text = "".join(run_parts)
        if not run_text:
            continue
        start = position
        pieces.append(run_text)
        position += len(run_text)
        rpr = run.find(f"{W}rPr")
        if rpr is not None and (_on(rpr.find(f"{W}i")) or _on(rpr.find(f"{W}iCs"))):
            italic_ranges.append((start, position))

    raw = "".join(pieces).replace("\t", " ").replace("\n", " ")
    leading = len(raw) - len(raw.lstrip())
    text = raw.strip()
    adjusted: list[tuple[int, int]] = []
    for start, end in italic_ranges:
        start -= leading
        end -= leading
        if end <= 0 or start >= len(text):
            continue
        adjusted.append((max(0, start), min(len(text), end)))
    return text, adjusted


def _docx_paragraph(
    element: ET.Element, index: int, styles: dict[str, dict[str, Any]]
) -> Paragraph:
    ppr = element.find(f"{W}pPr")
    style_id = None
    if ppr is not None:
        pstyle = ppr.find(f"{W}pStyle")
        if pstyle is not None:
            style_id = pstyle.get(f"{W}val")
    style_name = _resolve_style_value(styles, style_id, "name")
    heading_level = _resolve_style_value(styles, style_id, "heading_level")
    if ppr is not None:
        outline = ppr.find(f"{W}outlineLvl")
        if outline is not None and outline.get(f"{W}val") is not None:
            try:
                heading_level = int(outline.get(f"{W}val", "0")) + 1
            except ValueError:
                pass
    text, italic_ranges = _paragraph_text_and_italics(element)
    is_bullet = ppr is not None and ppr.find(f"{W}numPr") is not None
    paragraph = Paragraph(
        text=text,
        index=index,
        style=str(style_name) if style_name else None,
        heading_level=int(heading_level) if heading_level is not None else None,
        is_bullet=is_bullet,
        italic_ranges=italic_ranges,
    )
    if paragraph.heading_level is None and normalize_heading(text) in COMMON_HEADINGS:
        paragraph.heading_level = 1
    return paragraph


def _table_text(element: ET.Element) -> str:
    rows: list[str] = []
    for row in element.findall(f".//{W}tr"):
        cells: list[str] = []
        for cell in row.findall(f"{W}tc"):
            text = " ".join(
                node.text or "" for node in cell.findall(f".//{W}t") if node.text
            )
            cells.append(normalize_space(text))
        rows.append(" | ".join(cells))
    return "\n".join(row for row in rows if row.strip(" |"))


def _core_properties(archive: zipfile.ZipFile) -> dict[str, Any]:
    if "docProps/core.xml" not in archive.namelist():
        return {}
    root = ET.fromstring(archive.read("docProps/core.xml"))
    title_node = root.find("dc:title", NS)
    creator_node = root.find("dc:creator", NS)
    keywords_node = root.find("cp:keywords", NS)
    keywords = []
    if keywords_node is not None and keywords_node.text:
        keywords = [
            normalize_space(item)
            for item in re.split(r"[,;]", keywords_node.text)
            if normalize_space(item)
        ]
    return {
        "title": normalize_space(title_node.text or "") if title_node is not None else None,
        "creator": normalize_space(creator_node.text or "") if creator_node is not None else None,
        "keywords": keywords,
    }


def _docx_features(
    archive: zipfile.ZipFile,
    document_xml: ET.Element,
    styles: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    features: dict[str, Any] = {
        "source_object_inspected": True,
        "rendered_layout_inspected": False,
        "page_numbering": False,
        "line_numbering": False,
        "continuous_line_numbering": False,
        "margins_mm": [],
        "font_sizes_pt": [],
        "default_font": None,
        "default_font_size_pt": None,
        "default_line_spacing": None,
        "line_spacing_records": [],
        "page_break_count": 0,
        "editable_tables": True,
        "layout_checkability": "PARTIAL",
    }

    field_texts: list[str] = []
    for name in archive.namelist():
        if name.startswith("word/header") or name.startswith("word/footer"):
            raw = archive.read(name).decode("utf-8", errors="ignore")
            field_texts.append(raw)
    body_fields = " ".join(
        node.text or "" for node in document_xml.findall(f".//{W}instrText")
    )
    features["page_numbering"] = bool(
        re.search(r"\bPAGE\b", body_fields + " " + " ".join(field_texts), re.IGNORECASE)
    )

    line_elements = document_xml.findall(f".//{W}sectPr/{W}lnNumType")
    if line_elements:
        restarts = [element.get(f"{W}restart") for element in line_elements]
        features["line_numbering"] = True
        features["continuous_line_numbering"] = all(
            value in {None, "continuous"} for value in restarts
        )
        features["line_number_restart_values"] = restarts

    for section in document_xml.findall(f".//{W}sectPr"):
        pg_mar = section.find(f"{W}pgMar")
        if pg_mar is None:
            continue
        margins: dict[str, float | None] = {}
        for key in ("top", "bottom", "left", "right"):
            value = pg_mar.get(f"{W}{key}")
            try:
                margins[key] = round(int(value) * 25.4 / 1440, 2) if value else None
            except ValueError:
                margins[key] = None
        features["margins_mm"].append(margins)

    font_sizes: set[float] = set()
    for node in document_xml.findall(f".//{W}rPr/{W}sz"):
        value = node.get(f"{W}val")
        if value and value.isdigit():
            font_sizes.add(int(value) / 2)
    for record in styles.values():
        style_element = record["element"]
        size = style_element.find(f".//{W}rPr/{W}sz")
        value = size.get(f"{W}val") if size is not None else None
        if value and value.isdigit():
            font_sizes.add(int(value) / 2)
    features["font_sizes_pt"] = sorted(font_sizes)

    normal_id = next(
        (
            style_id
            for style_id, record in styles.items()
            if style_id.casefold() == "normal"
            or str(record.get("name", "")).casefold() == "normal"
        ),
        None,
    )
    if normal_id:
        normal = styles[normal_id]["element"]
        fonts = normal.find(f".//{W}rPr/{W}rFonts")
        if fonts is not None:
            features["default_font"] = fonts.get(f"{W}ascii") or fonts.get(f"{W}hAnsi")
        size = normal.find(f".//{W}rPr/{W}sz")
        value = size.get(f"{W}val") if size is not None else None
        if value and value.isdigit():
            features["default_font_size_pt"] = int(value) / 2
        spacing = normal.find(f".//{W}pPr/{W}spacing")
        if spacing is not None:
            line = spacing.get(f"{W}line")
            rule = spacing.get(f"{W}lineRule")
            if line and line.isdigit():
                features["default_line_spacing"] = (
                    round(int(line) / 240, 2)
                    if rule in {None, "auto"}
                    else {"twips": int(line), "rule": rule}
                )

    line_spacing_records: list[dict[str, Any]] = []
    for node in document_xml.findall(f".//{W}pPr/{W}spacing"):
        line = node.get(f"{W}line")
        rule = node.get(f"{W}lineRule")
        if line or rule:
            line_spacing_records.append({"line": line, "rule": rule})
    features["line_spacing_records"] = line_spacing_records
    features["page_break_count"] = len(
        document_xml.findall(f".//{W}br[@{W}type='page']")
    )
    return features


def _docx_footnotes_count(archive: zipfile.ZipFile) -> int:
    if "word/footnotes.xml" not in archive.namelist():
        return 0
    root = ET.fromstring(archive.read("word/footnotes.xml"))
    count = 0
    for footnote in root.findall(f"{W}footnote"):
        value = footnote.get(f"{W}id")
        try:
            if value is not None and int(value) > 0:
                count += 1
        except ValueError:
            continue
    return count


def _parse_docx(path: Path) -> ManuscriptDocument:
    with zipfile.ZipFile(path) as archive:
        if "word/document.xml" not in archive.namelist():
            raise ValueError(f"DOCX document.xml is missing: {path}")
        document_xml = ET.fromstring(archive.read("word/document.xml"))
        styles = _style_map(archive)
        body = document_xml.find(f"{W}body")
        if body is None:
            raise ValueError(f"DOCX body not found: {path}")

        paragraphs: list[Paragraph] = []
        tables_count = 0
        for child in body:
            if child.tag == f"{W}p":
                paragraphs.append(_docx_paragraph(child, len(paragraphs), styles))
            elif child.tag == f"{W}tbl":
                tables_count += 1
                text = _table_text(child)
                paragraphs.append(
                    Paragraph(text=text, index=len(paragraphs), style="TableObject")
                )

        headings = _headings_from_paragraphs(paragraphs)
        metadata = _core_properties(archive)
        metadata.update({key: value for key, value in _infer_metadata(paragraphs).items() if key not in metadata or not metadata[key]})
        features = _docx_features(archive, document_xml, styles)
        footnotes_count = _docx_footnotes_count(archive)

    text = "\n".join(paragraph.text for paragraph in paragraphs if paragraph.text)
    return ManuscriptDocument(
        path=path,
        format="docx",
        text=text,
        paragraphs=paragraphs,
        headings=headings,
        sections=_build_sections(paragraphs, headings),
        metadata=metadata,
        features=features,
        tables_count=tables_count,
        footnotes_count=footnotes_count,
    )


def _parse_front_matter(raw: str) -> tuple[dict[str, Any], str]:
    if not raw.startswith("---"):
        return {}, raw
    lines = raw.splitlines()
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, raw
    metadata: dict[str, Any] = {}
    current_list: str | None = None
    for raw_line in lines[1:end]:
        line = raw_line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        list_item = re.match(r"^\s*-\s+(.+)$", line)
        if list_item and current_list:
            metadata.setdefault(current_list, []).append(
                list_item.group(1).strip().strip("'\"")
            )
            continue
        key_value = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not key_value:
            continue
        key, value = key_value.groups()
        key = key.replace("-", "_")
        if not value:
            metadata[key] = []
            current_list = key
        elif value.startswith("[") and value.endswith("]"):
            metadata[key] = [
                item.strip().strip("'\"")
                for item in value[1:-1].split(",")
                if item.strip()
            ]
            current_list = None
        else:
            metadata[key] = value.strip().strip("'\"")
            current_list = None
    return metadata, "\n".join(lines[end + 1 :])


def _markdown_italic_ranges(text: str) -> list[tuple[int, int]]:
    return [
        (match.start(), match.end())
        for match in re.finditer(r"(?<!\*)\*([^*\n]+)\*(?!\*)|_([^_\n]+)_", text)
    ]


def _parse_markdown(path: Path) -> ManuscriptDocument:
    raw = path.read_text(encoding="utf-8")
    metadata, body = _parse_front_matter(raw)
    paragraphs: list[Paragraph] = []
    buffer: list[str] = []

    def flush_buffer() -> None:
        if not buffer:
            return
        text = normalize_space(" ".join(buffer))
        if text:
            paragraphs.append(
                Paragraph(
                    text=text,
                    index=len(paragraphs),
                    italic_ranges=_markdown_italic_ranges(text),
                )
            )
        buffer.clear()

    in_fence = False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            flush_buffer()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if heading:
            flush_buffer()
            text = re.sub(r"\s+#+\s*$", "", heading.group(2)).strip()
            paragraphs.append(
                Paragraph(
                    text=text,
                    index=len(paragraphs),
                    style=f"Heading {len(heading.group(1))}",
                    heading_level=len(heading.group(1)),
                )
            )
            continue
        bullet = re.match(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)(.+)$", line)
        if bullet:
            flush_buffer()
            text = normalize_space(bullet.group(1))
            paragraphs.append(
                Paragraph(
                    text=text,
                    index=len(paragraphs),
                    is_bullet=True,
                    italic_ranges=_markdown_italic_ranges(text),
                )
            )
            continue
        if not line.strip():
            flush_buffer()
        else:
            buffer.append(line.strip())
    flush_buffer()

    headings = _headings_from_paragraphs(paragraphs)
    inferred = _infer_metadata(paragraphs)
    for key, value in inferred.items():
        metadata.setdefault(key, value)
    if isinstance(metadata.get("keywords"), str):
        metadata["keywords"] = [
            normalize_space(item)
            for item in re.split(r"[,;]", str(metadata["keywords"]))
            if normalize_space(item)
        ]
    text = "\n".join(paragraph.text for paragraph in paragraphs if paragraph.text)
    return ManuscriptDocument(
        path=path,
        format=path.suffix.lstrip(".").casefold(),
        text=text,
        paragraphs=paragraphs,
        headings=headings,
        sections=_build_sections(paragraphs, headings),
        metadata=metadata,
        features={
            "source_object_inspected": True,
            "rendered_layout_inspected": False,
            "layout_checkability": "BLOCKED",
            "line_numbering": None,
            "continuous_line_numbering": None,
            "page_numbering": None,
            "margins_mm": [],
            "font_sizes_pt": [],
            "line_spacing_records": [],
            "page_break_count": body.count("\\newpage") + body.count("pagebreak"),
        },
    )


def _strip_tex(text: str) -> str:
    text = re.sub(r"(?<!\\)%.*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"\\begin\{[^}]+\}|\\end\{[^}]+\}", " ", text)
    text = re.sub(r"\\(?:textit|emph|textbf|mathrm|mathbf)\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\(?:cite|citet|citep)\*?(?:\[[^\]]*\])?\{[^{}]*\}", " [CITATION] ", text)
    text = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?", " ", text)
    text = text.replace("{", " ").replace("}", " ")
    return normalize_space(text)


def _parse_tex(path: Path) -> ManuscriptDocument:
    raw = path.read_text(encoding="utf-8")
    raw_no_comments = re.sub(r"(?<!\\)%.*$", "", raw, flags=re.MULTILINE)
    title_match = re.search(r"\\title\{([^}]*)\}", raw_no_comments, re.DOTALL)
    keyword_match = re.search(r"\\keywords?\{([^}]*)\}", raw_no_comments, re.DOTALL | re.IGNORECASE)
    metadata: dict[str, Any] = {
        "title": _strip_tex(title_match.group(1)) if title_match else None,
        "keywords": [
            normalize_space(item)
            for item in re.split(r"[,;]", keyword_match.group(1))
            if normalize_space(item)
        ]
        if keyword_match
        else [],
    }

    token_pattern = re.compile(
        r"\\(?P<section>section|subsection|subsubsection)\*?\{(?P<title>[^}]*)\}"
        r"|\\item\s+(?P<item>.*?)(?=(?:\\item|\\end\{|\\section|\\subsection|\\subsubsection|$))",
        re.IGNORECASE | re.DOTALL,
    )
    levels = {"section": 1, "subsection": 2, "subsubsection": 3}
    paragraphs: list[Paragraph] = []
    cursor = 0
    for match in token_pattern.finditer(raw_no_comments):
        preceding = _strip_tex(raw_no_comments[cursor : match.start()])
        if preceding:
            paragraphs.append(Paragraph(text=preceding, index=len(paragraphs)))
        if match.group("section"):
            kind = match.group("section").casefold()
            title = _strip_tex(match.group("title"))
            paragraphs.append(
                Paragraph(
                    text=title,
                    index=len(paragraphs),
                    style=kind,
                    heading_level=levels[kind],
                )
            )
        else:
            item = _strip_tex(match.group("item") or "")
            if item:
                paragraphs.append(
                    Paragraph(text=item, index=len(paragraphs), is_bullet=True)
                )
        cursor = match.end()
    trailing = _strip_tex(raw_no_comments[cursor:])
    if trailing:
        paragraphs.append(Paragraph(text=trailing, index=len(paragraphs)))

    headings = _headings_from_paragraphs(paragraphs)
    inferred = _infer_metadata(paragraphs)
    for key, value in inferred.items():
        if not metadata.get(key):
            metadata[key] = value
    text = "\n".join(paragraph.text for paragraph in paragraphs if paragraph.text)
    return ManuscriptDocument(
        path=path,
        format="tex",
        text=text,
        paragraphs=paragraphs,
        headings=headings,
        sections=_build_sections(paragraphs, headings),
        metadata=metadata,
        features={
            "source_object_inspected": True,
            "rendered_layout_inspected": False,
            "layout_checkability": "BLOCKED",
            "line_numbering": bool(re.search(r"\\linenumbers\b", raw_no_comments)),
            "continuous_line_numbering": bool(re.search(r"\\linenumbers\b", raw_no_comments)),
            "page_numbering": None,
            "margins_mm": [],
            "font_sizes_pt": [],
            "line_spacing_records": [],
            "page_break_count": len(re.findall(r"\\(?:newpage|clearpage)\b", raw_no_comments)),
        },
    )


def _parse_pdf_optional(path: Path) -> ManuscriptDocument:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError(
            "PDF text extraction requires pypdf. Visual PDF inspection should be recorded separately."
        ) from exc
    reader = PdfReader(path)
    paragraphs: list[Paragraph] = []
    text_pages: list[str] = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        text_pages.append(page_text)
        for line in page_text.splitlines():
            stripped = normalize_space(line)
            if stripped:
                paragraphs.append(Paragraph(text=stripped, index=len(paragraphs)))
    headings = _headings_from_paragraphs(paragraphs)
    return ManuscriptDocument(
        path=path,
        format="pdf",
        text="\n".join(text_pages),
        paragraphs=paragraphs,
        headings=headings,
        sections=_build_sections(paragraphs, headings),
        metadata=_infer_metadata(paragraphs),
        features={
            "source_object_inspected": False,
            "rendered_layout_inspected": True,
            "layout_checkability": "PARTIAL",
            "page_count": len(reader.pages),
        },
    )


def _headings_from_paragraphs(paragraphs: list[Paragraph]) -> list[Heading]:
    headings: list[Heading] = []
    for paragraph in paragraphs:
        if paragraph.heading_level is None and normalize_heading(paragraph.text) in COMMON_HEADINGS:
            paragraph.heading_level = 1
        if paragraph.heading_level is not None and paragraph.text:
            headings.append(
                Heading(paragraph.text, int(paragraph.heading_level), paragraph.index)
            )
    return headings


def _build_sections(paragraphs: list[Paragraph], headings: list[Heading]) -> dict[str, str]:
    """Collect section text while preserving nested structured headings.

    A section ends at the next heading of the same or a higher hierarchy level.
    Nested heading labels are retained in the parent section so that structured
    abstract labels can be checked without losing the main-text section that may
    use the same heading name later in the manuscript.
    """
    if not headings:
        return {}
    ordered = sorted(headings, key=lambda item: item.index)
    sections: dict[str, str] = {}
    for position, heading in enumerate(ordered):
        end_index = len(paragraphs)
        for following in ordered[position + 1 :]:
            if following.level <= heading.level:
                end_index = following.index
                break
        content = [
            paragraph.text
            for paragraph in paragraphs[heading.index + 1 : end_index]
            if paragraph.text
        ]
        sections[normalize_heading(heading.text)] = "\n".join(content).strip()
    return sections


def _infer_metadata(paragraphs: list[Paragraph]) -> dict[str, Any]:
    metadata: dict[str, Any] = {}
    first_heading_index = min(
        (paragraph.index for paragraph in paragraphs if paragraph.heading_level is not None),
        default=len(paragraphs),
    )
    preamble = [
        paragraph.text
        for paragraph in paragraphs
        if paragraph.index < first_heading_index and paragraph.text
    ]
    if preamble:
        metadata["inferred_title"] = preamble[0]
        metadata.setdefault("title", preamble[0])
    for paragraph in paragraphs:
        match = re.match(
            r"^(?:key\s*words?|keywords?)\s*[:—-]\s*(.+)$",
            paragraph.text,
            re.IGNORECASE,
        )
        if match:
            keywords = [
                normalize_space(value)
                for value in re.split(r"[,;]", match.group(1))
                if normalize_space(value)
            ]
            metadata["inferred_keywords"] = keywords
            metadata.setdefault("keywords", keywords)
            break
    return metadata
