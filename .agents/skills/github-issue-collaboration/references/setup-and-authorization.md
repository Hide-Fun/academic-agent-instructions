# 初回セットアップと認可

対象repoでこのskillを初めて自律実行する前、またはGitHub host、owner/repo、認証主体、checkout/worktree、project-local rulesの前提が変わったときに読む。ここで扱う初回セットアップは、セットアップ後の通常サイクルとは別である。

通常サイクルの依頼は、確認済みrulesと上位制約の範囲にあるIssue・label・PR操作、pull、branch/worktree、作業、検証、commit、同じrepoの作業branchへの通常push、検証済みHEADを固定した同一repoのPR merge、結果報告を含む。初回セットアップ完了後は操作ごとの承認を取り直さない。一方、GitHub認証、project trust、rules、ignore、公開範囲、force、履歴改変、admin bypassやauto-merge設定を通常サイクルの依頼から推定して変更しない。

## 明示依頼と実行rules

このSkillの保守や、ユーザーが別途指定したローカル統合に、通常のIssue自律サイクルを自動適用しない。「通常サイクルに含まれない」は、その操作を承認後も禁止する意味ではない。同じ対象・操作・条件の承認は再利用し、会話で承認を取り直さない。実行環境の承認とsandbox制約は別に満たす。

rulesの`forbidden`は承認画面を出さず拒否し、より狭い`allow`を足しても解除されない。明示依頼で扱う操作には`prompt`を使い、通常作業の範囲制御はSkillで行う。`prompt`は一致する呼出しごとに実行環境の承認を要求するため、保存済み`allow`で必ず無確認になるとは説明しない。rulesが`allow`でも依頼範囲が広がるわけではない。

ユーザーが検証済みbranch・commitのローカル反映を依頼した場合は、次の条件で `git merge --ff-only <確認したcommit>` を実行できる。

- 同一repoの指定された反映先branchにいて、tracked・untrackedを含め作業状態がcleanである。
- 反映元の完全なcommit SHAと差分・検証結果を確認し、反映先HEADがその祖先である。
- `--ff-only`と確認したcommit以外のoptionを追加せず、autostash・force・履歴改変・未確認のmerge commitを行わない。
- 実行直前にHEADと作業状態を再確認し、成功後にHEAD一致とclean状態を確認する。分岐・競合・対象変更なら反映だけを保留する。pushは別途依頼された場合だけ行う。

この経路は通常の自律サイクルのPR確認・共有・最終確認を省略する許可ではない。通常cycleでは引き続き検証済みPRの経路を使う。他のmerge形式は`prompt`に一致しても、この手順では実行しない。

承認済み操作が`forbidden`で拒否された場合は、同じ承認を求め続けず、原因のruleと残作業を特定する。rules見直しの依頼があれば、対象のrule・manifestだけを退避して修正・検証する。通常作業の都合で無断変更したり、別command・wrapperで回避したりしない。更新後も旧ruleによる拒否が続く場合は同じcommandを繰り返さず、起動時のrules再読込みを要することを報告する。

## 1. 変更前の確認

最初は読み取りだけで、次を確認する。認証情報の値は表示しない。

1. `git rev-parse --show-toplevel`、`git status --short --branch`、`git remote -v`、現在のbranch/worktreeを読み、ユーザーが指定した対象repo・作業場所・同期元と照合する。
2. remote URLを正規化してGitHub hostとowner/repoを確定する。複数remote、fork、複数checkoutがあり、同期元やpush先を一意に決められなければ、その不足情報だけをユーザーに尋ねる。
3. `gh auth status --active --hostname HOST` で対象hostのactive accountと認証成否を確認する。`--show-token`、`gh auth token`、credential fileの読取りを使わない。
4. `gh repo view OWNER/REPO --json nameWithOwner,url,viewerPermission` と、必要なread-only取得を使い、CLIが見ているrepo、viewer permission、Issue・PRへのread accessを確認する。GitをSSHで使う場合、API認証とGit remote認証は別経路なので両方を区別する。
5. 対象worktreeの `.codex/rules/github-issue-collaboration.rules`、`.github/github-issue-collaboration.json`、Git ignore、既存の `.codex/` project trust、repoの `AGENTS.md` と運用規約を確認する。rules fileやmanifestの存在だけを読込・検証済みの証拠にしない。
6. manifestに`worktree_root`がある場合は、repoの親directoryから解決した絶対pathと、Codexの有効な`sandbox_mode`および`sandbox_workspace_write.writable_roots`を確認する。`config.toml`の内容や認証情報を会話・ログへ表示せず、専用helperの`inspect`結果だけを使う。

