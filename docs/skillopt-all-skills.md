# 全個人SkillのSkillOpt評価

> 現行構成への適用状態: stale。2026-09-06の[Skill統廃合](skill-consolidation-2026-09.md)前の記録です。元の評価結果と基準commitは保持し、統合後の入口に対する再評価は未実施です。

Microsoft SkillOptのCodex integrationを使い、`.agents/skills/`の全Skillを同じ境界で評価する。評価対象と結果は次のファイルを正本とする。

- `skillopt-all-skills-inventory.json`: 82 Skillのpathと評価前SHA-256
- `skillopt-all-skills-smoke.json`: 82 Skillを個別targetにしたmock backendの結果
- `skillopt-all-skills-results.json`: review後のCodex backend評価と分類
- `../scripts/skillopt-all-skills.json`: SkillOptの固定版と実行上限

SkillOptはcommit `79124b37e9a6371e13b753f8bcd7adb1e493ade1`へ固定した。今回取得したGitHub archiveのSHA-256は`6994d747470a4f3ab8860dfdac3d090d8b1a913ff7b4247f299c4ab024598247`である。1 Skillあたりsource session最大5件、task最大3件、edit最大4件とし、`--auto-adopt`は使わない。

## 実行手順

固定commitのSkillOpt source checkoutを一時領域へ用意し、次の順で実行する。`CODEX_HOME`やhome環境変数は上書きせず、引数でarchiveと一時stateを指定する。

```sh
python3 scripts/skillopt-all-skills.py inventory \
  --output docs/skillopt-all-skills-inventory.json

mkdir -p /temporary/path/empty-codex-home/archived_sessions
python3 scripts/skillopt-all-skills.py smoke \
  --skillopt-root /path/to/SkillOpt \
  --codex-home /temporary/path/empty-codex-home \
  --state-root tmp/skillopt/mock-state \
  --output docs/skillopt-all-skills-smoke.json

python3 scripts/skillopt-all-skills.py scan \
  --skillopt-root /path/to/SkillOpt \
  --codex-home /path/to/codex-home \
  --tasks-root tmp/skillopt/tasks \
  --output tmp/skillopt/scan.json
```

`smoke`は空の`archived_sessions` directoryだけを受け付け、session内容やprovider応答に依存せず82 targetのCLI契約を検査する。`scan`はsession本文をcommitしない。各promptを対象Skillとの関連性gateへ通し、Skill名の明示呼出しか、名前とdescriptionの固有語が十分一致したものだけをtask draftへ入れる。2件未満は`insufficient_data`とする。draftを人が読み、秘密情報、対象との関連、system文や参照回答の混入がないことを確認した後だけ、別の一時directoryへコピーしてtop-levelの`reviewed`を`true`にする。

```sh
python3 scripts/skillopt-all-skills.py evaluate \
  --skillopt-root /path/to/SkillOpt \
  --codex-home /path/to/codex-home \
  --scan tmp/skillopt/scan.json \
  --approved-tasks-root tmp/skillopt/approved \
  --state-root tmp/skillopt/state \
  --raw-output-root tmp/skillopt/raw \
  --output tmp/skillopt/evaluation.json
```

`evaluate`は`reviewed: true`とinventoryのtarget path一致を確認し、該当するSkillだけをCodex backendへ渡す。live Skillは変更せず、baseline、candidate、held-out gate、edit件数だけを公開結果へ残す。raw task、応答、evidenceは`tmp/`からcommitしない。

## 今回の結果

82 Skillすべてのmock smokeは成功した。677 archived sessionsをscanした結果、厳格な関連性gateと2-task最低条件を満たしたのは`create-docx-redline-diff`だけだった。reviewした2 taskをCodex backendで評価したが、held-out scoreはbaseline 0.0、candidate 0.0で、gateは提案を棄却した。採用editは0件であり、Skill本体の変更とproposal diffはない。

残る81 Skillは`insufficient_data`である。無関係なsessionを学習根拠にした最適化は改善を示さないため、Codex backendへ送らなかった。今後、各Skillを明示して実行したreview可能なtaskが2件以上archiveへ蓄積した時点で、同じ固定条件から再評価する。
