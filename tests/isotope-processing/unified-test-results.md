# 同位体統計Skill統合の検証記録

実施日: 2026-08-30。合成データのみを使用し、元の研究データ・研究スクリプト・過去の受入台帳は変更していない。

## 実行結果

| 検証 | 結果 |
| --- | --- |
| `Rscript --vanilla tests/isotope-processing/test-unified-inference.R` | 11項目成功。LM／LMM例とも `status=ok` |
| `Rscript --vanilla tests/isotope-processing/run-mock-test.R <一時出力先>` | 成功。27行・単一project、固定ブロック4応答、LM／LMM分岐を確認 |
| 同梱exampleのCLI `--confirm-lm` と `--confirm-lmm` | 両方終了コード0。各12行の係数／EMM表、6行の比較表 |
| skill-creatorの `quick_validate.py` | 統合先Skillはvalid |
| `bash scripts/check-skills.sh` | 全90個人Skill、lock構成、Python 91テスト、現行63パッケージのvalidator／contract testが成功 |
| 一時的なCODEX_HOMEでの個人Skill lifecycle | 90件を検出・検証、リンク作成、既存パス退避、rollback、元の正本不変を確認 |
| 統合前後の来歴 | 旧3件の出典と受入hashを移行記録へ保持。他63件の受入hashは不変 |
| `git diff --check` | 成功 |

全体検証ではRの起動設定を無効化し、Python bytecode cacheを一時ディレクトリへ分離した。既存mockの出力も一時ディレクトリへ保存し、以前の保存結果を上書きしていない。最初の全体検証は現行台帳の移動先とテスト用ディレクトリ作成の衝突で19件失敗したが、`exist_ok=True`で準備処理を修正後、91件すべて再実行して成功した。

## 回帰で確認した境界

- 未確認の既定LM・実行例、確認理由の未解決、独立性未確認を拒否。
- plotなしの単一δ応答、明示した任意の応答列名、入力行IDを保持。
- 欠測・重複ID・複数project・LMMのplot欠落を拒否。
- 同じ採用モデルへの独立したemmeans呼出しと、Tukey調整済み／無調整p値が一致。
- 適合失敗または分散境界flagを注入してもLMMからLMへ切り替えない。

境界flagの試験は制御された注入であり、実データでのゼロ分散推定の再現ではない。既存27行mockの統計結果は `review_required` のままで、テスト成功をモデル妥当性の承認とは扱わない。glhtとの数値一致は、ユーザーが承認した方法変更のため検証対象外。

## 実行環境・反映範囲

R 4.6.0、glmmTMB 1.1.14、DHARMa 0.4.7、emmeans 2.0.3、multcomp 1.4.30、multcompView 0.1.11。

実グローバル環境への書込みはしていない。既存のisotope-statistical-processingリンクはリポジトリの正本を指すことを読取りで確認した。旧3件のグローバルパスは不在。新しいCodex runで旧入口が候補から消え、更新されたSkill説明と確認フローが読み込まれることを確認する必要がある。
