# 『顔のない春』45秒PV　KURO KAGI games. 制作ロゴ版

前版の映像・プロジェクトを保ったまま、最後の作品紹介画面に提供ロゴを表示した版。ロゴは元の1672×941透過PNGのまま幅368pxで配置。40.5秒から約0.93秒で表示し、45秒の終わりまで残す。作品名の位置と対応環境の余白を調整した。

## 再生成

素材はローカル保管。08室に前版の `pv_rc3`、`project/public/rc3`、Noto Serif JPと、提供PNGをそのまま複製した `project/public/kuro_kagi_games.png` が必要。前版の `project/src/SpringPV.tsx` と同じRemotion環境を使う。出力と音声の検証にはPythonとimageio-ffmpeg、既存のffprobeを使う。

08室を起点にPowerShellで実行する。

```powershell
New-Item -ItemType Directory -Force -Path pv_kurokagi/qa
Set-Location project
npx.cmd remotion render src/kurokagi-index.tsx KuroKagiPV ../pv_kurokagi/qa/tail.mp4 --codec=h264 --crf=16 --jpeg-quality=95 --pixel-format=yuv420p --color-space=bt709 --concurrency=4 --muted --frames=1128-1349
Set-Location ..
python pv_kurokagi/finish.py
```

## 検査

- タイトルの開始は37.5秒。37.6秒のキーフレームから末尾222フレームのみを描き直し、元の先頭1128フレームを再圧縮せず連結。元の45秒分のAACをそのまま使用した。
- 元版の先頭映像1128パケットと全音声2111パケットはデータのSHA-256、提示時刻、デコード時刻とフラグが一致。新しい終盤は222パケットのデータを照合。完成版は全フレームをデコードし、タイムスタンプと音量を検査した。
- 提供PNG、前版と完成版のSHA-256、映像・音声の仕様は `qa.json` に記載。終盤15コマを縮小一覧で、43.5秒の画面は1920×1080で目視した。今回は再試聴していない。
- 動画、サムネイル、クレジット、検査記録をローカルの `builds/spring-pv-45s-kurokagi/` に出力した。
