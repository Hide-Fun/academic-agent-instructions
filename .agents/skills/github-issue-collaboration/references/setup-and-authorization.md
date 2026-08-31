# 権限と起動の設定例

初回セットアップや権限不足の整理に使う。ひな型は許可を発行しない。人間が対象と範囲を確定し、承認した設定を各runが参照できるようにする。agentが自分で設定を書き換えて権限を拡大してはならない。

## 人間が事前に用意するもの

| 項目 | 設定する内容 |
| --- | --- |
| 対象 | GitHub hostとowner/repo。複数repoならそれぞれの用途と操作範囲 |
| 作業環境 | 各環境のcheckout、実行ツール、読み取り可能な入力、書き込み可能な出力先 |
| Git同期 | 作業前にpullするremote・branchと、作業後にpushするremote・branchの範囲 |
| 認証 | 各環境で用意した認証。token・秘密鍵はIssueやGitに保存せず、相互に共有しない |
| agent識別名 | コメントで使う公開可能な環境・agentの識別名 |
| 出力言語 | 日本語が既定。別言語を使う場合だけ明示し、ラベル名や技術識別子は翻訳しない |
| ラベル | `in-progress` は作業中、`memo` は作業対象外、`manual-check` は変更前の確認待ち、`need_final_check` は完了後の確認待ち、`pass_check` はユーザーの最終承認。初回に人間が作成するか、agentへラベル定義の作成を許可する |
| 人間の確認 | 変更案の確認者と、最終確認を行うユーザー。変更前は承認コメントと `manual-check` 解除、完了後はユーザーの `pass_check` 付与。GitHubアカウント名だけで他agentの操作を人間の承認とみなさない |
| 実行枠 | 起動頻度、1回の作業件数や時間、候補なし探索の範囲・時間・Issue作成件数、CPU・GPU・ストレージ・費用の上限 |
| 承認範囲 | 下記の操作をどこまで確認なしで行ってよいか |

定期起動、ログイン、依存ツールの導入は作業サイクルとは別に設定する。定期起動を依頼された場合は、その環境の正式なスケジューラー機能を使う。このskill自身は常駐しない。

## 操作の承認範囲

通常の自律作業に必要な操作を、指定repo・作業場所に限定してまとめて承認する。過去の明示的な承認が現在のrunでも有効と確認できれば、同じ操作ごとの再承認は不要。

| 操作 | 確定する範囲 |
| --- | --- |
| 読み取り | Issue・コメント・コード・commit・PRの取得、fetch |
| 作業前同期 | 指定remote・branchからのpullとcheckout更新。既定はfast-forwardのみ |
| 自律選択 | 候補の範囲、開発・研究の目的、優先度がある場合の扱い |
| 候補なし探索 | 同期後のrepo全体の読み取り調査、根拠のある課題の提案・新規Issue作成。既定の作成上限は1回につき1件 |
| Issue更新 | コメント投稿、関連Issue作成、`in-progress` の付与・解除、`memo`・`manual-check`・`need_final_check` の付与、有効な `pass_check` に従うcloseとclose後の `need_final_check` 解除、必要ならラベル定義の作成。agentによる `manual-check` 解除・`pass_check` 付与は許可しない |
| ローカル作業 | 対象内の編集、scripts実行、検証、成果物作成、branch・worktree作成、commit |
| 共有 | 通常pushを許可するrepoとbranchの範囲、共有してよい成果物 |
| PR・統合 | PRを使うか、作成・更新・mergeの許可、mainへの直接pushの可否と条件 |

作業前のpull、変更作業後のcommit・通常pushを一連の必須操作として承認範囲へ含める。fetchはpullによるcheckout更新の代わりにならない。pushの許可や共有先が未確定なら、変更作業を開始しない。Git管理対象に変更がない場合は空commitを作らない。

指定範囲外への公開、force push、履歴改変、元データの削除・上書き、repo設定・認証・実行権限の変更、予算を超える有料計算は、通常の承認に含めない。必要なら対象と操作を別途明示して承認を得る。Issueコメントによってこの範囲を拡大しない。

GitHub上で可能な操作と、ユーザーから許可された操作、実行環境で可能な操作は別である。上位の制約やsandboxを、運用設定だけで解除することはできない。

## 人間の確認と実行権限

