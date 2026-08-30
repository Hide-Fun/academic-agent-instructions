# 同位体統計：モデル適合から多重比較まで

## 対象範囲

一つのprojectに限定済みの観測値について、モデル確認、適合、診断、EMM、Tukey全対比較、CLD、結果表作成を一つのプロセスで行う。既定の候補はLMだが、ユーザー確認前には実行しない。δのみ、εのみ、一つまたは複数の数値応答を明示して扱える。前処理、ε計算、project間比較、作図、ファイル保存は対象外。

設定の正本は [parameters.json](parameters.json)、実行インターフェースは [input-contract.md](input-contract.md)。

## 1. ユーザーとモデルを決める

LM (`independent_lm`) を初期候補として提示し、実験単位、反復、ブロック、欠測・除外規則、singletonの扱いを確認する。独立性を未確認のまま既定LMを実行してはならない。

回答後だけ `model_choice_confirmed = TRUE` と選択理由 `model_choice_reason` を設定する。選択は返却結果のdesignとmodel_selectionに保存され、同じ解析では再利用できる。研究デザインが変わった場合は再確認する。

- 独立性を確認したLM: `response ~ label`。plot列は不要。
- ユーザーが選んだLMM: `response ~ label + (1 | plot)`、Gaussian identity、`dispformula = ~1`、`REML = FALSE`。
- 既存の固定ブロックLMも明示選択で利用可能: `response ~ plot + label`。

LMMからLMへの自動切替はしない。分散、収束、DHARMaのp値、有意性からモデル枝を変更しない。交互作用・共変量はこの実装の対象外。

## 2. 解析入力を検査する

応答集合をresponsesで指定する。省略時はd13c, d15n, e13c, e15nの4列だが、指定した列だけを検査・解析する。列名、有限な数値、2群以上、label_levelsとの完全一致、単一project、モデル行列のrankを検査する。技術反復の集約と欠測処理は事前に行い、モデルには `na.action = na.fail` を渡す。

plotはLMMと固定ブロックLMで必要。提供されたobservation_idは非空・非欠測・一意でなければならない。省略時は入力行名を記録IDとして保存するが、IDが異なるだけで独立反復と見なさない。

行数、群別行数、提供されていればplot数と群×plot被覆を記録する。singletonの自動除外はしない。

## 3. 適合・診断

ユーザーが指定した枝をそのまま適合する。適合失敗はreview_requiredとして記録し、別モデルへ変更しない。

LMMでは収束・Hessian・ランダム切片分散、LMではrank・aliased係数を確認する。分散1e-8以下はレビュー用flagであり、切替基準ではない。

DHARMaは各応答についてn=1000、refit=FALSE、plot=FALSE、seed=123+analysis_index。同じsimulation objectにuniformity、dispersion、outliers、quantilesを実行する。p値0.05未満、警告、診断失敗はreview_requiredとし、変換・除外・モデル選択は自動化しない。

## 4. EMMと多重比較

採用した同じモデルについて `emmeans(model, ~ label, type = "response", weights = "equal")` を計算する。EMMの95%信頼区間は無補正、群間の全対比較は応答ごとにTukey補正する。比較表には調整済みp値、無調整p値、区間、補正法、response、analysis_id、comparison_family_idを記録する。

glhtによる比較は実行しない。旧glhtの数値的な再現は要件ではなく、今回のユーザー判断に基づくemmeans標準化である。

CLDは同じEMM、Tukey、alpha=0.05、sort=FALSEから作る。文字は表示補助であり、同じ文字は同等性の証明ではない。応答間で文字を比較しない。結果の本体はEMM・区間・全対比較表とする。

## 5. 結果と完了条件

返却値にdesign、model_selection、prefit_audit、応答別results、結合済みmodel_summary_tableとcontrast_tableを含める。固定効果係数とEMMはresult_typeで区別する。固定効果の区間を計算していない場合はNAを保持する。応答別モデル・診断・EMMオブジェクトも保持する。

全応答でモデル確認の記録と結果または失敗理由があり、応答・比較family・群の識別を失っていないことを確認する。review_requiredは自動採用の成功判定ではない。診断不能な結果や適合失敗はユーザーへ報告する。

保存は呼出側で明示する。関数内ではファイルI/O・plot・取得・環境変更を行わない。
