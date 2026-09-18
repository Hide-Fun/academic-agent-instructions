# 自律runtimeの運用契約

通常サイクルは `scripts/autonomy_runtime.py` を使い、対象repoの承認済み構成、再開可能な状態、外部操作の重複防止、claim競合、実行予算を機械判定する。このhelperはGitHub APIやGit commandを実行しない。実際の `gh`・`git` はskill本文の照合後に個別commandとして実行し、rulesとsandboxから見える状態を維持する。

## 1. versioned manifest

初回セットアップで対象repoに `.github/github-issue-collaboration.json` を一度作成し、通常のsetup fileとしてreview・commitする。既存manifestを `manifest-init` で上書きしない。変更する場合は新しいsetup変更として扱い、通常サイクル中に暗黙更新しない。

```sh
python3 <skill-root>/scripts/autonomy_runtime.py manifest-init \
  --repo-root <checkout> \
  --repository OWNER/REPO \
  --remote origin \
  --base-branch main \
  --push-remote origin \
  --worktree-root .codex-worktrees/REPO \
  --max-items 3 \
  --max-minutes 60 \
  --execute-created-issue-same-cycle
```

`worktree_root` はsource repoの親directoryからの相対pathである。`worktree-plan`はsource checkoutから実行する。設定しなければ専用worktreeを自動作成しない。manifestは次を固定する。

| field | 意味 |
| --- | --- |
| `schema_version` | helperが解釈するcontract version |
| `repository`, `host` | 操作対象のGitHub repo |
| `remote`, `base_branch`, `push_remote` | pull・branch作成・pushの照合値 |
| `rules_file`, `rules_sha256` | 承認済みrulesと内容hash |
| `runtime_root` | worktree内の再開可能なcycle state |
| `worktree_root` | dirtyまたはsandboxで保護されたsource checkoutから変更作業を分離する配置root |
| `autonomy` | 最大件数、最大時間、同一cycle実行、read retry上限 |

各runの最初にsource checkoutと、`git worktree list`で確認した専用root内の各worktreeを検証する。

```sh
python3 <skill-root>/scripts/autonomy_runtime.py manifest-validate --repo-root <checkout>
python3 <skill-root>/scripts/autonomy_runtime.py cycle-list --repo-root <checkout> --active-only --agent <public-agent-id>
```

manifestとrulesのhashが一致しない場合は通常サイクルへ入らない。現在のcheckoutと検証済みworktreeごとに、今回使う公開agent IDを指定して`cycle-list --active-only --agent ID`を実行する。helperはownerを先に検証し、別agentのcycleと同じagentの完了済みcycleを再開候補から外してから、残ったcycleに現在のmanifestを要求する。帰属を確認できない壊れたownerは無視しない。同じagentのactive cycleが1件なら、そのworktreeの`cycle-show`から再開する。複数ある場合や、同じagentのactive cycleが旧manifestに属する場合は外部状態を変更せず、対象Issue・remote effectを照合する。

## 2. cycle stateと遷移

変更または解析出力を伴う新規cycleは、後述の書込みworktree選択を終えてから、実際に作業するworktree内でIssue番号または `explore`、公開可能なagent ID、開始時HEADを使って初期化する。

```sh
python3 <skill-root>/scripts/autonomy_runtime.py cycle-init \
  --repo-root <checkout> --issue 61 --agent codex-a --head <commit>
```

返されたcycle directoryの `owner.json` と `state.json` を正本とする。`state.json` は `created → claimed → synced → working → verified → committed → pushed → merging → merged → reported → complete` を基本とし、PRを使わないrepoでは `verified` または `pushed` から `reported` へ進める。探索では `exploring`・`issue_created`、待機では `waiting_ci`・`awaiting_final_check`、回復では `blocked`・`reconcile_required` を使う。実際の副作用を確認してからcompare-and-setで遷移する。

```sh
python3 <skill-root>/scripts/autonomy_runtime.py transition \
  --repo-root <checkout> --cycle-dir <cycle-dir> \
  --expect claimed --to synced --note "fast-forward pull confirmed"
```

`blocked` と `reconcile_required` には直前stageが保存される。障害を解消・照合した後だけそのstageへ戻す。中断時はstateを削除せず、再開条件を報告する。

完了報告後は `complete-item` で現在のIssueを記録する。予算内で次の適格Issueがあれば `next-item` で同じcycleを続け、なければ `complete` へ進む。`budget` が件数・時間・待機状態のいずれかで停止を返したら、新規作業を開始しない。

## 3. 外部操作のidempotency

read以外のIssue作成、comment、labelなどのstate-set、push、PR mergeは、実行前に `prepare-operation` でoperation IDを確保する。comment・Issue・PR本文には返されたHTML markerをそのまま末尾へ含める。markerは画面表示されないが、再取得時に同じeffectを識別できる。

Issue eventなどをgeneric APIで読む場合は、rulesが許可する `gh api --method GET ENDPOINT` の引数順を使い、`--paginate`と`--jq`はendpointより後ろへ置く。GitHub CLIの既定GETを理由に `--method GET` を省略しない。`--jq`で必要なJSONだけを抽出し、shellの`jq`へpipeしない。

```sh
python3 <skill-root>/scripts/autonomy_runtime.py prepare-operation \
  --repo-root <checkout> --cycle-dir <cycle-dir> \
  --kind comment --target issue:61:claim
```

成功後はGitHub上のmarker、label state、またはremote refのcommitを再取得し、`resolve-operation --result confirmed --remote-id <evidence>` を記録する。writeの応答が失敗・timeout・不明ならblind retryしない。

