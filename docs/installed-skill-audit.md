# 導入済みSkillの読取り専用監査

配布リポジトリの検査と、利用端末の導入状況は別に確認する。
Python 3.11以降とPyYAMLが利用可能な環境で実行する。このコマンドは導入・無効化・退役を行わない。

```sh
python3 scripts/inspect-installed-skills.py --codex-home /path/to/codex-home
```

標準出力のJSONはローカル調査用で、実体の絶対pathを含む。会話・Issue・Gitへ全文を転載せず、共有時は必要な集計値とSkill名だけを抜粋する。

worktreeから実行しておりリンク先が別checkoutの正本にある場合は、
`--personal-root /path/to/source/.agents/skills` を明示する。指定していない外部リンクの由来はunknownのまま保持する。

| 値 | 解釈 |
| --- | --- |
| personal | この配布repoの個人Skill正本へのリンク等 |
| locked_candidate | lockに同名項目がある通常ディレクトリ。内容hashの一致は別途validateで確認 |
| system | skills/.system直下のSkill |
| plugin_cache | cache内の各版のSkill。使用中の版とは限らない |
| unknown | 上記に由来を確定できない配置 |
| configured_enabled_plugins | 指定した個人configのenabled=true。上位設定・接続状態・実ロードの証拠ではない |

名前・descriptionは安全なYAML読取りで計測する。文字数はトークン数・課金・削減効果の実測値ではない。
本文やdescriptionの内容は出力しない。壊れたfrontmatter、重複キー、壊れたリンクはerrorsへ記録し終了code 1を返す。
依存不足や監査入力自体の不備はcode 2、正常な集計はcode 0。同名Skillの存在だけでは失敗にしない。

新しいCodex runで発見されたSKILL.mdの絶対pathをJSON文字列配列として保存し、
`--runtime-paths /path/to/paths.json` を指定すると、申告された候補との一致と未発見pathを確認できる。
証拠なしでディスク上の全Skillが常時ロードされるとは扱わない。未指定時のruntime_observedはnullでありfalseとは異なる。

探索はskills直下、.system直下、plugin cacheのmarketplace/plugin/version/skills直下に限定する。
個人Skillのディレクトリリンクは実体を読むが、SKILL.md自体のリンクとplugin cacheのディレクトリリンクは追わない。
別のSkill探索rootや非標準plugin配置は網羅しない。runtimeの未照合pathはその不足を調べる手がかりになる。

再現可能な検証:

```sh
python3 -m unittest discover -s scripts/tests -p 'test_inspect_installed_skills.py'
```

PyYAMLのない既存の全体検査環境ではこの追加検査はskipされる。監査機能の受入時はPyYAMLのある環境で成功を確認する。
