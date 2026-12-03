# 研究用Rプロジェクトテンプレート

研究データ解析、Quartoレポート、論文図表をRで管理するプロジェクト向けのローカル指示一式です（特定の分類群やディレクトリ構成は前提にしません）。

## 含まれるもの

- `AGENTS.md`：プロジェクト入口（自動読込）
- `air.toml`：プロジェクト単位のRフォーマット設定
- `docs/instruction/`：Rコード、再現性、Quarto・共有表、可視化、Git hookの条件付きガイド
- `hooks/pre-commit`：同名SVGに差分がないPDFをcommit対象から外す任意hook
- `scripts/figure-output.R`：PDFとSVGの保存仕様を集約するhelper（`save_paper_figure()`）
- `scripts/check-figure-output.R`：作図コードによる直接保存を検出する静的checker
- `scripts/install-pdf-svg-hook.sh`：既存hookを上書きしない導入スクリプト

## 導入

新規プロジェクトでは、このディレクトリの内容をプロジェクトルートへコピーします。既存プロジェクトでは `AGENTS.md`、README、CI、formatter設定を先に確認し、競合するファイルを機械的に上書きしないでください（コピー後は新しいCodex runで反映を確認します）。

## PDFとSVGを併記する場合のGit hook

同じ基底名のPDFとSVGを併記するプロジェクトでは、既存hookと `core.hooksPath` を確認したうえで次を実行します（詳細は `docs/instruction/git-pdf-svg-hook.md`）。

```sh
./scripts/install-pdf-svg-hook.sh
```

## 図の保存仕様と導入後の確認

最終図は `scripts/figure-output.R` の `save_paper_figure()`（要 `ggplot2`・`svglite`）で保存し、直接保存の検出や整形確認には次を使います（AirやRコードがまだない段階では不要）。

```sh
air format . --check
Rscript scripts/check-figure-output.R --all
git status --short
```
