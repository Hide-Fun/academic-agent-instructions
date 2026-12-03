# Skill 配布設計

このリポジトリでは、モデル単独の汎用知識では代替できない「個人の設計判断」「分野固有の解析規約」「壊れやすいファイル形式の安全な編集」「多段階の日本語原稿改稿」に絞り、7件の個人作成Skillを正本管理しています。

公式・第三者SkillやPluginはCodex標準の仕組みで個別に扱い、このリポジトリではlock管理や同梱を行いません。

## 現行の個人Skill（7件）

| Skill | 用途・役割 | 呼び出し既定 |
| --- | --- | --- |
| [persona](.agents/skills/persona/SKILL.md) | 研究解析コードの設計・整理・差分レビューにおける本人の判断基準 | 自動選択可 |
| [research-project-reorganization](.agents/skills/research-project-reorganization/SKILL.md) | 指定成果を再現・理解・再実行しやすい最小構成への再編 | 明示呼出し（`$research-project-reorganization`） |
| [create-docx-redline-diff](.agents/skills/create-docx-redline-diff/SKILL.md) | 元原稿と改訂版DOCXからの細粒度変更履歴付きDOCX作成 | 自動選択可 |
| [edit-xlsx-preserving-format](.agents/skills/edit-xlsx-preserving-format/SKILL.md) | standalone `.xlsx` の新規作成と、書式・数式・構造を保った局所更新 | 明示呼出し（`$edit-xlsx-preserving-format`） |
| [rdna-phylogeny](.agents/skills/rdna-phylogeny/SKILL.md) | SSU・ITS・LSUの領域別整列・トリミング・連結とIQ-TREE3系統推定 | 明示呼出し（`$rdna-phylogeny`） |
| [japanese-tech-writing](.agents/skills/japanese-tech-writing/SKILL.md) | 日本語の技術・学術文章の構成改訂、緩急調整、自然化 | 自動選択可 |
| [gemini-japanese-markdown](.agents/skills/gemini-japanese-markdown/SKILL.md) | 内蔵ブラウザのGemini改稿＋原文との完全性照合＋日本語推敲 | 自動選択可 |

Skill間の連携：
- `research-project-reorganization` は設計判断で `persona`、文書仕上げで `japanese-tech-writing`（明示依頼時は `gemini-japanese-markdown`）を参照します。
- `gemini-japanese-markdown` は推敲工程で `japanese-tech-writing` を参照します。

## 導入と検証

個人Skillは `.agents/skills/` を正本とし、`scripts/manage-personal-skills.sh` で `$CODEX_HOME/skills/` へシンボリックリンクを作成します（詳細は [`INSTALL.md`](INSTALL.md)）。

```sh
# 必要なSkillを選択して導入
bash scripts/manage-personal-skills.sh inspect --skill persona --skill rdna-phylogeny
bash scripts/manage-personal-skills.sh dry-run --skill persona --skill rdna-phylogeny
bash scripts/manage-personal-skills.sh install --skill persona --skill rdna-phylogeny
bash scripts/manage-personal-skills.sh validate --skill persona --skill rdna-phylogeny
```

構造とリンク管理スクリプトの回帰検査は次で実行します。

```sh
bash scripts/check-skills.sh
```

## 保守方針

- **依頼から決めることと、Skillが決めることを明確にする**。対象・成果物・共有範囲は依頼と既存資料から確定する。Skillには個人の判断軸、科学上の必須制約、ファイル固有の落とし穴、未確定時の扱い、完了を判定する証拠を残す。
- **実装手段は必要な範囲で指定する**。形式の保持や再現性に効く手段は指定し、同じ要件を満たせる選択はエージェントに委ねる。補助スクリプトの対応範囲は実装を正本とする。
- **参照層の最小化**：単機能Skillは `SKILL.md` で完結させ、モード別の判断軸や長い対比例がある場合だけ `references/` へ分離する。
- **権限と原本の保護**：原本保護、未承認の外部送信・公開操作の禁止、Rパッケージや外部ツールの無断導入禁止を維持する。
