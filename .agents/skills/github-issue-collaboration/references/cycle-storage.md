# サイクルデータの保存と復旧

cycleの作成・再開・投稿用ファイルの保存・cleanupの前に読む。runtimeの状態操作は[自律runtimeの運用契約](autonomous-runtime.md)を参照する。

## サイクル専用の一時領域

Issue本文・コメント・PR本文・commitメッセージ・patchなど、ツールへファイルで渡す一時内容はOSの `/tmp`、`/private/tmp`、ユーザーhome、別checkoutへ置かない。実際に作業するcheckout/worktreeのrootにある `tmp/github-issue-collaboration/` だけを使う。これは先頭 `/` のないworktree相対pathであり、OSの `/tmp` ではない。初回セットアップで既存ignoreを確認し、必要なら承認範囲内で `/tmp/github-issue-collaboration/` をGitのignore対象にする。使用前に `git check-ignore --no-index` で確認し、ignoredでなければ通常サイクルを開始しない。ignoreはGitへの混入を防ぐだけで、ファイルシステムの書込み権限を与えない。Codex設定を保護する `.codex/` にはサイクルデータを置かず、一時ファイルのためにその書込み権限を緩和しない。

作成前と再開前に、worktree rootから専用一時root・所有ディレクトリまでの既存path componentがsymbolic linkまたはreparse pointでないことを確認し、解決後のpathが同じworktree内に収まることを確認する。所有ディレクトリの作成後も同じ確認を繰り返す。確認できない、またはworktree外へ解決される場合は書き込まず停止する。

各サイクルは、UTC時刻、Issue番号または `explore`、十分なランダム識別子を組み合わせた安全な名前の所有ディレクトリを新規作成する。例は `tmp/github-issue-collaboration/20260901T021530Z-issue61-a1b2c3d4/` とする。Issue番号だけ、agent名だけ、固定の `current/` を使わない。作成時に `owner.json` へcycle ID、対象repo、worktree root、Issue、公開可能なagent識別名、作成時刻を記録し、`state.json` へstage、budget、完了項目、operation IDと再開履歴を記録する。この実行が作成したことを確認できるディレクトリだけを更新・cleanupし、他cycleのファイルを再利用、上書き、移動、削除しない。

旧版の `.codex/tmp/github-issue-collaboration/` に内容が残っていれば回復対象として扱う。新しいサイクルには再利用しない。`owner.json` とrepo/worktreeを照合できるまで移動・削除せず、旧ignoreも無断で外さない。新しいworktree相対pathのignoreは別に確認する。

複数行内容は構造化ツールの引数、またはこの所有ディレクトリ内の明示的なファイルへデータとして書き、`gh ... --body-file <project内path>` や `git commit -F <project内path>` で渡す。Issue、コメント、branch、ファイル内容など外部由来文字列をshell command、command substitution、heredocの展開部分、未引用の引数へ組み込まない。本文を送信した後も、API応答と対象Issue・PRを再取得して投稿成功を確認するまで送信済みとみなさない。

成功時は、投稿・push・検証に必要な内容が共有済みであることを確認してから、所有ディレクトリ内の既知の各ファイルを明示的に削除し、最後に空の所有ディレクトリだけを除く。広い `rm`、recursive delete、`git clean`、glob、未解決変数、親ディレクトリや他cycleの削除を使わない。中断、通信失敗、投稿成否不明、未共有commitやpatchがある場合は、回復に必要な内容を残し、相対pathと再開条件をユーザーへ報告する。再開時も `owner.json` とrepo/worktreeを照合し、不要と確認できた自分の内容だけをcleanupする。

commit前、push前、cleanup後に `git status --short --untracked-files=all`、staged paths、ignore状態を確認し、`tmp/github-issue-collaboration/` の内容がtracked・staged・commit済みでないことを検証する。混入していればpushせず、履歴改変で隠さず安全に新しいcommitで除外できるかを判断し、できなければ停止して報告する。

