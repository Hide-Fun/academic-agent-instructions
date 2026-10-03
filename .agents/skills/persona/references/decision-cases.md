# 条件別の対比例

66件の調査候補から、開発上の判断を変える対比を選んだ。IDは候補集との対応用で、読み込みに候補集は不要。
本人が対話で採用した五つの理想を上位の軸にする。下記の履歴にはエージェントによる実装や規則も含まれ、全てを本人が直接考案・承認したと証明するものではない。
「避けたい選択」が実際にあったものは実差分、明文化された規則は方針、Goodだけ確認できたものは仮想対比と記す。

## 局所性と共有範囲：使用箇所に置く／共通の正本を持つ

設定・処理の適用範囲と変更理由を揃える。複数箇所で同じ意味を持ち一緒に変わるものは共有し、独立して変わるものは局所に残す。以下の図の設定は、この判断の具体例である。

**R06・R07：実差分。** 図固有の位置・軸設定を共通YAMLから描画直前のRリストへ戻した。一方、土台テーマは小さな共通関数にし、図別のtheme調整を残した。

選ぶ基準は共有の必要性と利用者の変更方法。同じ採用条件を複数工程で使う場合は正本を一つにする。一図で使う値を正本の名目で外へ出したり、共通化した土台で図別調整を消したりしない。

