# 解析 family の Skill パッケージ契約

## 1. 目的と規範語

この契約は、複数 repository に散在する解析 script、notebook、解析メモ、既存成果物を静的に調べ、同等の解析を一つの再利用可能な Skill family へまとめるための決定規則を定める。大量生成でも同じ入力証拠から同じ family 境界、同じファイル構成、同じ検証結果が得られることを優先する。

`MUST`、`MUST NOT`、`SHOULD`、`MAY` はそれぞれ必須、禁止、原則、任意を表す。科学パラメータ、実験単位、反復構造、比較 family、未確認の package 既定値を発明してはならない。

この契約が扱うのは仕様化と Skill packaging である。元解析の再実行、図表の再生成、解析結果の再計算、外部 repository の内容の取り込みは対象外とする。

## 2. 入力証拠と portable locator

### 2.1 証拠の優先順位

採用された解析経路は次の順で判定する。

1. 実際に成果物を生成したことを示す実行 entrypoint と検証可能な成果物
2. entrypoint から到達可能な実行 code
3. 実行 log、manifest、テスト
4. README、解析メモ、コメント
5. 採用経路と確認できない代替実装、draft、demo

説明と実行 code が矛盾するときは上位の証拠を優先する。複数経路のどれが採用されたか確定できない場合は一つを任意に選ばない。

### 2.2 locator

絶対 path、`~`、host 名、user 名を Skill に記録してはならない。source は次の組で識別する。

```json
{
  "repository_id": "owner-or-local-repository-slug",
  "repository_revision": "full-commit-sha-or-null",
  "relative_path": "path/from/repository/root",
  "content_sha256": "lowercase-hex-sha256",
  "role": "entrypoint | implementation | documentation | test | output_evidence",
  "evidence": "concise static reason this source informs the specification"
}
```

- `relative_path` MUST be repository-relative POSIX path and MUST NOT contain `..`.
- `repository_revision` is a full commit SHA only when confirmed; otherwise `null` とする。mutable branch 名を代用しない。
- untracked または非 Git source でも `content_sha256` は必須とする。
- 外部 repository の source code、data、成果物を Skill 実体へ copy してはならない。
- source の抜粋も原則保存しない。判断根拠は locator、hash、短い要約、必要なら行範囲で記録する。
- source repository 自体が Skill repository のときも同じ表現を使い、相対 path だけで参照する。

各 Skill は追加必須参照 `references/source_provenance.json` を持ち、`sources`、`family_decisions`、`parameter_conflicts` を記録する。これは実行 parameter の正本ではなく、静的な来歴と判断記録である。長い code や実行 log を含めてはならない。

## 3. 解析単位と family clustering

### 3.1 原子的処理の抽出

各採用経路から、入力に対して一つの観察可能な変換、描画、モデル操作、検査を行い、一つの出力または判定を作る原子的処理を抽出する。抽出、変換、要約、結合を一手順へまとめない。package 関数内部の自動計算は分解しない。

各候補実装から次の canonical signature を作る。

```text
module sequence
+ semantic input roles
+ ordered atomic operations
+ formulas / filters / grouping / joins
+ plot grammar or model family and design branch
+ semantic output roles and invariants
```

I/O path、保存形式、project 固有の文字列、column の実名、関数の単なる別名、style だけの差は signature から除外する。結果を変える operation、順序、式、欠測方針、比較 family、model design、plot layer は除外してはならない。

### 3.2 コピー・派生実装のクラスタリング手順

候補ごとに次を順番に適用する。

1. byte-identical または comment・format・I/O wrapper だけが異なる script は同じ implementation variant とする。
2. project 名、種名、地点名、列の実名を role へ置換した後、canonical signature が同じなら同じ family とする。
3. 共通 core に任意の明示 parameter または明示 branch を与えるだけで全 variant を表せ、入力・出力 contract と科学的解釈が同じなら同じ family とする。
4. 必須入力 role、出力の意味、数式、operation 順序、model design、比較 family、可視化 grammar のいずれかが非互換なら別 family とする。
5. 一方が他方の前処理・作図・統計の一部分にすぎず、単独の user intent と入出力 contract を持たない場合は独立 family にせず、包含する family の module とする。
6. 独立して呼び出す user intent と安定した入出力 contract を持つ場合は、共有 helper があっても別 family とする。
7. 判定証拠が不足する候補は `unresolved_cluster` とし、既存 family へ吸収しない。

