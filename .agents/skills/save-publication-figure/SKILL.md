---
name: save-publication-figure
description: "Save an already completed R plot or patchwork object as publication or editing files under the target project's output contract, then verify the rendered outputs. Use for figure export, not plot construction, statistical analysis, table output, or conversion of existing image files."
---

# Save Publication Figure

完成済みのR plotまたはpatchwork objectを、対象projectや投稿先の出力契約に従って保存し、実出力を確認する。

## 入力を確定する

- 保存する完成objectを明示する。last plotや部分panelへ暗黙に依存しない。
- 拡張子なしの出力stem、正の有限な幅と高さ、単位、必要な形式、背景を確認する。
- 寸法や投稿要件が未確定なら推測して保存せず、必要な値を確認する。

## 保存経路を選ぶ

1. 対象projectのREADME、投稿規程、出力helper、overwrite規則を先に確認し、それらを優先する。
2. research-r projectに`scripts/figure-output.R`と`save_paper_figure()`がある場合は、それを実行正本として使う。同じ処理を別scriptへ複製せず、直接`ggsave()`やgraphic deviceでcheckerを回避しない。
3. 別のproject helperがある場合は、そのAPIと形式契約に従う。
4. helperもproject規則もない場合だけ、完成object、device、物理寸法、単位、背景、出力pathをすべて明示する再現可能な保存処理を使う。下流制約がなければPDF/SVGのvector pairを候補とするが、普遍的な既定とはしない。

paired formatでは同じ完成objectと同じ物理寸法を使う。必要なpackageやdeviceがない場合は、依頼に環境導入が含まれるかを確認する。未許可の導入は行わず、その形式の保存だけを保留して利用可能な形式や独立した確認を進める。無関係な既存ファイルを上書きしない。

research-rでは、project-local helperを次の形で呼び出す。

```r
source(file.path("scripts", "figure-output.R"))

save_paper_figure(
  plot = completed_figure,
  stem = file.path("results", "figures", "figure_1"),
  width_mm = 170,
  height_mm = 110
)
```

## 実出力を検証する

- 期待するpathが存在し、空でなく、指定した形式と寸法になっていることを確認する。
- 各形式を掲載実寸で開き、font、italic、bold、背景、透明度、凡例、軸、label欠け、clipping、panel比を比較する。
- 必要ならprojectのcheckerを実行する。research-rでは`scripts/check-figure-output.R`の対象範囲を選ぶ。
- 保存成功を、図の科学的妥当性や統計的正しさの証拠として扱わない。

完了時は、出力path、形式、寸法、使用したhelperまたはdevice、実施した視覚確認と未確認事項を報告する。
