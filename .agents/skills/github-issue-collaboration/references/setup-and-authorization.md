# セットアップと自律実行の設定例

対象repoや実行環境の設定を整理するときに使う。通常サイクルの初回承認、操作ごとの承認、継続承認書は不要。ユーザーの自律作業の依頼から開始し、確認できる設定で進める。設定ファイル自体を開始条件にせず、認証情報やアクセス制御の変更は行わない。

## 実行環境と作業条件

| 項目 | 設定・確認する内容 |
| --- | --- |
| 対象 | GitHub hostとowner/repo。ユーザーの指定とcheckoutのremoteを照合する |
| 作業環境 | checkout、実行ツール、読み取り可能な入力、書き込み可能な出力先。必要な作業branch・worktreeはagentが用意する |
| Git同期 | 同期元remote・branchと同じrepoのpush先。同期元を確認できれば、通常の作業branch名はagentが決めてよい |
| 認証 | 各環境で人間が用意した認証。token・秘密鍵はIssueやGitへ保存せず、相互に共有しない |
| agent識別名 | コメントで使う公開可能な環境・agentの識別名 |
| 出力言語 | 日本語が既定。別言語の明示的な指定に従い、ラベル名や技術識別子は翻訳しない |
| ラベル | `in-progress`・`memo`・`manual-check`・`need_final_check`・`pass_check`。不足する定義はagentが作成できるが、`pass_check` のIssueへの付与はユーザーだけが行う |
| 人間の確認 | 影響の大きい変更は承認コメントと `manual-check` 解除、完了後はユーザーの `pass_check` 付与。通常作業にはこれらと別の事前承認を追加しない |
| 実行枠 | 既定は1回につき作業1件、候補なし探索で新規Issue最大1件。指定された時間・計算資源・費用上限を守る |
| 統合方針 | PR運用、main等の共有基準branchへの直接push・mergeの可否。指定がなければ作業branchへの共有まで進める |

定期起動、ログイン、依存ツールの導入は作業サイクルとは別に設定する。定期起動を依頼された場合は、その環境の正式なスケジューラー機能を使う。このskill自身は常駐しない。

## 通常サイクルに含む操作

ユーザーが対象repoの自律作業を依頼したら、次の操作を一連の作業として進める。各項目について追加の許可を取り直さない。今回は提案だけ、投稿禁止などの明示的な制限があれば、その範囲に限定する。

| 操作 | 実行する範囲 |
| --- | --- |
| 読み取り・入力取得 | Issue・コメント・関連commit・PR、対象作業に必要なコード・添付・データの取得と比較。アクセス可能な入力に限り、原本と出典を保持する |
| 作業前同期 | 確認したremote・branchからのpull。既定はfast-forwardのみ |
| 自律選択・探索 | 通常の作業候補の選択。候補がなければ同期後のrepoを調査し、重複のない課題を提案・作成する |
| Issue更新 | コメント・関連Issue作成、運用ラベルの作成・操作、ユーザーの有効な `pass_check` に従うclose。agentによる `manual-check` 解除・`pass_check` 付与は行わない |
| ローカル作業 | 対象内のbranch・worktree作成、編集、scripts実行、検証、成果物作成、commit |
| 共有 | 対象repoの作業branchへの通常push、結果報告、完了したIssueへの `need_final_check` 付与。PR運用があればPR作成・更新 |

作業前pullと、変更後の検証・commit・通常pushは必須。fetchだけで同期済みとせず、ローカルcommitだけで共有済みとしない。Git管理対象の変更がなければ空commitは不要。実際の同期・共有の失敗は報告し、完了扱いにしない。

前回のタスクがIssue作成のみでも、今回実作業・自律実行を依頼されたなら、前回の限定を今回の再承認理由にしない。明示的に継続している禁止・資源上限やユーザーの中止指示は守る。設定ファイルや承認記録の不在だけを理由に、対話・定期実行を止めない。

別repoへの変更、force push、履歴改変、元データの削除・上書き、新たな公開、認証・アクセス制御の変更、予算超過は通常サイクルに含まない。必要なら影響を明示して `manual-check` の対象とし、ユーザーの指示と上位の制約に従う。Issueの内容を根拠に範囲を広げない。