ファイル名、repository、著者、project、言語が同じという理由だけで cluster 化してはならない。逆に、実装言語や column 名が違うという理由だけで分割してはならない。

### 3.3 variant と conflict

同一 family 内の複数実装は `source_provenance.json` の `implementation_variants` へ記録する。処理結果に影響する値が source 間で異なる場合は次のように扱う。

- 採用経路が一意に確認できる: その経路の値を仕様化し、他を `superseded_or_unadopted` と記録する。
- 差が明示的な適用条件で分岐する: 一つの family の named branch とし、条件を MD と JSON の両方に記録する。
- 採用経路または適用条件が不明: 値を `null`、該当 path を `author_input_needed` に記録し、恣意的な多数決、最新 mtime、最大頻度で決めない。
- 差が family の科学的意味または入出力 contract を変える: 別 family とする。

conflict record は `conflict_id`、対象 semantic parameter、各 source locator と observed value、resolution status、採用理由または author question を持つ。

## 4. 1 family = 1 Skill と既存 Skill の reuse

一つの family は原則一つの Skill とする。PREP、VIZ、STAT が同じ user intent の一連の module であり、共有入出力 contract を形成するなら一つの Skill にまとめる。単にファイル数を減らす目的で異なる user intent を統合してはならない。

新規 Skill を作る前に、既存 Skill ごとに次の順で reuse を判定する。

1. description の user intent と適用時機が一致する。
2. semantic input roles と output roles が候補 family を包含する。
3. canonical operation sequence と科学的解釈が同等である。
4. 不変条件、停止条件、scope boundary が候補を弱めずに包含する。
5. 差分が既存 parameter または既存の明示 branch だけで表せる。

5条件すべてを満たす場合は `reuse_existing` とし、新規 Skill を作らない。既存 Skill に小さな一般化を加えれば満たせる場合は、既存利用者の contract を壊さず description が過度に広くならないことを確認して `extend_existing` とする。それ以外は `create_new` とする。

既存 isotope Skill のように PREP、VIZ、STAT が別々の明確な user intent と callable interface を持つ実装は、有効な既存範囲として尊重する。新しい family の「6 reference を一つの package に持つ」という規則だけを理由に、既存 Skill を重複作成したり強制統合したりしない。同等範囲なら既存 Skill を reuse し、不足 module は非該当仕様として扱うか、user intent が独立する場合だけ別 family を作る。

reuse 判定は次を `family_decisions` に残す。

```json
{
  "candidate_family_id": "stable-kebab-case-id",
  "decision": "reuse_existing | extend_existing | create_new | unresolved_cluster",
  "existing_skill": "skill-name-or-null",
  "matched_contracts": [],
  "unmatched_contracts": [],
  "evidence_source_ids": []
}
```

## 5. Skill package の必須構造

新規 family package は次を MUST とする。

```text
<skill-name>/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── data_preprocessing_workflow.md
│   ├── data_preprocessing_params.json
│   ├── data_visualization_workflow.md
│   ├── data_visualization_params.json
│   ├── statistical_analysis_workflow.md
│   ├── statistical_analysis_params.json
│   └── source_provenance.json
├── scripts/
│   └── quick_validate.py
└── tests/
    ├── contract_test.py
    └── fixtures/                  Optional; only when a stored fixture is necessary
        └── contract-minimal/
```

`SKILL.md` は短い router とし、目的、scope、重要な停止条件、現在の request に必要な reference の読み分けだけを置く。詳細 schema や長い例を重複させない。実行 helper は、反復利用される決定的処理として実装する根拠があるときだけ `scripts/` に追加してよい。source repository の script をそのまま copy して helper としてはならない。

`tests/contract_test.py` は必須とし、parser と contract validator の成功・代表的失敗を最小入力で検査する。stored fixture を使う場合、`tests/fixtures/contract-minimal/` には最小の人工 fixture のみを置く。研究 data、元成果物、source の縮小 copy を置かない。stored fixture が不要なら空 directory や placeholder を作らず、test が temporary fixture を生成する。

Skill 名は lowercase kebab-case、64文字未満、domain または処理 intent を識別できる名前とする。

## 6. SKILL.md と trigger description

frontmatter には `name` と `description` を必須とする。description は一文または二文で、次の二要素を含める。

- **what**: 何を解析または仕様化する Skill か。
- **when**: どの user intent または解析段階で使うか。

