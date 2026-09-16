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

## commitの完了確認

このhookは、PDFのメタデータだけが変わった場合と、PDFだけの文字・フォント・ページなどが実質的に変わった場合を区別しません。どちらもSVGにstage済み差分がなければPDFをstageから外します。他のstage済みファイルが残れば、そのファイルだけでcommitが成功します。

commitの直前と直後を照合し、終了codeだけで成果物の共有を判断しないでください。

1. 直前の`git diff --cached --name-only`と`git diff --cached`で、意図した対象と変更を確認する。
2. commit後に`git show --stat --oneline HEAD`、`git show --format= --name-only HEAD`、`git status --short --untracked-files=all`を確認し、記録対象に含まれたか・作業ツリーに残ったかを照合する。部分stageやhookによる書換えがある場合はファイル名だけでなく差分・内容も比較する。
3. PDFが除外されていれば、PDFの新しい内容は未commitであると報告する。メタデータ差分と確認できた場合も、commit済みとは表現しない。実質的な変更または判定不能なら残作業として明記し、対応するSVGと保存条件を確認する。

PDFを通すためだけに無関係なSVG変更を作らず、無条件の再stage、強制追加、hook回避を行いません。元のPDFと作業ツリー上の成果物を保護し、hookの変更が必要なら別途判断します。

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
