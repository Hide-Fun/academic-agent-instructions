# 可視化実装ガイドライン

この文書は、最終図のproject-local実装規則を扱います。
図の選択と保存経路は`../visualization.md`、論文内での役割は`scientific-paper-figure-table-design.md`、配色は`color-selection-guidelines.md`を優先してください。
一般的なgeom、scale、guide、themeのAPIは[ggplot2公式reference](https://ggplot2.tidyverse.org/reference/)を正本とします。

## パネル図の合成

直接比較する図とパネルでは、軸範囲と変換、因子順、カテゴリラベル、色、凡例、facet、注釈を揃えます。
異なるscaleや順序が必要なら、違いと理由をコードから確認可能にします。

複数の`ggplot`を結合するときは、既存projectと競合しなければ`patchwork`を使います。

- 完成した合成を名前付きobjectへ代入する。
- 複雑な`|`と`/`は括弧でグループ化する。
- 列数、相対幅、相対高さ、guide集約、パネルタグを明示する。
- `guides = "collect"`はscaleと凡例の意味が一致する場合だけ使う。
- 集約後の凡例、軸、タグ、余白を掲載実寸で確認する。

layoutとguide集約のAPIは[patchwork公式guide](https://patchwork.data-imaginist.com/articles/guides/layout.html)を参照します。

## theme、文字、カテゴリ

- 既存の`scripts/theme.R`があれば共通themeから始め、図固有の上書きを局所化する。
- 複数図で使う色、表示名、因子順は設定表またはnamed vectorで一元管理する。
- 技術的IDと読者向け表示名を分け、本文と関連図で同じ名称を使う。
- theme文字はptで管理する。文字geomでは対応する場合に`size.unit = "pt"`を明示し、既定値がthemeへ追従すると仮定しない。
- 学名や強調markupを使う場合は、対象projectが採用する`marquee`等の既存helperを優先し、実出力でitalicとboldを確認する。
- 階層軸や階層凡例は、既存依存がある場合だけ`legendry`等を使い、階層keyと表示labelの対応を設定表で管理する。

## scale、注釈、探索図

- 変換、limits、breaks、labels、`na.value`を明示する。
- 比較を歪める軸切り詰めや変換を黙って使わない。
- 注釈は主要比較、閾値、参照線、重要な例外に限定する。
- 探索図と最終図は出力名またはdirectoryで区別し、下流用途のない診断図を最終成果物へ混ぜない。

図種固有の集計、分母、seed、軸、intersection、系統樹label、保存処理はここへ複製せず、`../../visualization/README.md`から対応するSkillを選びます。

## 保存と確認

保存処理は`$save-publication-figure`またはproject-localの`scripts/figure-output.R`へ委ねます。
この文書ではhelperのAPIや寸法例を重複して定義しません。

- 完成object、背景色、全体寸法、単位、出力先を明示したか。
- 軸、順序、色、表示名が関連図で一致するか。
- パネル構成と凡例集約をコードから再現できるか。
- 掲載実寸のPDFとSVGで文字、線、markup、余白を確認したか。
- 手作業の修正なしで同じ入力から再生成できるか。