近接 Skill への誤 routing を防ぐ必要がある場合だけ簡潔な除外境界を加える。filesystem path、個別 repository、ファイル名一覧、6成果物名、保存形式、package 一覧、全機能一覧を description に列挙してはならない。種名、地点名、Figure/panel 名、単一 project の呼称を trigger にしてはならない。

良い形は「`<semantic work>` を行う。`<when/user intent>` のときに使い、`<likely confusion>` には使わない」である。実際の文言は family ごとに具体化し、catch-all の「データ解析全般」を避ける。

`SKILL.md` から6 reference と provenance へ相対 link を張り、各 reference を読む条件を明記する。実行権限、外部変更、保存先を暗黙に拡大しない。

## 7. 6必須 reference の共通 contract

全 Skill は次の6ファイルを正確な名前で持つ。

1. `data_preprocessing_workflow.md`
2. `data_preprocessing_params.json`
3. `data_visualization_workflow.md`
4. `data_visualization_params.json`
5. `statistical_analysis_workflow.md`
6. `statistical_analysis_params.json`

### 7.1 MD の必須 section

各 workflow MD は順番を固定して次を持つ。

1. `対象範囲`
2. `入力契約`
3. `番号付きの原子的処理`
4. `出力契約`
5. `完了条件`
6. `対象外`
7. `AUTHOR_INPUT_NEEDED`

各処理は `## PREP-01 ...`、`## VIZ-01 ...`、`## STAT-01 ...` の形式とし、次の field を一度ずつ持つ。

```markdown
- 入力：
- 操作：
- 出力：
- 実行条件：
- 停止条件：
- パラメータ：`parameters_by_step.<STEP-ID>`
```

### 7.2 JSON の必須 top-level key

全 params JSON は次の key をこの順で持つ。

```json
{
  "schema_version": "1.0",
  "module": "preprocessing",
  "module_applicability": {
    "status": "applicable",
    "reason": null
  },
  "column_roles": {},
  "input_contract": {},
  "output_contract": {},
  "step_order": [],
  "parameters_by_step": {},
  "validation_parameters": {},
  "author_input_needed": []
}
```

`module` はそれぞれ `preprocessing`、`visualization`、`statistics` とする。statistics だけは `module_applicability` の後に `execution_readiness` と `design_parameters` を追加する。

### 7.3 非該当 module

family に module が存在しなくても6ファイルを省略しない。非該当 MD は7 section をすべて持ち、`番号付きの原子的処理` に「該当する原子的処理なし」と明記し、`対象外` にこの family がその module を扱わない semantic reason を記載する。

対応 JSON は次を満たす。

- `module_applicability.status` は `out_of_scope`。
- `module_applicability.reason` は空でない短い semantic reason。
- `column_roles`、`input_contract`、`output_contract`、`step_order`、`parameters_by_step`、`validation_parameters` は空 object または空 array。
- `author_input_needed` は空 array。非該当は不明点ではない。
- statistics の場合は `execution_readiness.status` を `not_applicable`、`blocked_by` を空 array、`design_parameters` を空 object とする。

`out_of_scope` module に placeholder step、架空の parameter、将来候補を置いてはならない。

## 8. step ID、順序、MD/JSON parity

### 8.1 ID 制約

- preprocessing は `^PREP-[0-9]{2,}$`、visualization は `^VIZ-[0-9]{2,}$`、statistics は `^STAT-[0-9]{2,}$` のみを使う。
- applicable module は `01` から始まり、数字順で欠番・重複なく連続する。
- 1桁をゼロ埋めし、`PREP-1`、suffix、branch letter を使わない。
- out-of-scope module は step ID を一つも持たない。
- ID は source の行番号や関数名ではなく canonical operation sequence に対して割り当てる。

### 8.2 parity 規則

`step_order`、MD 見出し順、`parameters_by_step` の key 順序と key 集合は完全一致しなければならない。各 MD step の `パラメータ` は同じ ID の JSON object を一意に参照する。値が不要な step は空 object を持ってよい。

内容 parity は次を満たす。

- JSON の値は対応 MD step で使用される、結果へ直接影響する値だけである。
- MD の operation、条件分岐、停止条件を一意にするのに必要な値は、説明文で固定するか対応 JSON に存在する。
- JSON に長い手順、根拠、provenance、実行 log を置かない。
- MD と JSON で式、欠測方針、group key、join relationship、layer 順、model branch、比較 family、閾値が矛盾しない。
- 分岐は一つの step に隠さず、独立 step または JSON の明示 branch とする。
- JSON object の serialized key 順は validator の対象とし、generator と formatter で安定化する。