根拠：[設定の局所化](https://github.com/Hide-Fun/mycoheterotrophy_in_calypsoinae/commit/25145fbb63e3975bd5e95b67728d1a3acf9b77a8)、[共通テーマ](https://github.com/Hide-Fun/mycoheterotrophy_in_calypsoinae/commit/5203d891ef0e77f4a56b7407adf47de162aac363)。

## 共通化：計算を共有する／対象選択を見せる

**V03：選択の明記、Badは仮想。** 同位体計算のreference/targetは研究ごとに異なるため、呼出側で明示して共通計算へ渡す。
採用する参照群をSkillが決める例ではない。安定したドメイン規則に意味のある再利用先があれば、その規則の関数化は合理的。

根拠：[解析側に残した対象選択](https://github.com/Hide-Fun/isotope20250227/blob/796f9f3d60be151dc252af0d91b6ea9475502d80/docs.qmd#L240-L261)。

## 意味を保った統合：条件の違いを明示する／役割の違いを分ける

対象は形式を問わず、データ・結果・文書などの成果物。同じ役割・構造のものは条件や属性の違いを明示して一まとまりに扱い、探す・比べる・直す手戻りを減らす。異なる役割や更新単位は保ち、一ファイル化自体を目的にしない。以下のCSV統合は、この判断の具体例である。

**A13：方針、Badは仮想。** 同じ分析の条件別CSVは、条件を列に持たせると一度の読込みで比較できる。値、重複行の数、条件への割当てを維持する。
標本単位と群の要約、異なる分母や単位は、列名の一致だけでまとめない。生成元変更が依頼されていれば生成時に条件列を付け、保存済みファイルの単発統合なら原解析まで動かさない。

根拠：[CSV統合の範囲・互換性・検証](https://github.com/Hide-Fun/academic-agent-instructions/blob/f00bbb089626cd0362ecaae7baf34d4e0d925bef/.agents/skills/consolidate-csv-outputs/SKILL.md)。この調査では、複数CSVを一表へ置換した実コードの修正対までは確定していない。

## 型：データの意味を保持する／表示だけを変える

**D04：実差分。** Excelで欠測を空欄に見せるための全列文字列化を表生成から外し、書出し側のkeepNA指定へ移した。
表示の都合による型変更を避ける例であり、文字列として定義された識別子を数値へ変える根拠にはしない。

根拠：[表生成とExcel表示の分離](https://github.com/setg-mh-lab/dwalm/commit/5210a17c681eaf39190176ca69afbdc1a4a5c243)。

## 構成：途中を読める形／運用に必要な入口

**R13・R14：実差分。** 深い反復を意味のある中間表とキーによる結合へ変え、解析本体を工程別の上から読めるスクリプトに置いた。
joinの多重度、行順、乱数列、結果の意味は保持する。ループの存在だけを問題にしない。公開CLIや無人実行が目的ならdispatcherを残す理由がある。

根拠：[中間表と結合](https://github.com/Hide-Fun/mycorrhizal_schizaea_dichotoma/commit/419c0aacd2511bbd9ba8bb1c7fe97c714a4fddb7)、[工程別の入口](https://github.com/Hide-Fun/mycorrhizal_schizaea_dichotoma/commit/559e2d55693b453bf72885ecb98924038751afb0)。

## 再実行：描画だけ／上流の変更

**R10・R05：実差分。** 図の調整では保存済みの樹・確率から描画し、rendererから推定を外した。一方、集計条件を直した際には影響するCSVと図も同じ変更に含めた。
再利用には入力・条件との対応が必要。新しい入力や条件を古い保存結果で処理したことにしない。下流の更新範囲はコードの変更行数ではなく依存関係で決める。

根拠：[描画と推定の分離](https://github.com/Hide-Fun/mycoheterotrophy_in_calypsoinae/commit/529bf0f78d82ccdd113f893e26c7ba356a8252e4)、[集計修正と下流更新](https://github.com/Hide-Fun/metabolome_of_opatens/commit/c094182ff67fdac6e1442edf4515c78172d87208)。

## 検証：影響する境界／一回限りの移行検算

**A04：方針の改訂。R11：実差分。** Skillの局所文面、内部処理、共有境界の変更を区別して検証する規則に変えた。移行済みのRDS比較専用コードは削除し、記録とGit履歴を残した。
局所変更でも入出力の意味が変われば文面修正ではない。通常診断・継続的な回帰検査まで除かず、役目の終わった検算だけを退役させる。

根拠：[影響別の検証](https://github.com/Hide-Fun/academic-agent-instructions/commit/01fd512d9a9a4668508d9ec64e5611f69a272c17)、[移行検算の退役](https://github.com/Hide-Fun/mycorrhizal_schizaea_dichotoma/commit/ee5e08622b2e0020d1642136eab17db29178aec1)。

## commit：変更理由を保つ／独立した目的を分ける

**A01：方針。V05：Goodの観測、Badは仮想。** 図の縦横比変更と対応する36図を同じcommitへ、別理由のフォント調整を次のcommitへ記録した。
コード、検査、説明、追跡対象の成果物を同じ目的でまとめる。全プロジェクトで生成物のGit登録を要求する例ではない。既存差分と安全に分けられない変更は混ぜない。

根拠：[意味的な変更単位](https://github.com/Hide-Fun/academic-agent-instructions/blob/4b10fbca58a15118147322521daa9a878a2c5b7a/global/docs/git-workflow.md)、[縦横比の変更](https://github.com/Hide-Fun/isotope20250227/commit/5a62a55baab555072438d89f737dfc57cc9a205f)。

## 説明：直接伝える／必要な留保を残す

**A12：実差分。** 「すべて自動で保存されるわけではありません」を「それぞれ保存方法を決めます」に変え、読み手が取る行動を示した。
否定が結果そのものの場合や、具体的な誤解を防ぐ場合は残す。検証の限界を隠す短文化はしない。

根拠：[説明文の改訂](https://github.com/Hide-Fun/academic-agent-instructions/commit/344dec9318ad7398c37207c82943da065bae3b7e)。

## レビュー：必要な判断を示す／変更を増やさず終える

**D13・D17：Goodの観測、Badは仮想。** 住所の確認表では一致行と確定済みを除き、既存値・候補値・理由を並べた。別件では既実装と確認できたため追加commitを作らず終えた。
除外の根拠は追える状態にし、未解決の問題を隠さない。新しい改善案は現在の完了条件に必須でなければ分けて扱う。

根拠：[実差分の候補表](https://github.com/setg-mh-lab/samplesheets/blob/1af464698e71edb85d464d98ed90bf694eb36f31/script/prepare_address_difference_review.py#L102-L134)、[追加実装不要の報告](https://github.com/setg-mh-lab/samplesheets/issues/47#issuecomment-5565531336)。
