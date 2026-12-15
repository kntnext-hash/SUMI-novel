# 『顔のない春』PV 音声 45秒版

`mix.wav` は48 kHz、ステレオ、16ビットPCM、2,160,000フレーム。タイムラインの先頭に等倍かつ原音量で配置する。台詞音声は含まない。

## 映像との同期

| 時刻 | 音 |
| --- | --- |
| 0.00〜5.00秒 | 橋の風にベルが重なる。「片耳」の音の間を自転車が左から右へ通り過ぎる。 |
| 5.00〜10.00秒 | 独白の間は音数を減らし、次の曲の一音を逆再生して空の青につなぐ。 |
| 10.00〜25.00秒 | 「電線のあいだ」第9小節。18.16秒から雨が入り、22秒で止む。 |
| 25.00〜32.00秒 | 「もう一度、そっちから」第17小節。手のカットに合わせて27.10秒に花火が鳴る。 |
| 32.00〜37.50秒 | 32.30秒にシャッターが切れる。音楽が最も大きくなる。 |
| 37.50〜45.00秒 | タイトルで短調の響きを挟み、40秒に明るい和音へ戻る。 |

## 使用音源

Windows 1.0 RC3版に収録された9ファイルのみを使用した。原曲の作曲と音源制作はCodex（AI支援による作曲・プログラム合成）。RC3同梱の `game/licenses/ORIGINAL_THEME.md` と `game/licenses/AUDIO_SOURCES.md` に基づく。環境音と効果音の記載はすべてCC0 1.0。

- 風　[Thimras](https://opengameart.org/content/park-ambiences)
- ベル　[13gkopeckak](https://freesound.org/people/13gkopeckak/sounds/378911/)
- 自転車　[beskhu](https://freesound.org/people/beskhu/sounds/276001/)
- 雨　[YouMightLikeThis](https://freesound.org/people/YouMightLikeThis/sounds/787953/)
- 花火　[Rudmer_Rotteveel](https://freesound.org/people/Rudmer_Rotteveel/sounds/336010/)
- シャッター　[themightyglider](https://opengameart.org/content/camera)

## 再生成と検査

このフォルダで `python mix.py` を実行すると、`mix.wav` と `mix.json` を再生成する。別の場所から実行するときはRC3の `game` ディレクトリのパスを第1引数に指定できる。隣接する `build_manifest.json` と使用音源のSHA-256を照合する。使用環境はWindows、Python 3.14.7、NumPy 2.5.5、imageio-ffmpeg 0.8.1、FFmpeg 9.0.2。08室の `python_lib` を優先して読み込む。

最終WAVの統合ラウドネスは−16.0 LUFS、トゥルーピークは−1.95 dBTP、ラウドネスレンジは8.7 LU。FFmpegのloudnormで測定した。モノラル化による実効値の差は−0.37 dB。タイムライン、入力ファイルのSHA-256、区間ごとの実効値は `mix.json` に収録した。16 kHzモノラルに変換した音声を全編試聴した。実機でのステレオ試聴と映像への圧縮後の検査は対象外。

WAV SHA-256 `41d8feb38b68e57fe715625dbeedc66d3443de45fb57a7e510efd9deaae9c7a7`
