# 研究用Rプロジェクトテンプレート

このテンプレートは、研究データ解析、Quartoレポート、論文図表をRで管理するプロジェクト向けのローカル指示一式です。
特定の分類群、データセット、サンプル名、ディレクトリ構成は前提にしません。

## 含まれるもの

- `AGENTS.md`：Codexが自動読込するプロジェクト入口
- `air.toml`：プロジェクト単位のRフォーマット設定
- `docs/instruction/`：R、再現性、Quarto、表、作図、Git hookの短い入口と条件付き詳細資料
- `docs/visualization/`：図種別の実装と確認ガイド
- `hooks/pre-commit`：PDFとSVGの任意pre-commit hook
- `scripts/install-pdf-svg-hook.sh`：既存hookを上書きしない導入スクリプト

## 導入

新規プロジェクトでは、このディレクトリの内容をプロジェクトルートへコピーします。
既存プロジェクトでは、`AGENTS.md`、README、CI、formatter設定を先に確認し、競合するファイルを機械的に上書きしないでください。

`air.toml` はプロジェクトルートに置いた場合だけ、このプロジェクトのAir設定として働きます。
ユーザー単位のAir設定を置き換えるファイルではありません。

コピー後は、新しいCodex runでローカル`AGENTS.md`がinstruction chainへ含まれることを確認します。

## 文書の選択

Codexは `AGENTS.md` からリンクされた文書を自動では読みません。
作業ごとに `docs/instruction/README.md` の索引から必要な1〜3本だけを開きます。
短い入口文書で判断できない場合だけ、同じ索引から詳細資料を一つ追加します。

図を作る場合は共通作図ガイドに加え、該当する場合だけ `docs/visualization/figures/` の図種別ガイドを一つ開きます。

## PDFとSVGを併記する場合のGit hook

同じ基底名のPDFとSVGを併記するプロジェクトでは、PDFだけの不要な差分をcommitから外すhookを導入します。
テンプレートのコピー自体はhookを変更しないため、既存hookと `core.hooksPath` を確認したうえで、プロジェクト開始時またはテンプレート導入時に実行します。

```sh
./scripts/install-pdf-svg-hook.sh
```

既存のpre-commit hookがある場合、導入スクリプトは上書きせず停止します。
詳しい動作と制約は `docs/instruction/git-pdf-svg-hook.md` を参照してください。

PDFとSVGを同名で併記しないプロジェクトでは、このhookを導入しません。

## 導入後の確認

```sh
air format . --check
git status --short
```

AirやRコードがまだない場合、その検査は不要です。
導入時点で解析、レポートrender、図の再生成は行いません。
