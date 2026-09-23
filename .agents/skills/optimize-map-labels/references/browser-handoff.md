# Browser handoff


If the user explicitly wants the demonstrated browser workflow rather than local analysis, use Computer Use or a browser automation skill:

1. Open ChatGPT in the browser.
2. Start a new chat or focus the existing composer.
3. Attach the map PDF/image and coordinate CSV/table.
4. Paste a prompt like:

```text
添付の地図の地点ラベルと座標表をもとに、地点ラベルの新規配置座標を作成してください。
条件:
1. 基本のラベルは点の近くに、引き出し線なしで配置する。
2. 混み合う地点だけ引き出し線ありで配置する。
3. 引き出し線やラベルは、可能なら海側・余白側に向かう方向を優先する。
4. 目視確認時に、地点ラベルと点の対応が明確に分かるようにする。
5. 元の点座標は変更せず、新しいラベル座標、引き出し線の有無、配置理由を表で返す。
```

Before sending, verify that all intended files are visible in the composer and the prompt still contains the placement constraints. Do not include unrelated chat history, personal data, or file names from prior sessions.
