# 『顔のない春』作品紹介PV　45秒版

Windows 1.0-rc.3用の横型PV。状態はREVIEW。プレイ録画、音声付きの台詞、価格や発売日の表示は含まない。映像とサムネイルはローカルに保管し、公開先への送信は行わない。

| 時間 | 画面・音響 |
| --- | --- |
| 0.00〜5.07秒 | 白黒の橋を自転車が通り過ぎる音。縦書きの「おはよう」へ |
| 5.07〜10.00秒 | 教室に「わたしには、誰の顔も見えない。」と重ねる。PV用の要約 |
| 10.00〜18.20秒 | 電線の間に青が差し、弁当、川へと進む |
| 18.20〜27.10秒 | 雨の傘、飴細工、列車。「じゃ、もう一駅だけ」 |
| 27.10〜32.30秒 | 花火の音。浴衣の二人が触れた指を中心に、肌色がにじむ |
| 32.30〜37.50秒 | シャッターとともに髪と画面の中の髪へ栗色が広がる |
| 37.50〜45.00秒 | 橋に春の色が戻る。作品名・副題・ジャンル・対応環境・章数・結末数を表示 |

## 素材と再生成

編集は `project/src/SpringPV.tsx`。Studioで `SpringPV` を選ぶ。別稿の影響を避けてレンダリングできる独立したエントリーも用意した。

- `sources.json` にRC3のCG13点、第3稿のモーション4点、フォント、音声マスターの入力と出力のSHA-256を記録。07室の音源を使用した音声編集は `audio/README.md` を参照。
- CGは本編のwebpと同一。手の色づきはPVの合成時だけ中心をぼかしたマスクを重ね、離れた手の着色と手首で急に色が途切れる箇所を抑えた。本編データは変更していない。
- 橋・傘・列車は08室の既存Seedance映像を使用。橋はモノクロ版とカラー版を別々に使用した。元の台帳は `v3/asset_manifest.json`。既存生成素材の契約は今回再審査していない。
- 「おはよう」、電線、列車、指、恋心のテキストはRC3の第1・4・5・10章から抜粋。透花の目鼻や結末を映さない。
- ローカル入力にRC3のgameフォルダと隣のbuild_manifest.json、08室の `v3/asset_manifest.json` と `project/public/v3` の映像、Noto Serif JPが必要。未公開の素材とMP4はソース管理外。

08室からPowerShellで実行する。Node.jsと既存のRemotion 4.0.545環境、Pythonのnumpy・Pillow・imageio-ffmpegを使用。

```powershell
$game = (Resolve-Path '../../../release_work/rc3/game').Path
python pv_rc3/audio/mix.py $game
python pv_rc3/prepare.py $game
Set-Location project
npx.cmd remotion render src/spring-index.tsx SpringPV ../pv_rc3/qa/visual.mp4 --codec=h264 --crf=16 --jpeg-quality=95 --pixel-format=yuv420p --color-space=bt709 --concurrency=5 --muted
Set-Location ..
python pv_rc3/finish.py
```

`finish.py` は音声をAACに変換して合成し、完成MP4を先頭から末尾までデコードする。尺、音声・映像の開始点、フレーム数、黒画面や静止の検出、圧縮後の音量、ハッシュは `qa.json` に記録する。目視用18コマは `qa/timeline.jpg`、試聴用の16kHzモノラル音声は `qa/listen.wav`、43.5秒のタイトル画面は `cover.png`。
