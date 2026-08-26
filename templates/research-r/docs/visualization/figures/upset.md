# UpSet plot

この文書は、集合の重なりを UpSet plot で示す場合の実装ルールです。

## 基本方針

UpSet plot を作る場合は、原則として `ComplexUpset` を使用してください。

`ComplexUpset` は ggplot2 の拡張として扱いやすく、既存のテーマ、色、ラベル、patchwork との統合をコード上で管理しやすいためです。

## 明示すべきこと

UpSet plot では、次をコード上で明示してください。

- 対象集合
- intersection の並び順
- 表示する上位 intersection
- 空集合や欠測の扱い
- 色、ラベル、注釈の意味

## 最小実装

使用する集合と表示数をスクリプト上部で定義し、既定の`group`ではなく集合軸の意味を`name`へ指定します。

```r
library(ComplexUpset)
library(ggplot2)

figure_text_size_pt <- 9
count_label_size_pt <- 8
set_columns <- c("Root", "Leaf", "Flower", "Seed")

p <- upset(
  membership_data,
  intersect = set_columns,
  name = "Set membership",
  n_intersections = 10,
  min_size = 1,
  sort_sets = FALSE,
  sort_intersections_by = c("degree", "cardinality"),
  base_annotations = list(
    "Intersection size" = intersection_size(
      counts = TRUE,
      text = list(
        size = count_label_size_pt,
        size.unit = "pt"
      )
    )
  ),
  themes = upset_default_themes(
    text = element_text(size = figure_text_size_pt)
  )
)
```

`membership_data`の集合列はlogicalとして用意し、NAをFALSEへ変換するか除外するかを作図前に明示してください。
count labelは文字geom、`themes`内の文字はtheme要素なので、前者だけ`size.unit = "pt"`が必要です。

## チェックリスト

- `ComplexUpset` で実装しているか。
- 集合と intersection が本文の主張と対応しているか。
- 並び順と表示対象がコード上で追跡できるか。
- 空集合、欠測、低頻度 intersection の扱いが明示されているか。
- count labelをptで指定し、theme文字とのサイズ関係が明示されているか。
