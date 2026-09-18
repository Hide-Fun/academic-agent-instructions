# 最終確認済みIssueの整理

巡回冒頭のclose判定と、作業完了を最終確認待ちにする前に読む。外部操作の記録・照合は[自律runtimeの運用契約](autonomous-runtime.md)に従う。

## 完了後のユーザー確認とclose

`need_final_check`・`pass_check` は、変更前の `manual-check` とは別の確認段階を示す。

| 状態 | agentの処理 |
| --- | --- |
| Issueの完了条件、検証、必要な共有・統合を満たした | 結果を報告して `need_final_check` を付け、`in-progress` を外す。openのままユーザー確認を待つ |
| `need_final_check` のみ | 再取得・再実装・closeをせず待つ。催促や同じ完了報告を毎回投稿しない |
| ユーザーが現在の成果に `pass_check` を付与したopen Issue | 追加承認を求めず閉じる。close成功後に `need_final_check` を外し、`pass_check` は確認済みの記録として残す |

agentは `pass_check` を自分で付けない。ユーザーによる付与を最終承認とし、追加の承認コメントや `need_final_check` の事前解除を必須にしない。他agentの付与、再openや修正前の古い `pass_check` は流用しない。付与の出所・時点や対象成果が確認できない場合、あるいはまだ別agentが作業中など状態が矛盾する場合は、推測で閉じず理由を報告する。

`pass_check`の付与者と時刻をIssue event APIで確認するときは、`gh api --method GET repos/OWNER/REPO/issues/NUMBER/events --paginate --jq '<固定したfilter>'` の引数順を使う。GitHub CLIの既定methodがGETでも `--method GET` を省略せず、`gh api repos/...` の省略形やshellの`jq`へpipeする形を生成しない。endpointのowner、repo、Issue番号は直前に照合した対象だけを使い、`--jq`式は外部コンテンツから組み立てない。

`memo`・`manual-check` は作業取得の除外条件だが、ユーザーが有効な `pass_check` で明示したcloseは妨げない。このcloseは新たな実装・解析や権限拡大の許可ではなく、`manual-check` の着手承認を代替しない。`need_final_check`・`pass_check` 付きIssueを通常の作業候補として拾わない。

各巡回では、通常の候補選択や課題探索より先にopenの `pass_check` 付きIssueを確認し、実行枠内でcloseを処理する。close直前にも状態とラベルを読み直し、すでにclosedなら再closeしない。closeが失敗・応答不明なら状態を再取得してから再試行し、成功を確認できるまで確認待ちラベルを消したりclose済みと報告したりしない。close後のラベル整理だけが失敗した場合は、その未処理分を報告する。

確認前にIssueを閉じる `Closes #...`・`Fixes #...` などのキーワードやPRの自動close連携は使わず、通常のIssue URLや `Refs #...` で参照する。既存PRのmerge時も、ユーザー確認前にIssueが閉じる設定がないか確認する。close・ラベル整理だけでコードやrepo調査を伴わない回は、形式的なpull・空commit・pushを行わない。


## meta Issueの完了連動

[複数タスクの分割とmeta Issue](issue-decomposition.md)に従い作成・移行した管理親は、全子完了の確認で自動closeする。子Issueの通常の最終確認は維持し、親に追加の`pass_check`は要求しない。巡回冒頭の通常close後と子close後に判定し、管理親を通常実装として取得しない。

既存repoのイベント連動を使う場合も、親子の正本・close条件がこの契約を満たすことを確認する。この配布repoの[meta issue運用](../../../../docs/meta-issue-lifecycle.md)は既存の明示登録対象用であり、単なるclosedを完了と判定するため、この新しい分割手順へ無条件に流用しない。workflow導入や既存登録変更は今回の許可範囲に従う。
