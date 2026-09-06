---
name: write-audit-academic-manuscript
description: Design, draft, revise, and critically audit evidence-based academic manuscripts, especially Introduction, Materials and Methods, Results, Discussion, and their cross-section integration. Use when Codex is asked to plan or write an IMRaD paper; revise or review a manuscript section; map research questions, hypotheses, analyses, claims, figures, and evidence; assess methodological or statistical adequacy and reproducibility; verify numerical and terminology consistency; calibrate claim strength, alternatives, and limitations; analyze reference papers without imitation; or perform a whole-manuscript traceability audit. Supports Japanese and English scholarly writing from user-supplied drafts, data, analysis outputs, figures, tables, protocols, and literature.
---

# 学術論文を設計・執筆・監査する

論文を流暢な文章の生成課題ではなく、問い・方法・証拠・解釈を接続する論証設計として扱う。ユーザーが求めた範囲だけを執筆または監査し、科学的判断を研究者から奪わない。

## 原則

- 不明な事実、数値、引用、手順、結果を補完しない。欠落は `[著者確認: ...]` として具体化する。
- 観察事実、直接支持される解釈、複数証拠からの統合、機構仮説、一般的含意を区別する。
- 論理の飛躍、暗黙の前提、サンプルサイズ、選択・測定バイアス、統計的仮定、再現可能性、代替説明、反対研究を批判的に検討する。
- 数値や解析の正しさを文章だけから認定しない。可能なら一次データ、コード、モデル出力、Figure・Table の元資料を照合する。根拠なしに数値を変更しない。
- 情報源が矛盾するときは黙って統合せず、矛盾箇所、各根拠、解決に必要な判断を示す。
- 参照論文から分野慣行と執筆上の選択を抽出するが、特徴的表現、構文列、固有の物語を模倣しない。
- 重要度と証拠強度を別々に評価する。強調は副詞ではなく、配置、段落の独立性、文章量で表す。
- 全文再生成より、問題 ID に対応した削除、移動、分割、統合、局所改訂を優先する。
- 自動監査の収束を科学的正しさの保証として表現しない。検証範囲と残る不確実性を明示する。

## 参照先を選ぶ

最初に [common-framework.md](references/common-framework.md) を読む。その後、依頼範囲に応じて必要なものだけを読む。

- Introduction: [introduction.md](references/introduction.md)
- Materials and Methods: [methods.md](references/methods.md)
- Results: [results.md](references/results.md)
- Discussion: [discussion.md](references/discussion.md)
- 複数セクション、Abstract、Title、Conclusion、Figure・Table を含む統合: [integration-audit.md](references/integration-audit.md)
- 全文の包括監査、要件網羅性の確認、スキル自体の回帰確認: [quality-gates.md](references/quality-gates.md)

単一セクションの局所修正で、無関係なセクション参照を読み込まない。全文作業では Introduction と Methods の設計を先に進め、Results の証拠構造を確定してから Discussion を作り、最後に統合監査を行う。

## 菌従属栄養・植物と菌の共生に関する原稿

菌従属栄養、ラン菌根、同位体生態、共生関連omicsの執筆・推敲では、[分野別ガイド](references/mycoheterotrophy/guide.md)を追加で読み、そこから節・データ種別に合う参照だけを選ぶ。旧 `mycoheterotrophy-manuscript-writer` の専門表現と論証規範をここへ統合した。

共通の証拠・主張・改訂範囲は本Skillに従い、分野別資料は背景の置き方、結果から機構解釈への慎重さ、節ごとの表現に適用する。他分野の原稿には自動適用しない。別論文の特徴的表現を模倣せず、数値・結果を文体調整で補完しない。

## ワークフロー

### 1. 依頼と証拠の範囲を固定する

- 新規執筆、局所改訂、批判的レビュー、統合監査のどれかを判定する。
- 対象セクション、出力形式、投稿先、文字数、維持すべき著者判断を確認する。
- 利用可能な草稿、データ、解析出力、コード、図表、文献を目録化する。
- 不足があっても実行可能な部分を進める。科学的結論を変える選択だけは推測せず、著者判断へ回す。
- 最新の投稿規定や文献状況が必要なら、公式情報または一次文献を確認する。確認できない引用を生成しない。

### 2. 現状を忠実に再構成する

草稿がある場合、改訂前に段落機能、問い、回答、証拠、次に残す問いを抽出する。著者の意図を好意的に補完せず、実際に書かれている論理を記録する。資料間の矛盾と検証不能箇所を分ける。

### 3. 論文設計を作る

依頼範囲に応じて研究課題マップ、仮説・予測マップ、主張―証拠マップ、Figure・Table マップ、セクション契約を作る。各項目へ安定した ID を付け、後続の問題台帳と改訂差分で再利用する。

### 4. 構造から文章へ進む

セクション固有ガイドに従い、まず節と段落の役割、次に文の順序、最後に文体を調整する。問いに対する回答、証拠の強さ、読者の知識状態を先に決め、接続詞で論理関係を後付けしない。

### 5. 独立監査を行う

全文または複雑な複数セクション監査では、環境が対応しユーザーが禁止していない場合、2–4 個の独立サブエージェントへ監査を委譲してよい。このスキルは、科学的妥当性、構造・読者状態、統計・数値、敵対的査読など、互いに独立な監査軸へのサブエージェント利用を明示的に指示する。

- 各エージェントへ必要最小限の同じ原資料を渡し、他エージェントの結論や期待回答を渡さない。
- 監査役には原則として全文を書き直させず、問題 ID、箇所、重大度、根拠、修正原理を出させる。
- 単純な局所作業、サブエージェント非対応環境、または待ち時間に見合わない場合は、同じ監査軸を分離した自己監査として行う。
- 指摘は多数決で採用せず、一次資料、研究課題、方法、証拠強度に基づいて統合する。

### 6. 問題台帳から改訂する

重複指摘を統合し、致命的、重要、軽微に分類する。科学的矛盾、トレーサビリティ欠落、数値矛盾、主張強度、構造、冗長性、文体の順で処理する。監査のみを求められた場合は、明示的な依頼なしに本文を書き換えない。

### 7. 回帰監査して停止する

重要な改訂後に、解決確認、新規矛盾、情報喪失、数値・用語・図表、主張強度を再検査する。全文自動監査では、材料が十分ならもう一度独立した重要問題探索を行う。次を満たしたら停止する。

- 致命的問題がない。
- 重要問題が解消済み、著者判断待ち、追加情報待ちのいずれかである。
- 主要な問い、方法、結果、解釈が追跡できる。
- 改訂による新しい重要問題がない。
- 残る差が軽微な文体または著者の選好に限られる。

情報不足が残る場合は反復を続けず、必要資料、影響する結論、実行可能な次の確認を示して停止する。

## 出力を調整する

- ユーザーが求めた成果物を先に返す。内部表をすべて自動的に表示しない。
- 執筆・改訂では、改訂本文、結論を左右する主要変更、未解決の著者確認事項を基本とする。
- 監査では、重大度順の問題、根拠、影響、局所的な修正原理を基本とする。
- 全文作業では、共通設計図、必要な節稿、トレーサビリティ、問題台帳、未解決事項を必要な粒度で残す。
- ファイルを直接編集した場合は、変更ファイルと検証結果を示す。
- 出力言語はユーザーと原稿に合わせる。専門用語、分類、変数名、単位は原稿全体で統一する。
