#!/usr/bin/env python3
"""Render accessible bar comparisons from the Book's existing tables (stdlib only)."""
from pathlib import Path
import argparse
import html
import re

ROOT = Path(__file__).resolve().parents[1]
MAN = ROOT / "man"


def table(filename, header):
    text = (MAN / filename).read_text()
    blocks = re.findall(r"(?:^\|[^\n]+\|\n)+", text, re.M)
    matches = [b for b in blocks if header in b.splitlines()[0]]
    if len(matches) != 1:
        raise ValueError(f"Expected one table: {filename}: {header}")
    return [[cell.strip().replace("**", "") for cell in line.strip("|").split("|")]
            for line in matches[0].splitlines()[2:]]


def bars(slug, title, rows, maximum, unit, note):
    """Rows: (label, numeric value, printed value); zero baseline in every chart."""
    parts = [f'<figure class="manual-chart" aria-labelledby="{slug}-title">',
             f'<figcaption id="{slug}-title"><strong>{html.escape(title)}</strong></figcaption>',
             f'<p class="chart-scale">共通目盛：0–{maximum:,} {unit}</p>',
             '<div class="chart-rows">']
    for label, value, printed in rows:
        if not 0 <= value <= maximum:
            raise ValueError(f"Value outside scale: {label}: {value}")
        safe = html.escape(label)
        parts.append(f'<div class="chart-row"><span class="chart-label">{safe}</span>'
                     f'<meter min="0" max="{maximum}" value="{value}" '
                     f'aria-label="{safe}: {html.escape(printed)} {unit}">{value}</meter>'
                     f'<span class="chart-value">{html.escape(printed)}</span></div>')
    parts += ['</div>', f'<p class="chart-note">{html.escape(note)}</p>', '</figure>']
    return "```{=html}\n" + "\n".join(parts) + "\n```\n"


def generate():
    source = (MAN / "model-benchmark.qmd").read_text()
    rows = []
    for label, section, end in [("Coding", "## Coding Task", "## 日常会話"),
                                 ("日常・Web", "## 日常会話", "## 研究タスク")]:
        body = source.split(section, 1)[1].split(end, 1)[0]
        line = next(x for x in body.splitlines() if x.startswith("| **計**"))
        values = [float(x.strip().replace("**", "")) for x in line.split("|")[2:4]]
        rows += [(f"{label} / Sol medium", values[0], f"{values[0]:.1f}"),
                 (f"{label} / Astra low", values[1], f"{values[1]:.1f}")]
    out = {"category-scores": bars("category-scores", "同じ2設定で比較したカテゴリ別得点", rows, 100, "点",
        "提供報告書の各5問・計100点の主観採点。カテゴリをまたぐ難易度差や、僅差の統計的優越は示さない。")}
    research = table("model-benchmark.qmd", "Research task")
    totals = [float(x) for x in research[-1][1:]]
    assert totals == [sum(float(row[i]) for row in research[:-1]) for i in range(1, 6)]
    labels = ["Astra low", "Astra medium", "Astra xhigh", "Sol medium", "Sol xhigh"]
    out["research-scores"] = bars("research-scores", "研究5問の合計：モデルとeffort",
        [(name, value, f"{value:.1f}") for name, value in zip(labels, totals)], 100, "点",
        "単一runの主観評価。誤差範囲は未推定で、0.5–1点差を優越の証拠にしない。詳細は直後の課題別表を参照。")
    lengths = table("model-benchmark.qmd", "Model / effort")
    out["output-length"] = bars("output-length", "研究回答の長さ",
        [(r[0], int(r[1].replace(",", "")), r[1]) for r in lengths], 35000, "文字",
        "生成Markdownの文字数。hidden reasoning token数、速度、実コストの測定値ではない。")
    boss = table("agentic-benchmark.qmd", "Raw evaluator")
    out["boss-scores"] = bars("boss-scores", "Boss v1：自動採点と内容審査を分けて読む",
        [(r[0].replace("GPT-6 ", "").replace("GPT-5.6 ", "") + " / 自動", float(r[1]), r[1]) for r in boss], 100, "点",
        "棒は自動採点のみ。Astra highは報告書の内容審査で100点相当と判定されたが、棒を100点へ置き換えていない。Sol mediumの失点は古い指示の残存。")
    capacity = table("setup.qmd", "項目 | 既定の計算例")
    capacity_rows = []
    for column, group in [(1, "既定"), (2, "推奨例")]:
        for row, label in zip(capacity[1:], ["容量", "有効容量", "圧縮基準"]):
            capacity_rows.append((f"{group} / {label}", int(row[column].replace(",", "")), row[column]))
    out["context-capacity"] = bars("context-capacity", "文脈容量と圧縮基準：同じ目盛で比較", capacity_rows, 1000000, "token",
        "2026-09-07のモデル情報と0.153.4の実装による計算例。100万は指定値、上限適用後の容量は872,000。95%の有効容量と90%から計算する圧縮基準は別。")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = MAN / "figures"
    if not args.check:
        output.mkdir(exist_ok=True)
    for name, text in generate().items():
        path = output / f"{name}.qmd"
        if args.check:
            if not path.is_file() or path.read_text() != text:
                raise SystemExit(f"Stale chart: {path}")
        else:
            path.write_text(text)
    print("manual charts: 5 verified" if args.check else "manual charts: 5 generated")


if __name__ == "__main__":
    main()
