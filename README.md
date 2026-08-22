# Academic agent instructions

研究者向けのCodex指示を、グローバル既定と研究用Rプロジェクトテンプレートに分けて配布するリポジトリです。

## 配布構成

- `global/`：すべてのプロジェクトで使う最小AGENTSと、条件付きで読む詳細文書。
- `templates/research-r/`：R、tidyverse、Quarto、Air、ggplot2を使う研究プロジェクト向けテンプレート。
- `scripts/`：グローバル配布物の検査、導入、退避を行うスクリプト。
- `INSTALL.md`：導入先、実行手順、ロールバック手順。

グローバルAGENTSは日本語出力、学術的な批判姿勢、安全な変更境界だけを自己完結して保持します。
詳細文書はタスクに該当する場合だけ開くため、通常の作業で不要なコンテキストを消費しません。

研究用Rテンプレートはグローバル配布物から独立しています。
テンプレートを明示的に導入したプロジェクトでだけ、R固有の規則と `air.toml` が有効になります。

## 導入

導入前にリポジトリをcommitして作業ツリーをcleanにします。
詳しい手順は `INSTALL.md` を参照してください。

## OpenAI仕様との対応

Codexは `$CODEX_HOME`（既定は `~/.codex`）の `AGENTS.md` をグローバル指示として読みます。
プロジェクト側のAGENTSは作業ディレクトリへ近い順に追加され、後から追加された具体的な指示がグローバル既定を上書きします。
instruction chainの既定上限は32KiBですが、この配布物は上限を変更せず、グローバルAGENTSを8KiB以下に保ちます。

仕様の正本は[OpenAI DocsのAGENTS.mdガイド](https://learn.chatgpt.com/docs/agent-configuration/agents-md)です。