### sandbox内で失敗する認証・権限確認

`gh auth status --active --hostname HOST` または `gh repo view OWNER/REPO --json nameWithOwner,url,viewerPermission` がsandbox内で失敗し、ネットワーク・DNS・keychain・credential helper・socketの隔離が原因になり得る場合は、そこで未認証・token無効・権限不足と結論しない。同じargvとcwdの読取りcommandを、正式なescalation機構でsandbox外へ1回だけ直ちに再試行する。実行ツールが `sandbox_permissions` を受ける場合は `require_escalated` と簡潔な `justification` を指定する。会話での確認質問を先に挟まず、project-local rulesまたは保存済み承認の限定prefixを使う。未保存なら実行環境が正式な承認を一度提示できるが、保存済みの同じprefixについて承認を取り直さない。

再試行時にhost、repo、account、引数、credential sourceを変えない。`--show-token`、`gh auth token`、credential fileの読取り、`gh auth login`・`refresh`・`switch` などの認証変更を追加しない。shell wrapper、複合command、広い `gh` prefixを承認対象にしない。sandbox外で成功すればその結果で続行し、同じ再試行も失敗した場合だけ実際のエラーとして扱う。引数誤り、存在しないsubcommandなどsandbox外で改善しないことが明らかな失敗は再試行しない。書込みcommandは、sandbox内の失敗後に送信成否が不明になり得るため、この自動再試行の対象にしない。

sandbox外の再試行後も未認証なら秘密情報を受け取らない。ユーザー自身に `gh auth login --hostname HOST --web` などGitHub CLIの公式フローを実行してもらい、認証が確認できるまで該当操作を停止する。認証済みでも必要なrepo permissionがなければ、対象repoの所有者または管理者による権限付与を依頼して停止する。token文字列、SSH秘密鍵、device codeを会話、Issue、ファイル、Gitへ保存しない。

通常の共有作業で必要なrepo権限の目安は次のとおり。Organization repoでは、pushまで行う利用者は通常Write、Issue管理だけならTriageが目安である。GitHub Appまたはfine-grained tokenでは、Issue操作にIssues read/write、commit・branch共有にContents read/write、PR運用にPull requests read/writeが必要になる。認証方式によってCLIに見えるscope情報が異なるため、scope名だけで成功を断定せず、viewer permissionと実際のread結果を合わせて判断する。権限確認のためにdummy Issue、dummy branch、書込みAPIを作らない。

## 2. 一度だけ求めるセットアップ承認

認証・対象repo・remote・作業場所を確認でき、rulesの配置・更新や専用一時pathのignore追加などセットアップ変更が必要な場合は、変更前に次を一つのセットアップ案としてユーザーへ示し、一度だけ明示承認を得る。

