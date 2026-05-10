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

## チェックリスト

- `ComplexUpset` で実装しているか。
- 集合と intersection が本文の主張と対応しているか。
- 並び順と表示対象がコード上で追跡できるか。
- 空集合、欠測、低頻度 intersection の扱いが明示されているか。
