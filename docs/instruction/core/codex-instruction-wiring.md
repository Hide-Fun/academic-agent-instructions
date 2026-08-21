# Codex instruction の配線

この文書は、Codex が `AGENTS.md` 系の文書を探索する範囲と、`docs/instruction/` へ分離した詳細ガイドを確実に読むための配線を定めます。
指示本文の分類と配置は `docs/instruction/core/documentation-organization.md` を参照してください。

## 自動読込と明示的な読込

Codex は run または TUI session の開始時に、global scope と project scope の `AGENTS.md` 系を探索して instruction chain を構築します。
通常の Markdown リンク先はこの探索対象ではないため、`AGENTS.md` にパスを書くだけでは詳細ガイドの内容まで instruction chain に入りません。

ルート `AGENTS.md` には、全作業で必要な規則と、作業開始時に明示的に開く文書の順序を置きます。
長い手順や専門領域別の判断基準は `docs/instruction/` に置き、ルートから「参照」だけでなく「開く」という実行可能な指示で接続します。

## Codex の探索順

Project scope では、Codex は通常 Git root から現在の作業ディレクトリまでを順に探索します。
各ディレクトリでは、`AGENTS.override.md`、`AGENTS.md`、設定済み fallback filename の順に確認し、最初の非空ファイルを一つだけ採用します。

採用した文書は root 側から作業ディレクトリ側へ結合されるため、作業ディレクトリに近い指示が後に置かれます。
既定では、結合後の instruction chain が 32 KiB に達すると、それ以降の文書は追加されません。

探索は現在の作業ディレクトリで止まります。
Codex をリポジトリルートから開始した場合、編集対象が下位ディレクトリにあっても、その下位の `AGENTS.md` は自動では追加されません。

## 配置の判断

- リポジトリ全体で常に必要な開始手順、禁止事項、品質確認はルート `AGENTS.md` に置く。
- 詳細な共通規則は `docs/instruction/` に置き、ルート `AGENTS.md` またはタスク別索引から明示的に開かせる。
- 特定ディレクトリだけで異なる規則は、そのディレクトリの `AGENTS.md` に置く。
- 下位 `AGENTS.md` に依存する作業は、Codex をそのディレクトリまたは配下から開始するか、作業開始時に対象文書を明示的に開く。
- `AGENTS.override.md` は同じディレクトリの `AGENTS.md` へ追記する仕組みではなく、置き換える仕組みとして扱う。
- 一時的な override は目的が終わったら除き、共有する恒常ルールは通常の `AGENTS.md` または `docs/instruction/` へ戻す。
- `project_doc_fallback_filenames` に依存する別名は、利用環境の設定が共有されていない限り、配布用 instruction の正本にしない。

## 変更後の確認

`AGENTS.md` 系の文書は起動時に読み込まれるため、実行中に変更しても現在の instruction chain は再構築されません。
変更後は新しい Codex run で、読み込んだ instruction source と優先順を確認します。

```bash
codex --ask-for-approval never "List the instruction sources you loaded, in precedence order."
codex --cd <subdir> --ask-for-approval never "List the instruction sources you loaded, in precedence order."
```

二つ目の確認は、下位 `AGENTS.md` または `AGENTS.override.md` を追加した場合だけ実行します。
Codex を実行できない環境では、未確認の作業ディレクトリと instruction file を報告してください。

## 公式仕様

- [Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