- 対象GitHub host、owner/repo、checkout/worktree、同期元remote・branch、push先。
- `.codex/rules/github-issue-collaboration.rules` へ配置するrules templateと、検証済みHEAD固定のPR mergeを含む許可・禁止command prefix。
- `.github/github-issue-collaboration.json` に固定する対象repo、remote、base branch、push remote、rules hash、runtime・worktree root、1 cycleの件数・時間budget、探索で作成した軽微なIssueを同一cycleで実行するか。
- `gh auth status` と `gh repo view` のsandbox外再試行は同じ読取りcommandに限定し、rulesまたは保存済みprefixの範囲なら再承認せず、未承認なら正式な承認を一度だけ提示すること。
- worktree相対の `tmp/github-issue-collaboration/` を一時領域として使い、必要なら `/tmp/github-issue-collaboration/` を `.gitignore` へ追加すること。
- manifestの解決済み`worktree_root`をCodexの`sandbox_workspace_write.writable_roots`へ追加すること。`workspace-write`を維持し、`approval_policy`、`approvals_reviewer`、network access、`danger-full-access`はこの設定の副作用として変更しないこと。既存`config.toml`は専用backupへ保存し、追加後に現在の実行環境への反映を確認すること。
- project-local `.codex/` layerを信頼する必要があること。project trustはそのrepoの設定を有効にする判断であり、GitHub認証やrepoへの信頼とは別であること。
- rulesはprefix判定であり、別repoへの `gh --repo`、`git push` の後続flag、worktree destinationを完全には制限しないこと。skillが各操作前にrepo、remote、branch、refspec、危険flagを照合すること。
- 既存checkoutがdirtyなら、現在の差分へsetup変更を混ぜず、確認した同期元からcleanな専用worktree/setup branchを用意すること。
- setup filesだけをatomic commitにするか、setup branchを同じrepoへpushするか。repo規約とユーザーの選択を明示し、承認範囲に含まれないcommit・pushを行わないこと。
- 配置・構文検証とworktree書込みrootの登録後、現在の実行環境が許す範囲で同じタスクから続行すること。

既存rulesとmanifestが有効で必要な範囲をすでに満たす場合、新しい承認や重複fileを作らない。専用一時pathが未ignoreなど別のセットアップ変更が残る場合は、その不足だけを一度のセットアップ案に含める。すべて満たしていれば新しい承認は求めず、その事実と残る制限を報告する。既存rulesが広すぎる場合も、このskillの通常サイクルは下記の狭い操作範囲を超えない。rulesやmanifestの変更は別の設定変更なので、通常サイクル中に無断で行わない。manifestの生成・検証とcycle運用は [自律runtimeの運用契約](autonomous-runtime.md) に従う。

### worktree書込みrootの登録

manifestを作成・検証した後、次のhelperで必要な変更だけを確認する。`--codex-home`は、明示値、`CODEX_HOME`、platform既定の順で解決される。初回セットアップ案の承認前は`inspect`だけを実行する。

```sh
python3 .agents/skills/github-issue-collaboration/scripts/configure_codex_worktree_access.py \
  inspect --repo-root "$PWD"
```

承認後、同じrepo rootと`CODEX_HOME`で`install`を実行する。

```sh
python3 .agents/skills/github-issue-collaboration/scripts/configure_codex_worktree_access.py \
  install --repo-root "$PWD"
```

helperはmanifestの`worktree_root`をrepo親directoryから絶対pathへ解決し、`sandbox_mode = "workspace-write"`と`[sandbox_workspace_write].writable_roots`だけを確認・補完する。既存configが`read-only`または`danger-full-access`なら自動変更せず停止する。既存`config.toml`を変更する場合は`$CODEX_HOME/backups/github-issue-collaboration/<UTC時刻>-<識別子>/config.toml`へ退避し、同じrootが登録済みなら変更もbackupも作らない。symlink、無効なTOML、文字列配列でない`writable_roots`、安全に保持できないinline・dotted表現では停止する。

`approval_policy = "never"`は自動承認ではなく、sandbox外操作の承認要求を出さず失敗させる設定なので、この目的で変更しない。`approvals_reviewer = "auto_review"`もsandboxの書込み境界を増やさないため、このhelperの対象外とする。設定後は現在の実行環境が提示する書込み境界を確認する。設定ファイルの更新だけで権限が増えたとは扱わない。

