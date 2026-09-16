# meta issueの完了連動

このrepoではユーザーが指定したmeta issueだけを `.github/meta-issues.json` に登録する。本文のチェックリストは案内、JSONの親子番号を自動処理の正本とする。登録変更は通常のPRでreviewする。

`close-meta-issues.yml` はmain上のコードで、Issueのclosed/reopened、手動実行、登録変更のmain反映時に子の状態を確認する。全子がclosedかつ親がopenの場合だけ親をcloseする。子の承認やclose、親の自動reopen、PR mergeは行わない。子の再open後の親の扱いは人間が判断する。

ローカルの読取り確認:

```sh
python3 scripts/close-completed-meta-issues.py --repo Hide-Fun/academic-agent-instructions
```

`--apply` は明示された親のcloseを実行する。空の子一覧、重複、自分自身、入れ子、repo不一致は拒否する。全件の読取りに成功してから変更し、直前に子を再取得する。APIは原子的な親子トランザクションを提供しないため、最終読取り後の同時reopenまでは防げない。成否不明のcloseはblind retryせず、次の状態取得で照合する。

workflowは`contents: read`と`issues: write`だけを使う。PR由来コードやIssue本文を実行せず、他のCIや保護設定を変更しない。mainへmergeされるまでイベント処理は有効にならない。実Issueのcloseを検証用に行わず、ローカルfixtureでclose条件・取得失敗・再open・重複実行を確認する。

仕様: [GitHubのworkflowイベント](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)、[権限の指定](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)。
