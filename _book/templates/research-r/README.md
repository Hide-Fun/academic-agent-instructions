# 研究用Rプロジェクトテンプレート

このテンプレートは、研究データ解析、Quartoレポート、論文図表をRで管理するプロジェクト向けのローカル指示一式です。
特定の分類群、データセット、サンプル名、ディレクトリ構成は前提にしません。

## 含まれるもの

- `AGENTS.md`：Codexが自動読込するプロジェクト入口
- `air.toml`：プロジェクト単位のRフォーマット設定
- `docs/instruction/`：R、再現性、Quarto、表、作図、Git hookの短い入口と条件付き詳細資料
- `docs/visualization/`：図種別の追加規則と既存Skillへの導線
- `hooks/pre-commit`：PDFとSVGの任意pre-commit hook
- `scripts/figure-output.R`：PDFとSVGの保存仕様を集約するhelper
- `scripts/check-figure-output.R`：作図コードによる直接保存を検出する静的checker
- `scripts/install-pdf-svg-hook.sh`：既存hookを上書きしない導入スクリプト

## 導入

新規プロジェクトでは、このディレクトリの内容をプロジェクトルートへコピーします。
個人Skill `research-r-workflow` は配布元の `scripts/manage-personal-skills.sh install --skill research-r-workflow`（WindowsはPowerShell版の `-Skill`）で導入できます。SkillがなくてもAGENTS.mdからdocsを直接参照できます。
既存プロジェクトでは、`AGENTS.md`、README、CI、formatter設定を先に確認し、競合するファイルを機械的に上書きしないでください。

`air.toml` はプロジェクトルートに置いた場合だけ、このプロジェクトのAir設定として働きます。
ユーザー単位のAir設定を置き換えるファイルではありません。

コピー後は、新しいCodex runでローカル`AGENTS.md`がinstruction chainへ含まれることを確認します。

## 文書の選択

Codexは `AGENTS.md` からリンクされた文書を自動では読みません。
作業ごとに `research-r-workflow` または `docs/instruction/README.md` から必要な入口だけを開きます。
短い入口文書で判断できない場合だけ、同じ索引から詳細資料を一つ追加します。

図を作る場合は共通作図ガイドに加え、`docs/visualization/README.md` から該当する図種別ガイドまたは個人作成Skillを選びます。

## PDFとSVGを併記する場合のGit hook

同じ基底名のPDFとSVGを併記するプロジェクトでは、PDFだけの不要な差分をcommitから外すhookを導入します。
テンプレートのコピー自体はhookを変更しないため、既存hookと `core.hooksPath` を確認したうえで、プロジェクト開始時またはテンプレート導入時に実行します。

```sh
./scripts/install-pdf-svg-hook.sh
```

既存のpre-commit hookがある場合、導入スクリプトは上書きせず停止します。
詳しい動作と制約は `docs/instruction/git-pdf-svg-hook.md` を参照してください。

PDFとSVGを同名で併記しないプロジェクトでは、このhookを導入しません。

## 図の保存仕様を検査する場合

最終図は`scripts/figure-output.R`のhelperで保存します。
`save_paper_figure()`には`ggplot2`と`svglite`が必要です。
helperは不足するパッケージを自動導入せず、明示的なエラーで停止します。
CIでは追跡中のR、R Markdown、Quartoファイルを検査します。

```sh
Rscript scripts/check-figure-output.R --all
```

既存のpre-commit管理へ同じ検査を追加する場合は、stage済みファイルだけを対象にします。

```sh
Rscript scripts/check-figure-output.R --staged
```

付属のhook導入スクリプトは、このcheckerを自動では組み込みません。
既存hookまたはhook frameworkの実行順と失敗時の挙動を確認してから統合してください。

## 導入後の確認

```sh
air format . --check
Rscript scripts/check-figure-output.R --all
git status --short
```

AirやRコードがまだない場合、その検査は不要です。
導入時点で解析、レポートrender、図の再生成は行いません。
