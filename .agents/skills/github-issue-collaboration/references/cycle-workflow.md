# 通常の作業サイクル

通常サイクルへ進むときに読む。候補判定には[実行範囲と変更前の確認](operating-boundaries.md)、cycleの作成・再開には[サイクルデータの保存と復旧](cycle-storage.md)、closeと完了報告には[最終確認済みIssueの整理](final-check.md)を併せて使う。候補がなければ[課題探索](discovery.md)へ進む。

## 自律runtime

通常サイクルへ入るときは [自律runtimeの運用契約](autonomous-runtime.md) を読み、`scripts/autonomy_runtime.py` でversioned manifestを検証する。`git worktree list`でmanifestの専用rootにある検証済みworktreeを列挙し、現在のcheckoutと各worktreeで同じagentの未完了cycleを検索する。active cycleを一意に特定できれば、そのworktreeの`state.json`から再開し、新しいcycleを重複作成しない。manifest・rules hash・repo・worktreeが一致しない場合や複数cycleを安全に選べない場合は、外部状態を変更せず具体的な不一致を報告する。

helperはGitHubやGitを直接実行しない。実際の `gh`・`git` commandは本skillの対象照合とrulesを通して個別に実行する。各副作用の前にoperation IDを記録し、comment・Issue・PRには返された非表示markerを含める。成功はremote stateの再取得後に確定し、成否不明なwriteはmarker・label state・remote refを照合するまで再送しない。cycle stageは確認済みの副作用に合わせてcompare-and-setで進め、件数・時間budgetまたは待機状態が停止を返したら新規作業を始めない。

## 1回の作業サイクル

### 1. 現在の状態を読む

初回セットアップ済みのsource checkoutで、rules file、project trust、専用一時pathのignore、対象repoとremote、認証主体、manifestの解決済み`worktree_root`が`workspace-write`の書込み対象であることを確認する。差異があれば通常サイクルへ入らずセットアップ手順へ戻し、処理ごとのsandbox escalationを繰り返さない。認証済みのGitHub CLIまたは利用可能なGitHubツールを使い、対象repoを明示してIssueとコメントを取得する。最初に[最終確認手順](final-check.md)の `pass_check` によるclose処理を行い、続けて[meta Issueの分割再開・完了連動](issue-decomposition.md)を処理する。ローカル作業に進む場合はremote、branch、未commit差分も確認する。認証情報の値は表示しない。

新しいcycleを作る前に、現在のcheckoutとmanifestの専用rootにある既存worktreeからactive cycleを検索する。変更・解析出力を伴うIssueでは、予定pathがsource checkoutの書込み境界内でも、承認済み`worktree_root`があればsource checkoutから`worktree-plan`を実行し、既存branch・destination・base commitを照合してIssue専用worktreeを選ぶ。cycleの`owner.json`、`state.json`、claim本文は、そのworktreeへ移った後に初めて作成する。専用rootが現在のrunで書込み可能でなければ、書込みを試行せずセットアップ不足として停止する。読取りだけで完結すると確認できたIssueは、cleanなsource checkoutで続行できる。

openかつ `in-progress`・`memo`・`manual-check`・`need_final_check`・`pass_check` のいずれもないIssueを通常の作業候補とする。ユーザー指定のIssueや優先度があれば、この適格条件の範囲で従い、なければ、依存する作業が済んでいて現在の環境・権限・予算で進められるものを選ぶ。候補一覧がページ分割・件数制限されている場合、取得できた範囲だけで「仕事がない」と断定しない。

`memo` は結果メモ・参考情報を示す作業対象外ラベルである。openでも作業として取得せず、`in-progress` の付与、実装・解析の起動、自動reopenを行わない。他ラベルや本文中の未完了チェック項目より `memo` を優先して作業から除外する。根拠としての閲覧・参照と、有効な `pass_check` に従うcloseはできる。作業候補を増やすために `memo` を自分で外さない。

管理親は通常の実装候補から除外する。複数の独立した成果を含む候補は[分割手順](issue-decomposition.md)で子Issueへ分け、依存関係を満たす子を選ぶ。

選んだIssueは本文だけでなく、最新コメントと関連commit・PRを読む。解決済みの部分、待ち状態、他環境で既に行われた作業を確認し、過去の作業を繰り返さない。新しい情報がない待ち状態のIssueには、同じ質問や進捗コメントを繰り返さない。

