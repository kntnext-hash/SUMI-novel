# 『顔のない春』 UI原稿　Windows RC5

30点。SVG原稿の合計は16,201バイト、配布用透過PNGの合計は49,932バイト。サイズは圧縮前の各ファイルのバイト数。ゲームはPNGのみを読み込み、文字はRen’Pyで描画する。ロゴと本編画像は集計対象外。

原稿は svg/ の各フォルダーに格納。同じ名前の game/ui/ 配下のPNGが実装用。XMLの構文、viewBoxとPNG縦横比、透過部分、参照IDと重複、外部画像等の埋め込みの有無を確認した。ink/picked の実験用コピーで臙脂から青への色変更を描画し、出力の変化を確認した。表示・操作の確認は別途Windowsで実施。

| 原稿 | PNG寸法 (px) | SVG (バイト) | PNG (バイト) |
| --- | ---: | ---: | ---: |
| ink/back | 44 × 36 | 160 | 600 |
| ink/bough_ash | 276 × 152 | 4,189 | 10,647 |
| ink/bough_wine | 276 × 152 | 4,189 | 10,959 |
| ink/box | 36 × 36 | 164 | 439 |
| ink/checked | 36 × 36 | 206 | 614 |
| ink/knob | 36 × 36 | 225 | 912 |
| ink/leaf_ash | 396 × 58 | 329 | 2,244 |
| ink/leaf_wine | 396 × 58 | 329 | 2,293 |
| ink/petals | 48 × 48 | 185 | 925 |
| ink/picked | 36 × 36 | 193 | 916 |
| ink/radio | 36 × 36 | 147 | 767 |
| ink/sprig | 70 × 54 | 231 | 1,436 |
| ink/water_ash | 356 × 32 | 326 | 1,761 |
| ink/water_wine | 356 × 32 | 326 | 1,823 |
| album/book | 80 × 62 | 308 | 1,743 |
| album/bookmark | 50 × 74 | 199 | 580 |
| album/lock | 52 × 60 | 301 | 1,003 |
| read/auto | 32 × 32 | 222 | 862 |
| read/back | 32 × 32 | 209 | 474 |
| read/book | 32 × 32 | 263 | 544 |
| read/choice | 300 × 110 | 651 | 1,785 |
| read/choice_on | 300 × 110 | 651 | 1,690 |
| read/load | 32 × 32 | 234 | 499 |
| read/page | 320 × 140 | 633 | 1,776 |
| read/point | 32 × 32 | 144 | 399 |
| read/prefs | 32 × 32 | 272 | 404 |
| read/qload | 32 × 32 | 242 | 553 |
| read/qsave | 32 × 32 | 237 | 501 |
| read/save | 32 × 32 | 229 | 436 |
| read/skip | 32 × 32 | 207 | 347 |
