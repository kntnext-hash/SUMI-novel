# 『顔のない春』 Windows 1.0-rc.3 素材・表示確認

2026年12月15日　REVIEW

審査対象は rc3_freeze.json の496件と同梱ランタイム。外部の販売ページ、宣伝動画、未採用の素材を含まない。配布についての判断資料であり、個別契約や法的権利を証明する文書ではない。

| 区分 | 確認結果と配布物 |
| --- | --- |
| 物語・人物設定 | 本企画のシナリオ・設定・ユーザー提供の参照画像を使用。著作者間の契約書や権利譲渡証明書について独立した確認はしていない。 |
| 背景・立ち絵・CG・UI | 旧背景53点、電車、新規2背景、CG57種、立ち絵原画44点と補修、和紙・アイコンを制作記録、納品台帳、生成物の照合で点検。来歴の根拠と精度は art/REVIEW.md、art/source_trace.json、art/verified_art_records.json を参照。キャッシュとの類似度やメタデータは参考情報。OpenAI利用規約の「Content」は入力素材の権利を利用者に求め、適用法の範囲で出力を利用者に帰属させる。出力の独自性・著作物性・第三者権利の非侵害までは保証しない。ゲーム内に生成AIの使用を明記。 |
| OP | 20秒のうち冒頭約6秒は本作用の橋の絵をBytePlus ModelArk API経由でSeedanceに入力した映像。残りは教室と空の原画。02室の bridge_task.json、制作状況.md、WebM_納品検証.md を参照。動画モデル特約5.3とサービス別規約により、生成結果は適用法・サービス条件の範囲で使用。入力素材、地域、契約、表示に関する制約が残る。個別のアカウント契約・特約は未確認。 |
| フォント | Noto Serif CJK JP のフォントファイルと著作権表示・OFL 1.1全文を同梱。単体販売をせず、同梱ファイルは改変なし。OPの游明朝は映像内でビットマップ描画、フォントファイルの再配布なし。 |
| 音楽・合成音 | 音楽7曲と通知・チャイム・着信は作品用に合成。外部の楽曲・サンプルライブラリ不使用。曲名・制作者・制作方式を ORIGINAL_THEME.md と CREDITS.txt に収録。 |
| 外部録音 | 14の公開配布ページでCC0表示を照合。Freesound 8件、OpenGameArt 5件、BigSoundBank 1件。OpenGameArtの一部は配布元の検索インデックスで確認。加工、提供者、リンクを AUDIO_SOURCES.md、CINEMA_SOUND_TIMELINE.json に収録。風の会話除去、自転車の共鳴緩和も記載。CC0は商用利用・加工が可能。録音者の権利保有や人物・商標等の別の権利を確認する制度ではない。 |
| エンジン | Ren’Py 8.5.3 と依存ソフトのライセンス全文を renpy/LICENSE.txt に保持。READMEと作品情報にライセンス導線を設置。ランタイムや関連ライブラリに独自の再配布制限を加えていない。 |

## 照合した公開条件

- [OpenAI 利用規約](https://openai.com/policies/terms-of-use/)
- [BytePlus サービス別規約](https://docs.byteplus.com/en/docs/legal/docs-service-specific-terms?lang=en) ／ [動画生成モデル特約](https://docs.byteplus.com/en/docs/ModelArk/Specific_Terms_for_the_BytePlus_Video_Generation_Model_Services)
- [SIL Open Font License](https://openfontlicense.org/open-font-license-official-text/) ／ [Microsoftのフォント利用FAQ](https://learn.microsoft.com/ja-jp/typography/fonts/font-faq)
- [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) ／ [Ren’Py と依存ライブラリ](https://www.renpy.org/doc/html/license.html)

## 販売判断に残る範囲

今回確認した標準条件と制作記録の範囲で、同梱素材の商用利用を一律に禁止する条件は見つからなかった。販売先固有のAI利用申告、ストア審査、個別契約の照合、入力参照画の独立した権利証明、法務判断は範囲外。
