#!/usr/bin/env python3
"""Generate the migration guide's SVG from its published benchmark data."""
import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'man/figures/public-comparison.json'
OUTPUT = ROOT / 'man/figures/public-comparison.svg'


def generate(data):
    astra, sol = '#196bb1', '#b56513'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="630" viewBox="0 0 760 630" role="img" aria-labelledby="title desc">',
             '<title id="title">AstraとSol：公開評価の比較</title>',
             '<desc id="desc">上段は同じreasoning effortでのIntelligence Index。下段は科学、情報探索、作業遂行、長文脈、画面操作の評価。数値はAstra、Solの順。</desc>',
             '<rect width="760" height="630" rx="12" fill="#ffffff"/>',
             '<style>text{font-family:system-ui,-apple-system,"Hiragino Sans","Noto Sans CJK JP",sans-serif;fill:#243847;font-size:13px}.head{font-size:16px;font-weight:700}.small{font-size:11px;fill:#516474}</style>']
    def text(x,y,value,extra=''):
        parts.append(f'<text x="{x}" y="{y}" {extra}>{html.escape(str(value))}</text>')
    def line(x1,y1,x2,y2,color,width=1):
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')
    def mark(x,y,color,circle):
        if circle: parts.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>')
        else: parts.append(f'<rect x="{x-4}" y="{y-4}" width="8" height="8" fill="{color}"/>')
    text(24,28,'低いeffortで高水準へ', 'class="head"')
    text(24,48,'Artificial Analysis Intelligence Index v4.2（点）','class="small"')
    mark(573,25,astra,True);text(585,30,'Astra')
    mark(660,25,sol,False);text(672,30,'Sol')
    for score in [0,20,40,60]:
        y=192-score*2
        line(74,y,697,y,'#dce4e9');text(61,y+4,score,'text-anchor="end" class="small"')
    for key,color,circle in [('astra',astra,True),('sol',sol,False)]:
        points=[(110+i*135,192-row[key]*2) for i,row in enumerate(data['effort'])]
        parts.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="2"/>')
        for (x,y),row in zip(points,data['effort']):
            mark(x,y,color,circle);text(x,y-10 if circle else y+19,row[key],'text-anchor="middle"')
    for i,row in enumerate(data['effort']):
        x=110+i*135;text(x,216,row['label'],'text-anchor="middle"');text(x,235,f"差 +{row['astra']-row['sol']}",'text-anchor="middle" class="small"')
    text(24,275,'何を任せるかで差が変わる','class="head"')
    text(24,295,'OpenAI公表値：各モデルの最高成績（%）','class="small"')
    x0,scale=260,3.55
    for score in [0,25,50,75,100]:
        x=x0+score*scale;line(x,330,x,592,'#e5eaee');text(x,321,score,'text-anchor="middle" class="small"')
    text(660,321,'Astra','text-anchor="middle"');text(721,321,'Sol','text-anchor="middle"')
    for i,row in enumerate(data['benchmarks']):
        y=350+i*38
        if i in [0,4,5,6]:
            line(24,y-17,737,y-17,'#d4dde4')
        text(24,y+4,row['label'])
        a,b=row['astra'],row['sol']
        assert 0<=a<=100 and 0<=b<=100
        line(x0+b*scale,y,x0+a*scale,y,'#95a8b5',3)
        mark(x0+b*scale,y,sol,False);mark(x0+a*scale,y,astra,True)
        text(660,y+4,f'{a:.1f}','text-anchor="middle"')
        text(721,y+4,f'{b:.1f}','text-anchor="middle"')
    text(24,616,'出典：Artificial Analysis / OpenAI · 指標ごとに2モデルを比較','class="small"')
    parts.append('</svg>')
    return '\n'.join(parts)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    data=json.loads(SOURCE.read_text())
    assert [r['label'] for r in data['effort']]==['low','medium','high','xhigh','max']
    svg=generate(data)
    if args.check:
        assert OUTPUT.read_text()==svg,'Stale public comparison SVG'
        print('public comparison: verified')
    else:
        OUTPUT.write_text(svg)
        print('public comparison: generated')


if __name__=='__main__':
    main()