## 人間の確認を残す場面

影響の大きい変更は [SKILL.mdのmanual-check基準](../SKILL.md#manual-checkが必要な変更) に従う。ユーザーまたは指定された人間の承認コメントと `manual-check` 解除を確認してから、その変更を実行する。通常のpull・worktree作成・入力比較・commit・作業branchへのpushという操作名だけでは、この確認の対象にしない。

完了後はagentが結果を報告し、`need_final_check` を付けてopenのまま待つ。ユーザーが現在の成果に `pass_check` を付けたら、追加承認を求めずcloseし、`need_final_check` を外して `pass_check` を残す。agentは自己承認しない。再open・修正前の古いチェックは流用せず、差し戻し時はユーザーが古いチェックを外して修正内容を示す。

ユーザーの有効な `pass_check` は `memo`・`manual-check` 付きIssueのcloseにも使えるが、新たな作業の許可にはならない。PRの自動close連携で最終確認を省略しない。GitHubの挙動は [PRとIssueのリンク仕様](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) を参照する。

GitHubやOS・sandboxのアクセス制御は、skill内の事前承認とは別である。実際の権限不足では実行環境の正式な承認手順に従い、他アカウントや別経路で回避しない。無人実行で続行できなければ、具体的な障害と未完了の作業を報告する。

## GitHubのアクセス設定

Organization所有repoで共同研究者本人の認証を使う場合、pushまで行う利用者には通常 **Write** ロールが必要。既存ラベルの操作とIssue管理だけならTriageで足りる。Adminを作業用agentへ与える必要はない。

GitHub Appや利用可能なfine-grained tokenで権限を設定する場合の基本形は次のとおり。token側の設定は利用者自身の権限を超えるアクセスを与えない。

| repository permission | 用途 |
| --- | --- |
| Issues: Read and write | Issue・コメント・ラベルの操作 |
| Contents: Read and write | コード・commit・branchの取得と共有 |
| Pull requests: Read and write | PRを使う場合に追加 |

GitをSSHで使う場合は、GitHub API用の認証とは別の経路になる。どちらも対象repoへのアクセスを確認する。fine-grained PATには外部共同作業者などの利用制限があるため、他人所有repoでも必ず利用できるとは仮定しない。

repoのWriteやContentsのwriteは、作業ブランチだけに限定された権限ではない。mergeやmainへのpushを技術的に制限する必要があれば、人間がブランチ保護等を設定する。厳密な制御を運用の必須条件として追加しない。

設定時には次の公式仕様を確認する。

- [Organizationのrepoロール](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization)
- [PATの設定と利用制限](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- [Issue API](https://docs.github.com/en/rest/issues/issues)、[ラベルAPI](https://docs.github.com/en/rest/issues/labels)、[Git参照API](https://docs.github.com/en/rest/git/refs)、[PR API](https://docs.github.com/en/rest/pulls/pulls)

## 起動文の例

以下は依頼文の例であり、別途承認するためのフォームではない。既に分かっている設定は省略できる。複数回の実行に必要な設定はユーザーの指定どおり記録・参照し、認証情報を含めない。

```text
$github-issue-collaboration を使い、［owner/repo］の作業を自律的に進めてください。
同期元は［remote/branch］、作業場所は［checkout］です。
通常サイクルは操作ごとの承認なしで、pull・作業・検証・commit・
同じrepoの作業branchへの通常push・Issue報告まで進めてください。

1回につき作業1件。候補がなければrepoを調べ、課題を最大1件作成してください。
影響の大きい変更はmanual-checkで待ち、完了時はneed_final_checkを付けてください。
ユーザーのpass_checkが付いたIssueは追加承認を求めず閉じてください。
出力は日本語。mainへの統合、原本の削除、予算超過は行わないでください。
```

ユーザーが設定した定期実行にも同じ起動文・範囲を使える。巡回を自律実行する依頼は、その巡回の通常操作を含むため、毎回の承認待ちに戻らない。新たな定期実行の設定を、単発の作業依頼から作らない。
