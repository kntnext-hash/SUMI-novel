# 『顔のない春』30秒PV　鈴と声

KURO KAGI games.　／　2026年12月17日　REVIEW・未公開

冒頭とタイトルで同じ鈴を鳴らす。顔を手がかりにできない澄が、声で透花に気づく瞬間を中心にした予告篇。物語の先を伏せ、台詞は文字で伝える。既存の試遊版の内容や販売設定を変更しない。

| 秒 | 画面 | 台詞と演出 |
| ---: | --- | --- |
| 0–2.8 | 制作ロゴ | 鈴棒を二度振る。鍵の星を起点に波紋と光が広がる |
| 2.8–5.6 | 橋での出会い | 「誰の顔も、見えない。」は今回の広告コピー |
| 5.6–8.4 | 教室、鉛筆に伸びる手 | 「また会ったね」　第1章 |
| 8.4–10.8 | 電線、鳥と最初の青 | 「空が青かった。」　第1章の地の文から後半を抜粋 |
| 10.8–13.6 | 雨の昇降口、朝の廊下 | 「私、今朝、名乗ってない」　第3章 |
| 13.6–16.4 | 肩が触れる列車 | 「知ってる。声でわかった」　第3章。廊下での返事に列車の記憶を重ねた |
| 16.4–19.6 | 飴、髪、耳、手 | 0.8秒ごとに弦と画面を切り替える |
| 19.6–24.4 | 暗転、手袋 | 「わたしは、この子が好きだ。」　第10章の地の文を冬の絵と重ねた |
| 24.4–30 | 花吹雪と作品名 | 鈴の再現と余韻 |

## 使用素材

- 支給された「KURO KAGI games.」の透過PNGをそのまま使用。作品絵はゲームの初周版。文字は本編収録のNoto Serif JPで映像に描画した。元の絵、ロゴ、フォントのバイナリは別途保管。
- ゲーム美術はImageGenを使用。制作と編集に生成AIを使用。花びらの回転と落下、雨、窓の光、鳥と粒子、文字組みはフレームごとに描画。既存PVと旧OPの動画は使っていない。
- 「片耳」の音型を基に本作用に新規編曲。鈴棒・雨音・楽器は音響プログラムで波形から合成。音声台詞、外部の実録音や楽曲は含めていない。詳細は audio/README.md に記載。

## 再生成

このフォルダーで Node.js、Python、NumPy、imageio-ffmpeg、FFmpeg と ffprobe が必要。HARU_GAME はRC5の game フォルダーに指定する。FFPROBE はffprobeの実行ファイルの絶対パス。配布ファイルは専用フォルダーに出力する。

```powershell
npm ci --no-fund --no-audit
$env:BELL_AUDIO = (Resolve-Path 'audio').Path
$env:BELL_OUT = Join-Path $PWD 'exports'
$env:FF = python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"
$env:FFPROBE = (Get-ChildItem '../project/node_modules/@remotion/compositor-*/ffprobe.exe' | Select-Object -First 1).FullName
python -B audio/score.py
node --expose-gc film.cjs picture
python -B master.py
python -B screen.py
```

QA.json に原画、台詞出典、完成映像と軽量版のSHA-256、音量と復号検査結果を収録。映像は1920×1080と1280×720。いずれも横16:9、30fps、AAC 48kHzステレオ。視聴用ファイルは本体と同じAACパケットを収録。
