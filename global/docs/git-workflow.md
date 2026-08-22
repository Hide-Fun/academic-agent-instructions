# 汎用Gitワークフロー

## 権限

- status、diff、log、remote確認などの読み取りは、現在の作業を理解するために行ってよい。
- commitはユーザーが明示的に依頼した場合に限る。
- push、tag、外部ホスティング上の変更、amend、rebase、reset、force、hook回避は、明示的な依頼または実行直前の承認が必要である。
- 上位の指示、ポリシー、実行環境が禁止する操作は、ユーザーの依頼があっても実行しない。
- forceが許可された場合は、対象branchとremoteを確認し、lease付き方式を既定とする。

## 変更前の確認

作業開始時とcommit前に、現在のbranch、作業ツリー、未追跡ファイル、既存差分を確認します。
既存差分はユーザーの作業として扱い、依頼と無関係なら編集、削除、stageしません。

remote、upstream、既定branchを名前から推測しません。
外部へ反映する前に、実際の設定と送信対象commitを確認します。

## commit

- 依頼範囲のファイルだけを明示的にstageする。
- stage済みdiffを確認し、秘密情報、生成物、無関係な変更がないことを確かめる。
- 関連する最小検証を実行し、未実行なら理由を残す。
- commitメッセージは変更方法の列挙ではなく、変更が必要な理由を簡潔に表す。
- commit後にstatusとcommit内容を確認する。

既存hookが失敗した場合は出力を調べ、原因を修正するか未完了として報告します。
明示的な許可なしに検証を回避しません。

## pushとtag

push前に、remote、upstream、送信branch、ahead状態、送信対象commitを確認します。
通常のpush依頼では現在のbranchを設定済みupstreamへ送ります。
別branch、別remote、tag、forceは依頼に含まれる場合だけ扱います。

反映後はstatusまたはremote追跡情報を確認し、成功を推測だけで報告しません。

## 禁止する推測

- 未確認のremoteやbranchを作成または変更しない。
- ignored artifactを理由なく強制追加しない。
- unrelatedな差分を同じcommitへ混ぜない。
- dirtyな作業ツリーを一括で戻さない。
- 認証情報をremote URL、ログ、commitへ含めない。