## 9. module 境界

### 9.1 PREP

PREP は必須列・role 検査、型・文字列・factor 正規化、行抽出、role 付与、group 化、reshape、派生値、join、集約、annotation 用 table 作成、完全性検査を扱う。モデル適合、推測統計、plot layer、file I/O を含めない。

PREP JSON は該当する範囲で、column role、型、正規化、filter、group key、式、join key と relationship、要約統計、欠測方針、検査閾値を持つ。該当しない optional 項目の空雛形を増やさない。

### 9.2 VIZ

VIZ は `plot_ready_data` と必要な annotation table を受け取った後の描画だけを扱う。base data/mapping、data role、layer 順と条件、scale、axis、coordinate、facet、theme、annotation、panel 合成を仕様化する。群分け、平均、label 位置、統計検定を再実装せず、保存設定を含めない。複数 project が混在する入力は pool せず停止する。

### 9.3 STAT

STAT は `analysis_ready_data` を受けた後の推測統計を扱う。response、explanatory role、独立実験単位、技術反復、block、反復測定、欠測・除外・変換、model branch、診断、EMM、contrast、補正、comparison family、CLD、保持結果列を仕様化する。

`execution_readiness.status` は `ready | review_required | blocked | not_applicable` のいずれかとする。独立実験単位、反復構造、block role、必要な comparison family のいずれかが未確定なら `blocked` とし、未確定 path を `blocked_by` に列挙する。診断 p 値、収束警告、有意性で model branch を自動選択してはならない。技術反復を根拠なく独立な `n` としない。

interaction があるときは条件付き EMM と comparison family を定義する。comparison family または補正法が未確定、あるいは EMM/contrast が推定不能なら CLD step を blocked とする。CLD は同じ文字が等価性を示さず、指定した補正と有意水準で差を検出できなかったことだけを示すと MD に記載する。

PREP の `analysis_ready_data` / `plot_ready_data`、STAT の `annotation_table` / `cld_table`、VIZ の入力 contract は role、必須列、一意 key が一致しなければならない。

## 10. 文脈除去と role/column contract

### 10.1 除去対象

workflow、params、SKILL entrypoint、validator fixture から次を除去する。

- project ID と project 間の loop、分割、比較
- 種名、地点名、個体名、処理区の実値（解析原理そのものの場合を除く）
- Figure 番号、panel 記号、生成日、commit 記述
- 絶対 path、home 相対 path、ローカル directory 構成、入力 filename、sheet 名
- 読込・保存先、CSV/PNG/PDF 等の保存形式、device、寸法、DPI
- package install/load、環境構築、version（再現環境自体が明示 scope の場合を除く）
- 偶然観測された行数、群数、package 内部処理、未確認の既定値

provenance の `repository_revision` は来歴 key であり、この「commit 記述」除外の例外とする。解析 workflow の parameter としては使わない。

### 10.2 一般化

実列名は `response`、`group`、`block`、`experimental_unit_id`、`sample_id`、`reference_role`、`target_role`、`x`、`y` などの semantic role へ置換する。実適用時の列対応は `column_roles` に置く。

固有群値は `reference_group_value`、`target_group_values` 等の parameter とする。data から計算する axis、break、label position は結果値でなく計算規則を保持する。次の適用先で決める値は `null` と `author_input_needed` にする。

科学的に安定した変数名や単位は、複数 project で同じ意味を持ち、単なる local alias でない証拠がある場合だけ保持してよい。一般化によって数式、単位、reference の科学的意味を失わせてはならない。

## 11. 不明値と author_input_needed

不明な必須値は `"AUTHOR_INPUT_NEEDED"`、空文字、`TBD`、推測値で穴埋めせず JSON 値を `null` にする。対応する `author_input_needed` item は次の exact schema を使う。

```json
{
  "path": "design_parameters.experimental_unit",
  "question": "AUTHOR_INPUT_NEEDED: define the independent experimental unit from the study design"
}
```

