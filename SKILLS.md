# Skill 配布設計

このリポジトリでは、個人の設計判断、分野固有の解析規約、文書形式の扱い、日本語の技術・学術文章の執筆と推敲を支える9件の個人作成Skillを正本管理しています。

公式・第三者SkillやPluginはCodex標準の仕組みで個別に扱い、このリポジトリではlock管理や同梱を行いません。

## 現行の個人Skill（9件）

| Skill | 用途・役割 | 呼び出し既定 |
| --- | --- | --- |
| [persona](.agents/skills/persona/SKILL.md) | 研究解析コードの設計・整理・差分レビューにおける本人の判断基準 | 自動選択可 |
| [research-project-reorganization](.agents/skills/research-project-reorganization/SKILL.md) | 指定成果を再現・理解・再実行しやすい最小構成への再編 | 明示呼出し（`$research-project-reorganization`） |
| [create-docx-redline-diff](.agents/skills/create-docx-redline-diff/SKILL.md) | 元原稿と改訂版DOCXからの細粒度変更履歴付きDOCX作成 | 自動選択可 |
| [edit-xlsx-preserving-format](.agents/skills/edit-xlsx-preserving-format/SKILL.md) | standalone `.xlsx` の新規作成と、書式・数式・構造を保った局所更新 | 明示呼出し（`$edit-xlsx-preserving-format`） |
| [r-publication-figures](.agents/skills/r-publication-figures/SKILL.md) | Rでの論文図作成。文字・凡例・パネル配置と掲載寸法の調整 | 自動選択可 |
| [fungal-its-phylogeny](.agents/skills/fungal-its-phylogeny/SKILL.md) | 菌類ITS系統解析。参照配列の選定、学名校正、支持値の診断と系統樹の作図 | 自動選択可 |
| [sra-submission](.agents/skills/sra-submission/SKILL.md) | NCBI SRA登録。メタデータの事前確認と承認後の登録・転送 | 明示呼出し（`$sra-submission`） |
| [botanical-photo-to-blender](.agents/skills/botanical-photo-to-blender/SKILL.md) | 植物写真からの3D復元。写真・文献とBlenderモデルの照合、推定部分の明示 | 明示呼出し（`$botanical-photo-to-blender`） |
| [japanese-tech-writing](.agents/skills/japanese-tech-writing/SKILL.md) | 日本語の技術・学術文章の構成改訂、緩急調整、自然化 | 自動選択可 |

### 設計判断とプロジェクト再編の使い分け

- 「この処理を共通化すべきか」「この差分をレビューして」など、依頼範囲内の設計判断には `persona` を使います。自動選択されても、プロジェクト全体の再編やBookの作成は始めません。
- 「採用した図表を再現できるようにプロジェクトを整理して」と依頼するときは `$research-project-reorganization` を明示します。指定成果から入力と処理をたどり、再編、検証、段階的なcommit、README・Book・単独HTML・環境記録の作成まで進めます。

再現範囲が決まると、再編手順の中で必ず `persona` を使って構成を決めます。`$persona` を別途指定する必要はありません。たとえば表をまとめてよいかは `persona` で判断し、統合後に条件ごとの値を元表と照合する手順は `research-project-reorganization` に従います。日本語の推敲には `japanese-tech-writing` を参照します。

## 導入と検証

個人Skillは `.agents/skills/` を正本とし、`scripts/manage-personal-skills.sh` で `$CODEX_HOME/skills/` へシンボリックリンクを作成します（詳細は [`INSTALL.md`](INSTALL.md)）。

```sh
# 必要なSkillを選択して導入
bash scripts/manage-personal-skills.sh inspect --skill persona --skill r-publication-figures
bash scripts/manage-personal-skills.sh dry-run --skill persona --skill r-publication-figures
bash scripts/manage-personal-skills.sh install --skill persona --skill r-publication-figures
bash scripts/manage-personal-skills.sh validate --skill persona --skill r-publication-figures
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
