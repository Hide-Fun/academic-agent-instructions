---
name: isotope-figure-workflow
description: "Design and build stable-isotope delta or epsilon figures by routing raw or prepared R inputs to the matching processing and plotting contracts, coordinating comparable panels, and handing completed plots to the project export workflow. Use when the request spans input preparation, isotope quantity choice, reference display, labels, or multiple panels; use the specialized delta or epsilon plot Skill directly for inputs that already match its single-project contract."
---

# Isotope Figure Workflow

安定同位体図について、量、入力状態、reference、表示、panel比較、保存の判断を先に確定し、適合する実装Skillへ渡す。

## 入力と処理経路を選ぶ

最初に [同位体図の共通契約](references/figure-contract.md) を読み、次を明示する。

- deltaまたはepsilonのどちらを描くか。両者を同じ軸名や列として扱わない。
- 入力がraw観測、計算済み観測、要約済みデータ、完成plotのどの段階か。
- reference群、計算単位、NA方針、不確実性、直接ラベル、比較するpanel。

| 入力と目的 | 処理経路 |
| --- | --- |
| `project`、`plot`、`label`、`d13c`、`d15n`を持ち、同Skillが定義するreference profileでepsilonを計算する | `$isotope-data-processing` |
| `isotope-plot-delta`のnamed-list契約を満たす単一projectの準備済み入力 | `$isotope-plot-delta` |
| `isotope-plot-epsilon`のnamed-list契約を満たす単一projectの準備済み入力 | `$isotope-plot-epsilon` |
| 複数project、別の列構造、独自のreference規則、複数panel | 共通契約に従うproject側の再現可能なRコード。特定Skillの入力へ暗黙に変形しない |
| 完成したggplotまたはpatchwork objectの保存 | `$save-publication-figure` |

`$two-row-tagged-plot-composition`は特定の原子的解析family向けである。その入力roleとparameterが一致すると確認できた場合だけ使い、一般的な同位体panelの入口にはしない。

## 作図する

1. 計算、群構築、要約をplot layerから分離し、選択したreference規則と不確実性をコードへ残す。
2. 単一panelは表示データから動的に軸範囲を決める。外部仕様がある場合だけ固定limitsを使い、その根拠を記録する。
3. 比較panelは全panelの表示データから共通limits、breaks、アスペクト比を作る。異なる尺度が必要なら比較不能な範囲をキャプションで示す。
4. reference表示、点、エラーバー、直接ラベルのlayer順と位置を再現可能にする。
5. 完成objectを保存Skillへ渡し、対象projectのhelper、形式、物理寸法、実出力検証を適用する。

入力が専用Skillの契約を満たさない場合は、列を推測したり別projectをプールしたりせず、未確定の役割を確認する。このSkillは汎用入力を一つの関数へ強制するscriptを持たない。

## 完了条件

- delta、epsilon、不確実性を別の量として扱っている。
- reference群、epsilon計算単位、NA方針、要約単位を報告できる。
- 単一panelの動的軸、または比較panelの共通尺度を再生成できる。
- reference表示、ラベル位置、panel順、保存寸法がコードまたは明示設定に残る。
- 適用した専用Skillと適用しなかった経路、その理由を報告する。
- 保存した場合は出力path、形式、寸法、helperまたはdevice、視覚確認結果を報告する。