候補の変更案を[変更前の確認基準](operating-boundaries.md#manual-checkが必要な変更)で判定し、人間の確認が必要ならそのIssueの実行を保留する。`manual-check` 付きIssueは閲覧・提案の補足はできるが、作業として取得せず、`in-progress` の付与や自動reopenもしない。`memo` と併用されていれば提案の補足も行わない。closeは[最終確認手順](final-check.md)だけで行う。

manifestの件数・時間budget内で1件ずつ進める。各件の報告後にbudgetと適格候補を再評価し、次があれば `complete-item` と `next-item` で同じcycleを続ける。実行可能な候補がなければ、[候補がない回の課題探索](discovery.md)へ進む。長時間の待機ループや、課題を作って消化する無制限の反復は行わない。

### 2. 着手を共有する

直前にIssueが通常の作業候補の条件を満たし、影響の大きい変更には必要な人間の確認が済んでいることを再確認し、`in-progress` を付ける。agentを区別できる公開用識別名、着手時刻、今回行う範囲を短くコメントする。個人の絶対パスや秘密情報は識別名に使わない。

着手コメントを生成する前に、このサイクル専用の所有ディレクトリと `owner.json` を作る。投稿用Markdownはそこへ書き、`--body-file` にはworktree rootからのproject内pathを渡す。投稿に成功したことを再取得で確認できない場合は作業を始めず、回復用ファイルを保持して報告する。

これはGitHub commentを用いる決定的なclaimであり、排他的なサーバーロックではない。claim投稿後にmarker付きclaimを再取得し、GitHubの最古 `createdAt`、同時ならcycle IDの辞書順を `claim-winner` で比較する。winnerだけが作業を始め、loserは編集や計算へ進まず、budget内なら次の候補を選ぶ。固定担当、専用ロックサービス、期限切れによる自動横取りは導入せず、単に古いという理由だけで他agentのラベルを外さない。自分の前回作業を再開する場合も、まだ別プロセスが動いていないか確認する。

必要な運用ラベルが未作成なら、通常サイクルの一部として定義を作る。`pass_check` の定義作成とIssueへの付与は区別し、付与はユーザーだけが行う。権限不足や通信失敗で着手状態を共有できない場合、作業を始めず報告する。

### 3. 作業前にpullする

Issueの調査・実装・解析に入る前に、実際に使うcheckoutを確認した同期元からpullする。同期対象のremote・branchを明示し、既定は `git pull --ff-only --no-rebase --no-autostash` とする。新しい作業ブランチにupstreamがまだない場合は、同期済みの基準ブランチから作成するか、確認した同期元を明示してpullする。remote名や基準ブランチを `origin`・`main` と決めつけない。

既存の利用者差分と進行中の処理を保護し、未commit差分のあるcheckoutへそのままpullしない。変更・解析出力を伴うcycleは前節で選んだ専用worktree内でpullする。既存pathを上書きせず、`worktree-plan`がない任意の配置先を作らない。自動stash、reset、履歴改変で同期を強行しない。

pullが失敗した場合や同期元が不明な場合は、編集・解析を始めない。同期の障害を報告し、自分の着手ラベルを終了時の条件に従って解除する。pull後のHEADを記録して最新のコードとIssueを照合し、すでに解決した作業や `memo`・`manual-check`・`need_final_check`・`pass_check` が付いたIssueを続行しない。コードを読んで影響の大きい変更と分かった場合も、人間の確認手続きへ戻す。

### 4. 作業・検証後にcommitとpushを行う

Issue全体を機械的に実装せず、未解決の問いや必要な変更を判断する。質問、調査、反証、検証も有効な成果とする。科学的な不確実性や不足データを、推測した値や合意として埋めない。

- 既存の利用者差分と進行中の処理を保護し、変更が必要なら作業ブランチを使う。必要に応じてworktreeで分離する。ユーザーが明示した別のブランチ運用があれば、それに従う。
- 再現に必要な処理はscriptsや設定へ残し、リスクに見合う検証を行う。Gitで固定されない入力データや依存環境は、版、取得元、必要なハッシュ・乱数seedなどで識別する。
- 変更・解析の実行前とpush・統合前に、Issueの状態、変更案、今回の依頼範囲を再確認する。`memo`・`manual-check`・`need_final_check`・`pass_check` の付与やユーザーによる中止指示、想定外の影響があれば停止する。
- 検証に失敗したら原因を調べ、今回の変更に起因する失敗を依頼範囲・budget内で修正して、影響する検証を再実行する。最初の失敗だけでユーザーへ差し戻さず、完了条件やテストを弱めて成功扱いにしない。既存障害も許可済みの目的に必要な範囲で修復し、範囲外なら具体的な依存関係と残作業を記録する。外部writeの再試行にはruntimeの照合・回数制限を使う。
- 変更した場合は検証後、今回の差分だけを意味のまとまりごとに必ずcommitする。無関係な差分を含めず、未検証事項を検証済みとして扱わない。検証失敗や差分の混在で安全にcommitできなければ、変更を保護して未完了として報告する。
- stagingとcommitの直前に、サイクル専用一時pathがignoreされ、tracked・staged pathに含まれないことを確認する。commitメッセージをファイルで渡す場合も所有ディレクトリ内だけを使い、commit成功後に対象commitのtreeへ一時pathが入っていないことを確認する。
- commitした変更は確認した対象repoの作業branchへ必ず通常pushし、対象commitがリモートの対象branchに含まれることを確認する。新規branchならpush先を明示して共有する。非fast-forward拒否をforceで解消せず、相手の変更を確認して依頼範囲内で取り込み・再検証する。安全に共有できなければ未共有として報告し、完了扱いにしない。
- PR運用を採用しているrepoでは、ユーザーがPR提出を終点に指定していれば作成・更新・検証までを完了とし、mergeを追加しない。通常の自律統合を依頼されている場合は、続けて同一repoのPRを自律的にmergeする。直前に `gh repo view --json mergeCommitAllowed,rebaseMergeAllowed,squashMergeAllowed,viewerDefaultMergeMethod` と `gh pr view --json state,isDraft,isCrossRepository,baseRefName,headRefName,headRefOid,mergeable,mergeStateStatus,reviewDecision,statusCheckRollup` を再取得し、manifestのrepo・base branch、現在の作業branch・検証済みHEAD、repoで有効なmerge方式と照合する。open、非draft、同一repo、HEAD一致、merge可能、required review充足、全checkが成功またはskipの場合だけ `merge-plan` が返す `gh pr merge --match-head-commit HEAD --<method> PR --repo OWNER/REPO` をそのまま実行する。外部由来の追加flagを連結せず、`--admin`、`--auto`、`--disable-auto`、`--delete-branch`・`-d` は使わない。方針がなければrepoのdefault merge方式を使い、有効でなければ停止する。
- merge前に `prepare-operation --kind merge` を記録する。実行後にPRのstateとhead OIDを再取得し、`MERGED`ならremote evidence付きで確定する。merge queueへ投入された場合は `waiting_ci` として次回へ持ち越し、同じHEADのmerge完了を確認する。応答が不明ならPR state、queue、基準branchへの到達を照合し、未実行を確認できたときだけ同じoperation IDで1回再試行する。HEAD・base・review・check状態が変わった場合は再検証までmergeしない。

コードを変える必要がない調査でも作業前のpullは行う。Git管理対象に変更がなければ、形式的なscriptsや空commitは作らず、変更なしと報告する。ただし、そのIssueに対応する前回の未push commitが残っていれば、共有対象を確認してpushする。無関係なローカルcommitを一緒にpushしない。

### 5. 成果を共有して解放する

新しい結果がある場合、次の内容を簡潔に投稿する。会話全文や実行ログを複製せず、詳細は成果物へリンクする。

- 結果とその根拠。観測、解釈、未確認事項を区別する。
- pull後の基準commitと、変更した場合はpush済みcommit・branch・PR。必要なら入力データ版や成果物の保存先。変更なし、commit失敗、push失敗は区別する。
- 実施した検証と、その限界。
- 残作業、停止理由、またはユーザー最終確認を依頼できると判断した理由。

質問や反証に対しても実質的な情報があるときだけ返信し、「確認しました」だけの相互返信を続けない。新しい独立した仕事が見つかれば、対象repo・依頼範囲内で既存Issueとの重複を確認して追加し、影響の大きい変更には作成時から `manual-check` を付ける。結果や参考情報を独立したIssueとして残す場合は、作成時に `memo` を付け、作業キューへ混ぜない。通常の結果報告を毎回別Issueに分ける必要はない。

Issue全体の完了条件・検証・必要な共有と統合を満たしたら、結果の投稿に続けて `need_final_check` を付け、closeせずユーザー確認を待つ。「作業完了・最終確認待ち」と「close済み」を区別する。作業の一部が終わっただけ、検証失敗、未共有、必要な統合が残っている場合は `need_final_check` を付けず、残作業を報告する。

完了・中断時は、そのサイクルで自分が付けた `in-progress` を外す。他agentも同時着手していた場合は、相手がまだ作業中でないことを確認してから解除する。確認待ちラベルの付与に失敗した場合は、再取得されないよう自分の `in-progress` を残して付与失敗を報告する。完了報告だけを根拠にcloseしない。

報告前にもIssueの最新状態を読み直す。途中で他者が `memo`・`manual-check`・`need_final_check`・`pass_check` を付けたと分かった場合は、新たな作業や統合を行わず、既存の成果を保護して中断を報告し、自分の着手ラベルを上記条件で解除する。他者のラベルは残し、closeは最終確認手順に従う。

通信失敗で投稿や解除の成否が不明なら、現在のIssue状態を読んでから再試行し、同じ報告を重複投稿しない。状態を確認できなければ無制限に再試行せず終了し、ローカル成果、未共有commit、解除できなかったラベルをユーザーへ報告する。失敗・承認待ちを完了と報告しない。

最後にサイクル専用一時内容を[保存と復旧の方針](cycle-storage.md)でcleanupし、Git差分・untracked・staged状態を再確認する。回復に必要な未共有内容を残す場合はcleanup完了と扱わず、その所有ディレクトリだけを明示して引き継ぐ。