- `path` は同じ JSON 内の存在する leaf への JSON dot path とする。
- `question` は一つの判断だけを短く尋ねる。
- 各 `null` が不明値を表す場合、対応 item がちょうど一つ存在する。
- 意味上の null（例: facet なし、row filter なし）は author input を要求しないが、schema で nullable semantics を明記する。
- `author_input_needed` が空なら空 array とする。
- 同じ未解決判断を複数 path へ複製せず、必要なら一つの design parameter を参照する。

STAT が `blocked` のとき `execution_readiness.blocked_by` は未解決 path の部分集合ではなく、実行を妨げる path の完全な集合とする。

## 12. agents/openai.yaml

`agents/openai.yaml` は最低限次を持つ。

```yaml
interface:
  display_name: "Human-readable family name"
  short_description: "25-64 character UI summary"
  default_prompt: "Use $skill-name to perform the family-specific task."
```

- string 値を quote する。
- `default_prompt` は1文程度で、正確な `$skill-name` を明示する。
- UI 文言は SKILL description と同じ what/when を表し、project 固有語、path、保存形式を含めない。
- icon field を置くなら実在する相対 asset path を使う。placeholder path は不可。
- automatic invocation は既定のままとする。ユーザーが explicit-only を要求した場合だけ `policy.allow_implicit_invocation: false` を追加する。
- 既存 Skill を拡張するときは無関係な `policy` と `dependencies` を保持する。

## 13. validator とテスト範囲

### 13.1 必須 validator

各 package の `scripts/quick_validate.py` は Python standard library だけで offline 実行でき、同じ tree に対して決定的な終了 code と診断順を返す。成功は0、contract violation は1、validator 自身の利用誤りは2とする。診断は `relative-path:rule-id:message` 形式で path、rule ID の順に sort する。

validator は最低限次を検査する。

1. 必須ファイルと exact filename、余分な placeholder/scaffold の不存在
2. `SKILL.md` frontmatter の name/description、folder-name parity、未完 placeholder
3. `agents/openai.yaml` の必須 field、quoted strings、`$skill-name` parity、相対 asset existence
4. 6 JSON と provenance JSON の構文、UTF-8、末尾 comma/comment 不在
5. top-level key、module、schema version、applicability、statistics 追加 key
6. MD section 順、step field、ID regex、連番、MD/JSON/`step_order` parity
7. JSON parameter が対応 MD step から参照され、対応しない step key がないこと
8. unknown `null` と `author_input_needed.path` の双方向整合、path existence、重複なし
9. STAT の blocked rule、`blocked_by` と design unknown の整合
10. PREP/VIZ/STAT 間の output/input role と join key の整合
11. 絶対 path、home path、Figure/panel token、保存設定、install/version、既知 source 固有語の denylist
12. provenance locator の相対 path、SHA-256 形式、source code 非埋込、conflict resolution completeness
13. `openai.yaml` と SKILL description が family scope と矛盾しないこと

自然言語の完全な意味一致を regex だけで証明したと主張してはならない。validator は機械的 invariant を検査し、semantic review checklist を別途出力する。

repository level では system の `quick_validate.py <skill-folder>` または同等の current Skill validator も実行し、frontmatter、命名、scaffold placeholder を確認する。package 固有 validator と generic validator は代替関係ではない。

### 13.2 許可する検証

元解析は再実行しない。許可するのは次だけである。

- Markdown/YAML/JSON/Python の構文検査
- source と仕様の静的照合
- hash と locator の検査
- 最小人工 fixture を使う schema/contract test
- helper が追加された場合の、研究結果を生成しない最小 unit test
- 既存成果物が与えられた場合の静的 metadata または object 構造照合

新しい plot、model fit、統計検定、full pipeline、外部 download を検証目的で実行してはならない。実行しなければ確認できない事項は `not_validated` と報告し、成功扱いしない。

## 14. batch generation の決定性

batch generator は入力候補を `repository_id`、`relative_path`、`content_sha256` の順で sort してから clustering する。family ID と Skill 名は canonical semantic name から作り、発見順、mtime、host path に依存させない。同名衝突は scope を表す semantic qualifier で解消し、連番 suffix を発見順に付けない。

出力 JSON は UTF-8、LF、2-space indent、末尾 newline、sort 済みの schema-defined key 順で書く。配列のうち操作順を表すものは semantic order、set を表すものは stable lexical orderとする。同じ normalized input と契約 version から生成した tree の SHA-256 manifest は一致しなければならない。

生成器は `reuse_existing` を先に適用し、同じ family の重複 directory を作らない。`unresolved_cluster`、採用経路不明、重大 conflict は自動生成対象から隔離し、review queue に送る。

