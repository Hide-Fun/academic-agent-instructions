# 解析ワークフローの入口と出口

この文書は、複数のスクリプトや外部コマンドからなる解析について、入口、実行順、入力、出力、次工程への受け渡しを追跡可能にするためのガイドです。
R コードの書き方は `docs/instruction/research-code/research-code-guidelines.md`、出力形式と再現性は `docs/instruction/core/output-and-reproducibility.md` を優先します。

## 適用範囲

- 複数段階の解析、長時間処理、外部コマンドを含む解析、別の解析領域へ成果物を渡す workflow に適用する。
- 単一スクリプトだけで入出力が自明な場合は、無理に新しい README やディレクトリを増やさない。
- 実在する構成と命名を先に確認し、存在しない `data/`、`scripts/`、`results/`、`export/` などを標準構成として仮定しない。

## 解析単位の入口

複数段階の解析には、既存の README またはそれに相当する入口文書を用意してください。
少なくとも次を追跡できるようにします。

- **Purpose**：解析が答える問いと、この workflow が担当する範囲。
- **Inputs**：raw 入力、手動キュレーション済み入力、上流解析の出力、外部 reference を区別した一覧。
- **Workflow**：project root、実行コマンド、実行順、再開方法。
- **Outputs**：正本成果物、中間生成物、log、manifest と、それを読む下流処理。
- **Dependencies**：使用環境、外部コマンド、主要 version、設定、seed、thread 数。
- **Validation**：成功条件、件数、checksum、schema などの確認方法、部分完了や失敗時の status。

背景説明や結果解釈が長くなる場合は、入口 README に詰め込まず、`docs/analysis_memo/`、`docs/manual/`、レポートのうち適切な置き場へ分けてください。

## スクリプト単位の境界

- 実行順がある場合だけ、`00_`、`01_` のような番号を付ける。
  番号と README の順序を一致させる。
- 各スクリプトの冒頭または入口 README から、project root、主要入力、主要出力、設定、seed、外部コマンドを確認できるようにする。
- 手動入力と、スクリプトで再生成できる入力を混同しない。
  手動キュレーション済みの正本を `results/` に置かない。
- 正常終了時だけ更新する manifest や summary がある場合は、その条件を明記する。
  失敗時の log を正常終了時 metadata で代用しない。
- 一部工程だけ成功しうる workflow では、どこまで完了したかを機械可読な status または明確な log で残す。

## 解析領域間の受け渡し

- 別領域の出力を読む場合は、パスをコード内に書くだけでなく、上流 README の `Outputs` と下流 README の `Inputs` の両方に受け渡しを記録する。
- 下流が読む主要表、オブジェクト、alignment、tree、manifest を明示し、一時ファイルや古い出力と区別する。
- 上流入力が変わって下流成果物を再生成していない場合は、その成果物を `stale` と記録する。
  依頼範囲外の再計算を暗黙に実行しない。
- 受け渡し境界では、必要に応じて schema、行数、ID 集合、checksum、生成 commit、tool version を確認する。

## 外部コマンドとローカル環境

- 対話 shell の activate 状態に暗黙依存せず、非対話実行で再現できる command、環境名、または検証済み executable の解決方法を記録する。
- 新しい tool を使う前に、command の有無、version、help、実行環境を確認し、ユーザーの許可なく install しない。
- command が存在することだけで成功と判断しない。
  終了 status、期待ファイル、raw output、期待 pattern、parse status を確認する。
- 空出力や parse 不能を「該当なし」と解釈せず、`failed`、`missing_output`、`unparsed` など区別可能な status にする。
- 探索的な試行出力は一時領域に置き、正式な workflow で必要な成果物だけを既定の出力先へ保存する。
- fallback を使う場合は、どの条件で切り替わり、結果の意味や比較可能性がどう変わるかを記録する。

## 新しい workflow を追加するとき

1. 実在するディレクトリ構成と既存の入口文書を確認する。
2. README に Purpose、Inputs、Workflow、Outputs、Dependencies、Validation を先に書く。
3. スクリプトの境界と、下流へ渡す正本成果物を決める。
4. 手動入力、再生成可能な processed data、results を区別する。
5. 外部コマンド、seed、thread 数、再開条件、失敗 status を明示する。
6. 最小の対象で実行または構文確認し、README の記述と実際の入出力が一致するか確認する。
7. 変更範囲に応じて `docs/instruction/core/quality-checks.md` の確認を行う。

## 完了前チェック

- 入口文書だけで、解析目的、実行順、主要な入出力が分かるか。
- project root と実行コマンドが明示されているか。
- 手動キュレーション済み正本と再生成可能な成果物が区別されているか。
- 上流と下流の双方から、受け渡し成果物を辿れるか。
- 外部コマンドの存在だけでなく、出力と parse の成功を検証しているか。
- 部分完了、失敗、`stale` を成功と混同しない status があるか。
- 変更していない高コスト工程を、依頼範囲外で再実行していないか。
