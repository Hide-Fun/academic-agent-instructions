# system版とstandalone版の同名Skill

同名system版が利用できる場合はsystem版を優先する。standalone版は明示選択で退避し、通常setupで再導入しない。
system版がない環境ではlock管理版を導入・検証する。名前だけでsystem版を生成したりplugin cacheからコピーしたりしない。

2026-09-18に確認したopenai-docsでは、system版は38行、standalone版は161行だった。
system版は公式資料の検索・取得を先に行い、主参照を0–1件へ制限する。
lock管理版はCodexの広範な自己知識にmanual helperを優先する説明が長く、同名でも手順は同一ではない。
この観測は両版の内容差であり、Codexの同名解決優先順位を保証しない。版更新後は再比較する。

setup-skills.sh / setup-skills.ps1 のinspect・dry-runは共通Python helperを使い、
system-preferredまたはsystem-conflict-retire-explicitlyを表示する。
後者ではinstallも停止し、利用者が変更したstandalone版を無断で置き換えない。

## 明示選択による退役と復元

Python helperの引数はmacOS・Linux・Windows共通。以下のpython3はWindowsではpythonに読み替える。

```sh
python3 scripts/manage-locked-skills.py retire-inspect --codex-home /path/to/codex-home --skill openai-docs
python3 scripts/manage-locked-skills.py retire-dry-run --codex-home /path/to/codex-home --skill openai-docs
python3 scripts/manage-locked-skills.py retire --codex-home /path/to/codex-home --skill openai-docs
python3 scripts/manage-locked-skills.py retire-rollback --codex-home /path/to/codex-home --backup /path/to/codex-home/backups/retired-locked-skills/TRANSACTION
```

retireはcleanな配布repo、lockと一致する実体、同名system版を要求する。
既存standalone版はbackups/retired-locked-skillsへ移し、削除しない。system版・plugin版・認証・設定は変更しない。
rollbackは保存内容のhashと空の復元先を確認し、改変済みbackupや占有済みpathでは停止する。
復元後は同名併存状態へ戻るため、validateは重複を報告する。復元はstandaloneの内容を取り戻す操作であり、併存の常用を推奨するものではない。

個人環境への退役適用は対象・操作の明示依頼に従う。管理機能の実装だけでは端末の全Skillを退役させない。
退役後は新しいCodex runでopenai-docs候補がsystem版だけになったことを確認する。