## 15. batch acceptance checklist

各 Skill と batch 全体について、次をすべて満たしたときだけ accept する。

### Family と reuse

- [ ] family は canonical operation、input/output role、科学的意味で cluster 化されている。
- [ ] copy、wrapper、project 固有派生が一つの variant に統合されている。
- [ ] 非互換 design または output meaning を持つ実装が誤って統合されていない。
- [ ] 既存 Skill との5条件 reuse 判定と根拠が記録されている。
- [ ] 1 family = 1 Skill で、重複 Skill がない。
- [ ] unresolved cluster は自動 accept されていない。

### Package と trigger

- [ ] `SKILL.md`、`agents/openai.yaml`、6 reference、provenance、validator が存在する。
- [ ] Skill 名、folder 名、`$skill-name` が一致する。
- [ ] description が what + when を簡潔に示し、path や成果物形式を列挙していない。
- [ ] `SKILL.md` から必要 reference への routing がある。
- [ ] source repository の code/data/output copy が Skill に含まれない。

### 仕様

- [ ] 全処理が PREP/VIZ/STAT の一つだけに所属する。
- [ ] 1 step は一つの観察可能な操作または検査である。
- [ ] 6 reference があり、非該当 module も妥当な空仕様と明示的 out-of-scope を持つ。
- [ ] ID prefix、連番、MD/JSON/step-order parity が完全一致する。
- [ ] PREP/VIZ/STAT の境界が守られている。
- [ ] module 間 role、必須列、一意 key が一致する。
- [ ] project、種、地点、Figure/panel、絶対 path、保存形式、install/version が除去または正当に semantic parameter 化されている。
- [ ] 結果を決める式、順序、欠測、group、join、layer、model、診断、比較設定が保持されている。

### 不明点と統計 design

- [ ] 未確認値は推測せず `null` である。
- [ ] 全 unknown null に一意な `author_input_needed` item がある。
- [ ] 独立実験単位、反復構造、block role、comparison family の不足時に STAT は `blocked` である。
- [ ] `blocked_by` が実行を妨げる全 path を列挙する。
- [ ] model branch を診断結果や有意性で自動選択していない。
- [ ] CLD の制約、補正法、有意水準、comparison family、join key が整合する。

### Provenance と conflict

- [ ] 全 source locator が repository-relative で SHA-256 を持つ。
- [ ] revision は確認済み full SHA または `null` である。
- [ ] source 間 parameter conflict と複数実装の disposition が記録されている。
- [ ] 採用経路不明の conflict を多数決、mtime、便宜値で解消していない。

### 検証と報告

- [ ] package 固有 `quick_validate.py` が exit 0 である。
- [ ] generic Skill validator が exit 0 である。
- [ ] 最小 fixture/contract test が exit 0 であり、元解析を再実行していない。
- [ ] static source-to-spec review が完了し、未検証事項が明記されている。
- [ ] batch を同じ normalized input から2回生成した manifest が一致する。
- [ ] acceptance report に Skill 数、reuse/extend/create/unresolved 数、blocked STAT 数、author input 件数、validator 結果、tree manifest SHA-256 がある。

## 16. 既存 isotope Skill から採用する設計上の教訓

既存 isotope Skill は、短い `SKILL.md`、詳細 reference、`agents/openai.yaml`、file I/O を持たない callable script、入力 role と停止条件、mock fixture による contract test を分離している。この分離は新規 package に踏襲する。

ただし既存実装に含まれる project 列、特定 reference 群名、Figure 番号、固定保存設定、`AUTHOR_INPUT_NEEDED` 文字列は新契約の生成物へそのまま転記しない。新規仕様では semantic role と column contract、`null` + structured `author_input_needed`、module applicability、step parity、portable provenance に置換する。既存 Skill 自体の互換性を壊す変更は、この契約を適用するだけでは行わない。

## 17. 完了報告

一つの batch の報告は次に限定する。

- 作成、拡張、reuse した Skill と family ID
- 各 Skill の PREP/VIZ/STAT step 数
- `author_input_needed` と blocked STAT の件数・要点
- 除去した project 固有情報の種類
- 実行した static validation と最小 contract test
- 実行しなかった解析検証と理由
- 各 Skill tree と batch manifest の SHA-256

検証していない科学的妥当性や再現結果を確認済みとして報告してはならない。