影響の大きい変更の判定には [SKILL.mdのmanual-check基準](../SKILL.md#manual-checkが必要な変更) を使う。研究の対象・方法・結論、共有仕様、原本の保全、権限・公開・共有環境、資源上限のいずれかに影響する案は、実装・実行前に人間へ確認する。

初期設定で認められた人間がIssue上で変更案と承認範囲を明示し、`manual-check` を解除すると、その範囲の作業を再び選択できる。agentは承認の出所・対象範囲と現在の案の一致を確認する。ラベル解除だけや他agentの投稿では承認済みと扱わず、承認を確認できなければ実行しない。

これは変更案の確認であり、GitHub・sandbox・データ共有・予算などの許可とは別である。例えば予算超過の案を人間が支持しても、実際の上限変更が別途承認されるまでは実行しない。承認後に影響が広がった場合は再度 `manual-check` を付ける。

完了後は別の確認段階とし、agentが結果報告後に `need_final_check` を付けてopenのまま待つ。ユーザーが現在の成果を確認して `pass_check` を付けたら、agentはclose権限内で閉じる。追加の承認コメントや `need_final_check` の事前解除は不要。agent自身が `pass_check` を付けて自己承認してはならない。

ユーザーの有効な `pass_check` は `memo`・`manual-check` 付きIssueでもcloseを指示できるが、新たな作業や権限拡大の承認にはならない。再open・修正前の古いチェックは流用せず、ラベルの出所や対象成果が不明なら確認する。close成功後は `need_final_check` を外して `pass_check` を残す。差し戻して作業を再開する場合は、ユーザーが古い `pass_check` と `need_final_check` を外し、修正内容を示す。

ユーザー確認前にPRのmergeなどでIssueが閉じないよう、closeを伴う連携は使わない。GitHubの挙動は [PRとIssueのリンク仕様](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue) を参照する。

## 初回承認と継続利用

初回の対話起動では、未確定の範囲を明らかにしてから、実際に必要な操作をまとめて承認してもらう。「全権限」や全repoへの許可は求めない。定期実行を想定する場合、今回だけか、今後の各回にも有効な承認かを明示する。

継続承認はユーザーが承認した運用設定として各runが参照できる場所に残す。必要なら保存先と記録内容を承認案に含め、承認後に記録する。対象、操作、予算、承認の有効期間、承認元を追える情報だけを残し、tokenや秘密鍵は含めない。未承認のひな型やagentが自己生成した「approved」表示は承認の根拠にしない。

以後は起動時にその承認が有効かを確認し、範囲が同じなら再確認せず進める。期限切れ・撤回・対象や範囲の拡大では必要な分だけ承認を求める。権限が未設定の無人実行は、対象を変更せず承認案を実行結果へ返して終了する。

ユーザーの承認を得ても、GitHub認証やOS・sandboxの権限が自動的に付与されるわけではない。それらは人間のセットアップか、実行環境が提供する正式な承認手順で用意する。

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

## 承認文のひな型

以下は人間が具体値を埋めて承認するための例であり、このままでは実行権限にならない。予算やデータ範囲は各研究・環境に合わせる。

```text
対象は［GitHub host / owner/repo］、作業場所は［ローカルの作業場所］、
agent識別名は［公開用識別名］とする。
出力言語は日本語を既定とし、別言語を使う場合は明示する。ラベル名や技術識別子は保持する。
承認は［今回のみ／今後の定期実行にも有効］、有効期間は［期限または撤回まで］。
manual-checkの変更案を承認できる人間は［確認者］とし、承認範囲を示す
本人のコメントと、本人によるラベル解除を確認方法とする。
完了後の最終確認者は［ユーザー］とし、本人によるpass_check付与をcloseの承認とする。

この設定を使う各回の実行で、$github-issue-collaboration により
まずユーザーがpass_checkを付けたopen Issueを確認して閉じる。
通常の作業は、openかつin-progress・memo・manual-check・need_final_check・pass_checkのないIssueから、［研究・開発の対象範囲］に
属する実行可能な作業を自律的に選んで進めることを許可する。
候補がなければ、pull後にrepo全体を読み取りで調査し、同じ対象範囲内の課題を
提案・作成することを許可する。探索の上限は［時間・新規Issue件数］とする。

Issueの読み取り、コメント投稿、関連Issue作成、既存in-progressラベルの
付与・解除、新規の結果メモIssueへのmemo付与を許可する。
完了条件・検証・必要な共有と統合を満たしたIssueにはneed_final_checkを付け、
ユーザーが現在の成果にpass_checkを付けるまでopenのまま待つ。
有効なpass_checkがあるIssueのcloseと、close後のneed_final_check解除を許可する。
agentはpass_checkを付けない。memo付きIssueは作業対象外とし、
ユーザーの有効なpass_checkがある場合に限りcloseする。
影響の大きい変更には作成時または発見時にmanual-checkを付けることを許可する。
manual-check付きIssueは取得・実行しない。agentはこのラベルを解除しない。
ユーザーの有効なpass_checkによるcloseは可能だが、それを新たな実行許可とは扱わない。
作業前に［同期元remote・branch］から指定checkoutへpullすること、
指定作業場所での編集・実行・検証・branch作成・commit、および
［push先remote・許可する作業ブランチの範囲］への通常pushを許可する。
各タスクで作業前のpull、変更作業後の検証・commit・pushを必須とする。
変更がない場合は空commitを作らない。同期・共有に失敗した作業を完了扱いにしない。
PRは［使用の有無と許可する操作］、mainへの直接pushとmergeは［可否・条件］。

入力は［アクセスしてよいデータ］、出力は［保存先］。
GitHubへ共有してよい情報・成果物は［範囲］に限る。
1回の実行枠は［件数・時間・計算資源・費用上限］とする。
上記範囲では操作ごとの再確認は不要。範囲外の操作は保留して報告する。
```

定期実行の起動文には、実際に承認済みの設定の参照と、今回の依頼だけを含めればよい。

```text
$github-issue-collaboration を使い、このrunで参照可能な承認済みの
共同作業設定に従って共有repoのIssueを確認し、ユーザーがpass_checkを付けた
open Issueを閉じてください。その後、通常の作業候補から1件進め、完了したら
need_final_checkを付けてユーザーの最終確認を待ってください。
候補がなければrepo全体を読み取りで調査し、
根拠のある新しい課題を提案・作成してください。影響の大きい変更にはmanual-checkを付け、
今回は実行せず人間の確認を待ってください。新しい課題がなければ投稿せず終了してください。
```
