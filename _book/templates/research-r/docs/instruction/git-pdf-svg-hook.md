# PDFとSVGを併記する場合のpre-commit hook

このテンプレートには、同じ基底名のPDFとSVGを併記する作図プロジェクト向けのhookが含まれます。
該当するプロジェクトでは、プロジェクト開始時またはテンプレート導入時に有効化します。
PDFとSVGを同名で併記しない場合は導入しません。

テンプレートのコピー自体は `.git/hooks/` を変更しません。
既存hookと `core.hooksPath` を確認したうえで、次の導入手順を実行します。

## 動作

commit時に、stage済みPDFと同じ基底名のSVGを探します。

- SVGにもstage済み差分がある場合、PDFをstageしたままにする。
- 対応するSVGが存在または追跡されている一方、SVGにstage済み差分がない場合、PDFだけをstageから外す。
- 対応するSVGが存在せず追跡もされていない場合、単独PDFとみなして変更しない。
- PDFまたはSVGの作業ツリー上の変更は削除しない。

この処理は、SVGに表現上の差分がないのにPDF metadataなどの差だけがcommitへ入る状況を減らします。
PDFとSVGの視覚的同一性を検証するhookではありません。

## 導入

プロジェクトルートで次を実行します。

```sh
./scripts/install-pdf-svg-hook.sh
```

導入スクリプトは既存のpre-commit hookを上書きしません。
既存hookがある場合は、内容を確認してから利用者が統合してください。
`core.hooksPath`が設定されている場合も、誤った場所へ導入しないよう停止します。
その場合は既存のhook管理方法へ処理を統合してください。

図の保存仕様もpre-commitで検査する場合は、既存hookの処理へ次のコマンドを追加します。

```sh
Rscript scripts/check-figure-output.R --staged
```

このcheckerは`ggsave()`やgraphic deviceの直接呼び出しを検出する別の処理です。
PDFをstageから外す付属hookの動作は変更せず、checkerの導入も自動化しません。

導入後は一時的な同名PDFとSVGをstageし、次の三条件を確認します。

1. PDFとSVGの両方に差分があれば両方が残る。
2. PDFだけに差分があればPDFがstageから外れる。
3. SVGを持たない単独PDFはstageされたままになる。

## 無効化

このテンプレートのhookだけが導入されていることを確認してから、`.git/hooks/pre-commit`を削除します。
既存hookへ統合した場合は、PDFとSVGを扱う節だけを取り除きます。

`git commit --no-verify`による回避は、ユーザーが対象commitと理由を明示した場合に限ります。
