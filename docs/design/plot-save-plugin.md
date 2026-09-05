# plot・保存系SkillのPlugin化設計

## 結論

現時点ではPlugin化を**保留**し、standalone配布を維持する。

Plugin化そのものは可能だが、現在は `.agents/skills/<skill-name>/` を個人Skillの唯一の正本とし、`$CODEX_HOME/skills/`からそこへ直接リンクしている。一方、PluginはPlugin root内の`skills/`を配布単位とし、導入後のSkill名はPlugin namespace付きで検出される。単純なコピーでは正本が二重になり、単純な移動では既存の正本規約、リンク管理、呼出名、rollback契約を同時に変えることになる。

単一導入単位として共有する必要が明確になった時点で、正本を維持した再現可能なpackage生成と移行手順を先に実装してからPlugin化する。

## 現在の対象

`templates/research-r/docs/visualization/README.md`が案内するSkillと、Issue #12・#13で確定した境界を基準にした。

### 初期Plugin候補

| 役割 | Skill | 判断 |
| --- | --- | --- |
| 保存の共通出口 | `save-publication-figure` | 含める。各作図Skillとproject-local helperを接続する中心契約 |
| 汎用図種 | `reproducible-bar-plot`、`reproducible-jitter-plot`、`reproducible-upset-plot` | 含める。前処理・推論から分離された作図契約 |
| ネットワーク・系統樹図 | `ggbipartite-visualization`、`create-sciname-phylogeny` | 含める。主責務が作図と実出力確認 |
| 同位体図 | `isotope-figure-workflow`、`isotope-plot-delta`、`isotope-plot-epsilon` | 条件付きで含める。3件と保存Skillは同じPluginに置く |

同位体図をraw観測から扱うなら、`isotope-figure-workflow`が参照する`isotope-data-processing`もsupport dependencyとして同梱する。準備済み入力だけを対象にするなら同梱せず、raw入力へのrouteが利用不能であることをmanifestと案内に明記する。宣言されない必須依存を残したまま配布しない。

### 対象外

| 対象 | 理由 |
| --- | --- |
| `unite-taxon-phylogeny` | UNITE screening、文献・配列取得、alignment、系統推定までが主責務で、plot/saveだけのPlugin境界を越える。保存Skillを利用するconsumerとして移行確認は必要 |
| `dynamic-limit-isotope-*-visualization`を含む原子的解析Skill | 解析familyのmanifest、前処理、固定検証と一体で管理される。名前に`visualization`を含むことだけを理由に切り離さない |
| `optimize-map-labels` | 画像・座標表の調整とbrowser handoffが中心で、R plot objectから保存へ至る契約とは異なる |
| `scripts/figure-output.R`、`scripts/check-figure-output.R` | research-r project固有の実行正本。Pluginへ複製せず、対象projectに存在するときだけ優先する |
| research-rの一般原則・入口文書 | project-local規則としてテンプレートに残す。Pluginには図種固有の実行手順だけを置く |
| OpenAI公式・第三者Skill、既存Plugin cache | このrepoの個人作成物ではないため取り込まない |

## 依存境界

| 呼出元 | 必須または条件付きの呼出先 |
| --- | --- |
| `isotope-figure-workflow` | `isotope-plot-delta`、`isotope-plot-epsilon`、`save-publication-figure`。raw入力では`isotope-data-processing` |
| `isotope-plot-delta`、`isotope-plot-epsilon` | 入力判断は`isotope-figure-workflow`、保存は`save-publication-figure` |
| `ggbipartite-visualization`、`create-sciname-phylogeny` | 保存時に`save-publication-figure` |
| `reproducible-bar-plot`、`reproducible-jitter-plot`、`reproducible-upset-plot` | 完成objectの保存時にproject規則または`save-publication-figure` |
| `save-publication-figure` | research-rではproject-local `scripts/figure-output.R::save_paper_figure()`とchecker。helperがなければ明示deviceによるfallback |
| 対象外の`unite-taxon-phylogeny` | Plugin化後も保存Skillへ到達できる呼出名またはproject-local fallbackが必要 |

Plugin化では、Plugin内参照だけでなく、テンプレートと対象外consumerからの参照もnamespace付きの検出名に合わせて検証する。現在の直接名とPlugin版を同時に残すと、同じ責務のSkillが二つ見えるため、互換期間を設ける場合も終了条件を決める。

## standaloneとPluginの比較

| 観点 | 現行standalone | Plugin化 |
| --- | --- | --- |
| 検出・呼出 | Skill名を直接使う。必要なSkillだけ選択導入できる | 一括導入とUI上のまとまりを得るが、Plugin namespace付きの呼出へ案内を更新する |
| 正本 | `.agents/skills/`の一か所。導入先は正本へのlink | Plugin root内の`skills/`が必要。生成物の直編集やrepo内の同期コピーを禁止する仕組みが要る |
| 更新 | link先のcommit更新が反映され、再コピー不要。新runで検出確認 | manifest versionまたはcachebuster更新、再install、新runでの確認が必要 |
| 導入・撤回 | exact nameで選択可能。既存pathを退避し、manifest単位でrollback | Plugin単位で導入・削除する。standalone linkとの衝突、移行時の退避、Plugin再installを別途扱う |
| 利用者影響 | 既存名、文書route、scriptsを維持 | 呼出名、導入手順、Skill件数、更新手順、rollback、利用不能時のfallbackが変わる |

現在の利用形態では、Pluginの主な利点は「一括導入」と「UI上の発見性」である。実行時のR packageやproject-local helperはPluginが導入するものではないため、依存環境の簡略化にはならない。

## 採用する場合の実装範囲

1. 人間確認付きの移行Issueで、Plugin名、personal marketplaceかrepo/team marketplaceか、同位体前処理を含めるか、standalone互換期間を決める。指定がなければpersonal marketplaceを既定候補とする。
2. skills-only Pluginとして`.codex-plugin/plugin.json`と`skills/`を構成し、MCP、App、hookは追加しない。
3. `.agents/skills/`を正本として維持するなら、明示したSkill allowlistと内容hashからPlugin sourceを再生成するscriptを用意し、生成先を手編集しない。repoに同期コピーを正本としてcommitしない。
4. Plugin内相互参照、research-rのroute、対象外consumerの保存routeをnamespace付きの検出名へ揃える。直接名との二重検出を検査する。
5. 既存standalone linkは対象を列挙して退避し、Plugin導入失敗時に元のlinkへ戻せるtransactionとrollbackを用意する。公式・第三者SkillとPlugin cacheは操作しない。
6. Plugin validator、全個人Skill構造検査、Bash/PowerShellの導入・退避・rollback、research-r checker、代表的な作図・保存の最小例を確認する。
7. 新しいCodex runでPlugin名、各Skillの検出名、相互route、standalone重複なし、未導入時のfallbackを確認する。

## 採用判断前の未解決事項

- 単一導入・共有の需要が、既存のSkill個別導入より十分大きいか。
- personal marketplaceとrepo/team marketplaceのどちらを配布境界にするか。
- `isotope-data-processing`をsupport dependencyとして含めるか、同位体図を準備済み入力に限定するか。
- 対象外の`unite-taxon-phylogeny`を含む既存consumerを、Plugin専用名とstandalone名のどちらへ接続するか。
- 既存standalone利用者へ互換期間を設けるか。設ける場合、二重検出をどう防ぎ、いつ終了するか。

これらを決めずにPluginを作ると、正本の二重化または利用者ごとの呼出経路の分岐が残る。したがって、現段階の推奨は保留であり、単一導入単位が必要になった時点で上記を完了条件とする移行Issueへ進む。