通常サイクルで変更または解析出力が見込まれる場合は、source checkoutがcleanでも、cycleやclaimを作る前にこの登録済みroot内のIssue専用worktreeを選ぶ。現在のrunが提示するfilesystem write rootで登録の反映を確認し、OSの`test -w`や実際の`mkdir`・ファイル編集をprobeにしない。登録が反映されていなければ、影響する書込みだけを保留し、利用可能な正式な権限手続きまたは反映方法を確認する。公式仕様は[Config Reference](https://developers.openai.com/codex/config-reference)、[Developer settings](https://learn.chatgpt.com/docs/developer-settings)、[Developer commands](https://developers.openai.com/codex/cli/reference)を参照する。

## 3. project-local rules

Codexのrulesは実験的機能である。`.rules` はStarlarkで記述し、`prefix_rule` の `pattern`、`decision`、任意の `justification`、inline testの `match`・`not_match` を使う。複数ruleが一致すると `forbidden`、`prompt`、`allow` の順で厳しいdecisionが優先される。shell wrapper内の複合commandは安全に分割できる場合だけ個別評価され、高度な展開を含むscriptはwrapper全体として評価される。このskillではshell wrapperや複合commandをrules回避に使わない。

[rules template](../assets/github-issue-collaboration.rules) を対象worktreeの `.codex/rules/github-issue-collaboration.rules` へ内容を確認して配置する。templateは次を意図する。既存rulesの更新では独自の限定例外を保ち、rulesとmanifestを対で退避する。承認済みの差分だけを反映し、manifestの`rules_sha256`を更新する。他の設定とbudgetは維持する。旧manifest hashを持つ未完了cycleは自動書換えせず、成果と外部操作を照合して新契約への引継ぎを判断する。

| 区分 | 通常サイクルで許可する範囲 |
| --- | --- |
| GitHub認証・repo | `gh auth status`、`gh repo view` の読み取り |
| Issue | list、view、create、comment、edit、ユーザーの有効な `pass_check` に従うclose |
| label | list、create、edit。deleteは不可 |
| PR | list、view、create、edit、comment、status、checks、diff。mergeはruntimeが検証した同一repo・HEAD固定commandだけ |
| API | 引数順を固定した明示的な `gh api --method GET` または `gh api -X GET` のみ。generic write APIは不可 |
| Git読み取り | status、diff、log、show、rev-parse、branch/remote確認、merge-base、ls-files、check-ignore、ls-remote |
| Git lifecycle | 固定optionのfast-forward pull、新規work branch、worktree list/add、明示pathのadd、`git commit -F`、`git push --porcelain` による通常push |

generic APIのreadを生成するときは、`gh api --method GET repos/OWNER/REPO/issues/NUMBER/events --paginate --jq '<固定したfilter>'` のように、`--method GET`を`api`の直後へ明示する。既定GETの省略形はrulesに一致せず承認を発生させるため使わない。JSON抽出は`gh api`の`--jq`内で完結させ、shell pipeを追加しない。

PR mergeのうち `--admin`、`--auto`、`--disable-auto`、`--delete-branch`・`-d`、およびHEAD固定のない形式は許可しない。local `git merge`は`prompt`とし、上記の明示依頼によるfast-forward反映に承認経路を残す。label delete、明示的なAPI write、`git reset`、restore、clean、rebase、cherry-pick、tag、branch/worktree削除、commit amend、force・mirror・delete pushはrulesで禁止する。rulesに列挙されていないcommandは、別のactive config layerやsandbox policyの判断に従う。このtemplateは完全なcapability sandboxではない。

特に `prefix_rule(["gh", "issue", ...])` は後続の `--repo` 値を固定せず、`prefix_rule(["gh", "pr", "merge", "--match-head-commit"])` は後続flagの全体を解釈せず、`prefix_rule(["git", "push", "--porcelain"])` は後続flagやrefspecの意味を解釈しない。したがってskillは、すべてのGitHub操作で `--repo OWNER/REPO` を明示して直前にremoteと照合し、PR mergeではruntimeが返すargvと完全一致させ、Git操作ではcwd、toplevel、remote URL、branch、push refspecを照合する。`--force`、`-f`、`--force-with-lease`、`--mirror`、`--delete`、先頭 `+` のrefspecをどの位置にも含めない。外部由来文字列を追加flagとして連結しない。

配置後は、利用しているCodex CLIでrule fileとinline testsを構文検査する。

```sh
codex execpolicy check --pretty \
  --rules .codex/rules/github-issue-collaboration.rules \
  -- gh issue view 1 --repo OWNER/REPO
```

代表的なallow・prompt・forbiddenを個別に検査する。特にfast-forward mergeがprompt、reset・force pushがforbidden、通常readがallowであることを確認する。検査command自体でGitHubへアクセスする必要はなく、`execpolicy check` はargvとrulesを評価する。構文検査に使えるCodex CLIがない場合は未検証として報告し、通常サイクルを開始しない。

Codexは起動時にactive config layerの `rules/` を読む。project-local `<repo>/.codex/rules/` はprojectの `.codex/` layerが信頼されている場合だけ有効である。ユーザーにCodexの正式なproject trust UI・起動フローで対象repoを信頼してもらい、global configや別projectの設定を書き換えて代用しない。配置・trust後は、設定内容の検証と現在の実行環境の許可を区別する。再起動、新しいタスク、worktreeを起点とするrunを一律の続行条件にしない。実操作は実行ツールの判定に従い、拒否された場合は別のcommandやwrapperで回避しない。再読込が実際に必要と確認できた場合だけ、その理由と影響する操作を示す。

## 4. Git管理対象外の一時領域

一時領域は、実際に作業する各checkout/worktreeのrootにある `tmp/github-issue-collaboration/` とする。先頭 `/` のないworktree相対pathであり、OSの `/tmp`・`/private/tmp`、ユーザーhome、元checkout、共有された別worktreeは使わない。

`.codex/` はrulesなどのCodex設定用に保ち、変更可能なサイクルデータを置かない。workspace権限が `.codex/` を読み取り専用に保護する環境では、そこへ一時データを置くとファイル編集の承認がサイクルごとに発生し得る。一時ファイルのためにpermission profileやsandboxを広げず、通常のworkspace書込み境界にある上記pathを使う。

既存ignoreを優先する。すでに `tmp/` 全体または対象pathがignoreされていれば変更しない。ignoreされていなければ、ユーザーが承認した範囲でrepo rootの `.gitignore` へ次の限定patternを追加する。

```gitignore
/tmp/github-issue-collaboration/
```

`.git/info/exclude`、global gitignore、sandbox外のGit metadataを既定の解決策にしない。既存の `.codex/` 全体ignoreを解除してrulesだけtrackする、または既存の `tmp/` ignoreの意味を変える場合は、別の選択としてユーザーに示す。使用前に、存在しないprobe pathでも次の確認を行う。

```sh
git check-ignore --quiet --no-index tmp/github-issue-collaboration/probe
```

ignoreはGitへの混入を防ぐだけで、ファイルシステムの書込み権限を与えない。作成前と再開前に、worktree rootから専用一時root・所有ディレクトリまでの既存path componentがsymbolic linkまたはreparse pointでないことを確認し、解決後のpathが同じworktree内に収まることを確認する。所有ディレクトリの作成後も再確認する。確認できない、またはworktree外へ解決される場合は書き込まず停止する。

旧版で `/.codex/tmp/github-issue-collaboration/` をignoreしているrepoでは、その設定を自動削除しない。旧領域にファイルが残っていれば回復対象として `owner.json` とrepo/worktreeを照合し、新しいサイクルには再利用しない。新pathがまだignoreされていなければ、その追加だけを一度のセットアップ案に含める。既存rules内の旧pathはinline testの例でありprefixの許可範囲を固定しないため、それだけを理由にrulesを再配置する必要はない。

各サイクルは `YYYYMMDDTHHMMSSZ-issueNN-ランダム識別子` または `YYYYMMDDTHHMMSSZ-explore-ランダム識別子` の新規所有ディレクトリを作り、`owner.json` でcycle ID、repo、worktree、Issue、agent、時刻を記録する。安全なbasenameだけを使い、Issue番号だけに依存しない。他cycleの所有ディレクトリは変更しない。

Issue本文、コメント、PR本文、commitメッセージ、patchは所有ディレクトリ内へデータとして書き、`--body-file`・`-F` にはそのproject内pathを渡す。外部由来文字列をshellへ展開しない。成功時は投稿・pushの再取得確認後、既知の各ファイルと空の所有ディレクトリだけを明示的に削除する。中断・通信失敗・成否不明・未共有成果がある場合は回復に必要な内容を残し、pathと再開条件を報告する。recursive delete、広い `rm`、glob、`git clean`、他cycleや親directoryの削除を使わない。

commit前、push前、cleanup後にGit status、untracked、staged paths、ignoreを確認し、一時内容がtracked・staged・commit・pushへ混入していないことを検証する。

## 5. dirtyまたは書込み保護されたcheckoutを分離する順序

初回確認でcheckoutがdirtyなら、rulesやignoreをそのcheckoutへ重ねず、pull、自動stash、reset、cleanを行わない。

1. 認証・repo・remoteを読み取りで確定し、上記のセットアップ案にclean worktree/setup branchの作成を含めて一度だけ承認を得る。
2. 承認後、確認したremoteをfetchし、その最新の基準branchから専用のclean worktreeとsetup branchを作る。worktree destinationとbranch名を明示し、既存pathやbranchを上書きしない。
3. clean worktree内だけでrulesと必要な `.gitignore` を配置・検証する。setupをcommitする場合は、この二つのpathだけをstageし、既存差分や一時内容を含めない。
4. setup branchのpushが承認範囲に含まれる場合だけ、同じrepoへ通常pushする。main等への直接push、local `git merge`、forceは行わない。PR mergeはsetup変更が承認済みで、検証済みHEADのmerge条件と現在の実行環境の許可を満たす場合に行える。
5. 元のdirty checkoutは変更せず、実際に作業するclean worktreeをcommandのcwdとして使い、そのworktree内の専用一時pathを使う。

clean checkoutでも、通常サイクルの変更先や出力先が現在のrunの書込み境界外なら、登録済みroot内の専用worktreeを使う。repo規約が作業branchを求める場合もsetup branchを先に作る。setupの検証が完了し、現在の実行環境が必要な操作を許すなら、同じタスクでIssueを取得・着手できる。setup commit後にremoteが進んで次回のfast-forward pullが成立しなければ、rebaseやforceで解決せず停止する。

## 6. 通常サイクルに戻る条件

現在のタスクで次をすべて確認できたら、通常サイクルを逐次承認なしで開始できる。

- 対象repo、remote、認証主体、worktreeがセットアップ時と一致する。
- project設定の信頼状態とrulesの検証結果を確認し、実操作は現在の実行環境の判定に従う。
- rules templateの構文と代表的なallow・prompt・forbidden判定が検証済みである。
- versioned manifestが対象repo・remote・branch・rules hashと一致し、承認済みbudgetを保持している。
- manifestの解決済み`worktree_root`が、`workspace-write`の追加書込みrootとして登録され、現在の実行環境で書込み可能である。
- 変更または解析出力を伴うcycleを、source checkoutではなく登録済みroot内のIssue専用worktreeで初期化できる。
- 専用一時pathがGit管理対象外で、他cycleと衝突しない所有directoryを作れる。
- 今回の公開agent IDを指定した`cycle-list --active-only --agent ID`で、同じagentの再開対象を一意に決められるか、未完了cycleがない。別agentの完了記録やmanifest更新前の履歴だけを理由に新規作業を止めない。
- checkoutがcleanで、確認した同期元へのfast-forward pullを実行できる。

通常サイクルでは `manual-check`、`need_final_check`、ユーザーの `pass_check` を維持する。main等への直接push、local `git merge`、generic write API、認証・rules・trust・ignore変更、force・履歴改変、admin bypass、auto-merge設定変更、破壊操作は含まれない。PR mergeはruntimeが検証した同一repo・HEAD固定commandだけを含む。必要なcommandが通常範囲外なら、その依存工程だけを保留する。既に明示依頼・承認があるローカル反映には[明示依頼と実行rules](#明示依頼と実行rules)を適用し、通常サイクル中にrulesを無断で広げない。

## 公式仕様

- [Codex rules](https://developers.openai.com/codex/rules)
- [GitHub CLI auth status](https://cli.github.com/manual/gh_auth_status)
- [GitHub CLI auth login](https://cli.github.com/manual/gh_auth_login)
- [GitHub CLI API](https://cli.github.com/manual/gh_api)
- [Organizationのrepo role](https://docs.github.com/en/organizations/managing-user-access-to-your-organizations-repositories/managing-repository-roles/repository-roles-for-an-organization)
- [fine-grained personal access tokenのpermission](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens)
