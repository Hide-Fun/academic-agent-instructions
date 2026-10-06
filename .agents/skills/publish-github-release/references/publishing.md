# 公開手順

GitHub CLIを優先し、実行時の `gh release create --help` と[公式createマニュアル](https://cli.github.com/manual/gh_release_create)で利用可能な引数を確認する。
既存draftを扱う場合は[公式editマニュアル](https://cli.github.com/manual/gh_release_edit)も確認する。
以下の変数は、依頼と調査で確定した値を設定して使う。例を未設定のまま実行しない。

## 1. 読み取りと履歴の照合

```bash
gh repo view --json nameWithOwner,url,defaultBranchRef
gh release list --repo "$release_repo" --limit 100 --json tagName,isDraft,isPrerelease,publishedAt
gh release view "$release_base_tag" --repo "$release_repo" --json tagName,isDraft,isPrerelease,body,url
git log --oneline "$release_base_sha..$release_target_sha"
git diff --stat "$release_base_sha" "$release_target_sha"
git diff "$release_base_sha" "$release_target_sha"
```

一覧の件数上限に達し、必要な版が見つからなければ取得範囲を広げる。
GitHubの対象repoとGit remoteが一致することを確認し、必要なtagとcommitだけをfetchする。既存tagをforce更新しない。
注釈付きtagはcommitまで剥がして比較し、`git merge-base --is-ancestor` で前回版と対象版の祖先関係を確認する。
`targetCommitish` はbranch名などを保持するため、tagが実際に指すSHAの代わりにはしない。

## 2. 公開コマンドを組み立てる

本文は推敲済みファイルを `--notes-file` で渡す。`--generate-notes` に最終本文を任せない。
すべての変更操作に `--repo` と明示tagを指定し、対話入力や既定branchの先端に依存しない。

新規tagを指定commitに作成して公開する基本形：

```bash
gh release create "$release_tag" \
  --repo "$release_repo" \
  --target "$release_target_sha" \
  --title "$release_title" \
  --notes-file "$release_notes_file"
```

既存のリモートtagが対象SHAと一致する場合は、`--target` の代わりに `--verify-tag` を使う。
`--target` は既存tagの指すcommitを変更しない。
新規tag名がローカルだけにある場合もそのSHAを照合し、異なる同名tagを作らない。

- pre-releaseは `--prerelease` を追加する。
- Latestは依頼と既存系列の運用に従う。保守系列やpre-releaseを勝手にLatestへ昇格させず、必要に応じて `--latest=false` を明示する。正式版をLatestにする場合もその意図を確定して指定する。
- 添付があれば確認済みのファイルを明示的に列挙する。広いワイルドカードで別版や非公開資料を巻き込まない。
- 添付を伴う公開は、必要に応じて自分の作成したdraftへ添付・照合してから `gh release edit ... --draft=false` で公開する。公開承認済みなら途中で承認待ちに戻さない。
- 既存の同名releaseがあれば、公開済みかdraftか、本文と対象が依頼に対応するか確認する。別の作業で作られたdraftを無断で上書き・公開しない。

前回版と今回版の最終差分が空なら、その事実を示す。変更のない再リリースが明示された場合以外は公開を進めない。
`--fail-on-no-commits` の判定だけで、今回確定した比較範囲の検証を代替しない。

## 3. 公開結果を検証する

```bash
gh release view "$release_tag" --repo "$release_repo" \
  --json url,tagName,name,body,isDraft,isPrerelease,publishedAt,assets
```

`isDraft=false`、公開日時、tag名、推敲済み本文、正式版/pre-release、依頼された添付を照合する。
Latestを指定した場合はその状態も別途確認する。
リモートtagをcommitまで解決し、対象SHAとの一致を確認する。
通信エラーでも作成済みのことがあるため、存在と内容を確認してから再試行する。

公開されていて本文などに不一致がある場合は、成功として扱わず、変更が必要な箇所を示す。
添付やtagが公開後に変更できない場合もあるため、削除・再作成で回避しない。