1. operationを `uncertain` にする。
2. comment・Issue・PRはmarker、labelは現在state、pushはremote refをreadで照合する。
3. effectがあれば `confirmed`、なければ `absent`、判断できなければ `reconcile_required` にする。
4. `absent` を確認したoperationだけ `retry-operation` で同じID・markerを再利用する。

`retry-plan` の判断表は次のとおりである。

| 操作 | 初回失敗後 |
| --- | --- |
| readがsandbox隔離の可能性あり | 同一argv・cwdを正式なescalationでsandbox外へ1回再試行 |
| その他のread | manifestの上限まで短いbackoffで再試行 |
| create・comment・push・merge | remote effectを先に照合し、absence確認後だけ1回再試行 |
| label等のstate-set | 現在stateを照合し、absence確認後だけ最大2回再試行 |

認証変更、権限拡張、force、admin bypass、auto-merge設定変更、branch削除、破壊的操作をretryで代替しない。

## 4. claim競合

claim commentにはcycle markerとUTC時刻を含め、投稿後に対象Issueのclaim marker付きcommentをすべて再取得する。各commentのGitHub `createdAt` とmarker内のcycle IDだけをJSONへ抽出し、`claim-winner` に渡す。

```json
[
  {"cycle_id": "20260904T030000Z-issue61-a1b2c3d4", "created_at": "2026-09-04T03:00:02Z"},
  {"cycle_id": "20260904T030000Z-issue61-e5f6a7b8", "created_at": "2026-09-04T03:00:03Z"}
]
```

最も早い `created_at` をwinnerとし、同時ならcycle IDの辞書順で決める。loserは編集を始めず、自分の `in-progress` を他のactive claimが残る形で誤解除しない。予算内なら次の候補へ進む。

## 5. 書込みworktreeと同一cycleのIssue実行

Issueのread-only調査から、予定する変更先と解析出力先を列挙する。現在のrunが宣言したfilesystem write rootを正本とし、OSのpermission bit、ACL、`test -w`だけでsandbox内の書込み可否を判断しない。`mkdir`、`touch`、`apply_patch`、ファイル編集をprobeに使うと承認画面自体を発生させるため、書込み確認には使わない。

変更または解析出力を伴い、manifestに`worktree_root`があれば、source checkoutがcleanでもcycle作成前にIssue番号と短いASCII slugを`worktree-plan`へ渡す。返されたbranch・destinationを実際のremote、既存branch、`git worktree list`、現在のsandbox write rootと照合する。destinationが存在すれば上書きせず、ownerとGit状態を確認して再開可能な場合だけ使う。存在しなければ、確認済みbase commitからclean worktreeを作る。移動後にmanifest・rules・remote・ignoreを再確認し、そのworktree内でcycleを初期化してclaimする。

解決済み`worktree_root`が現在のrunの書込み対象でなければ、source checkout内の保護されたpathへの個別escalationへ切り替えず、必要な権限が未反映の状態として該当書込みを保留する。manifestに`worktree_root`がなく、予定pathが現在のcheckoutの書込み境界外なら同様に停止する。読取りだけで完結すると確認できたIssueは、cleanなsource checkoutを使える。

探索で軽微なIssueを作成した場合は、投稿を再取得してから `adopt-created-issue` を実行する。`continue_same_cycle` がtrueで、`manual-check` 不要、budget内、claim winnerであれば、次回runを待たず通常の着手手順へ進む。重要変更、投稿禁止、budget超過、重複、権限不足では同一cycle実行しない。

## 6. 検証済みPR merge

PRを統合する直前に、repoの有効なmerge方式とdefault方式、PRのstate、draft・fork状態、base・head branch、head OID、mergeability、merge state、review decision、全checkをreadで再取得する。check結果は成功またはskipだけを `pass` とし、pending・failure・取得不能を成功扱いしない。検証済みの作業HEADと同じ完全なSHAだけを次へ渡す。

```sh
python3 <skill-root>/scripts/autonomy_runtime.py merge-plan \
  --repo-root <checkout> --pr 61 --state OPEN --base main \
  --head-branch codex/issue-61 --expected-head-branch codex/issue-61 \
  --head <verified-commit> --expected-head <verified-commit> \
  --mergeable MERGEABLE --merge-state-status CLEAN --checks pass \
  --review-decision APPROVED --method squash --allowed-method squash
```

helperはmanifestのrepo・base branch、head branch・OID一致、同一repo、非draft、review・check条件、有効なmerge方式を検証し、`gh pr merge --match-head-commit HEAD --<method> PR --repo OWNER/REPO` のargvだけを返す。このargvを変更せず実行し、`--admin`、`--auto`、`--disable-auto`、`--delete-branch`・`-d` を追加しない。rulesのprefix判定だけでは後続flagを完全に制限できないため、helper検証とskillのargv照合を省略しない。

merge前にkind `merge` のoperationを作り、成功後はPR stateとhead OIDを再取得する。`MERGED`ならremote evidenceを記録して `merged` へ進む。merge queueへ投入され、まだopenなら `waiting_ci` にして次回runで同じHEADの完了を確認する。response不明時はPR・queue・基準branchを照合し、merge済みまたはqueuedならconfirmed、未実行が確認できればabsent、判断不能なら`reconcile_required`とする。HEADが変わったら旧operationを再送せず、新しい検証からやり直す。

## 7. 出力と失敗

helperは成功時にstdoutへ1行JSONを出し終了code 0、contract違反時にstderrへ1行JSONを出し終了code 2とする。JSONにtokenやcredentialを入れない。想定外の例外は成功扱いせず、stateと外部effectを照合してから再開する。
