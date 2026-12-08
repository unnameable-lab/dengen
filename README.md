# 日本の発電所マップ（全電源）

地図の澱シリーズ「参」。水力・原子力・火力（石炭・ガス・石油）・地熱・風力（陸上・洋上）・大規模太陽光・バイオマス／廃棄物の発電所を一枚の地図に重ね、出力順に並べ替えられる一覧を付けたもの。

公開ページ: https://unnameable-lab.github.io/dengen/

## データ
`data/plants.json` は1行1発電所の配列: `[電源, 内訳, 名前, 事業者, 緯度, 経度, 出力MW, 備考, 出典コード]`
出典コード: O=OpenStreetMap / G=Global Power Plant Database / K・M=国土数値情報ほか（水力） / J=日本原子力産業協会 / H=公表資料から手入力

## 出典とライセンス
- 位置・名称: © OpenStreetMap contributors（ODbL）
- 火力・地熱・太陽光の補完: World Resources Institute, Global Power Plant Database（2021年版、CC BY 4.0）
- 水力: 同シリーズ [suiryoku](https://github.com/unnameable-lab/suiryoku)（国土数値情報 発電施設データ〈非商用〉ほか）
- 原子力: 日本原子力産業協会「日本の原子力発電炉」（2026-11-09時点）をもとに集約
- 洋上風力: 国土交通省・秋田県・事業者の公表資料から手入力（位置は概略）
- 都道府県境界: 国土数値情報（行政区域）を簡略化

名前のない発電所（主にOSMの風車群・太陽光の敷地・小さな水力、654か所）は、最も近い町丁目（Geolonia 住所データ）から「〇〇市〇〇付近の風力発電所」のような仮の名前を付け、備考にその旨を書いています（`scripts/name_fill.py`）。

火力・バイオマスは小規模・自家発電に欠けがあり、廃止済みが残っている可能性があります。陸上風力はOSMの風車を1.5km以内でまとめたもの、太陽光は出力10MW以上（記載なしは敷地10ha以上、0.6MW/haで推定）。

## 再生成
`scripts/ext_all.py`・`scripts/ext_gen.py` で地方別のOSM pbfから発電所と風車・太陽光の敷地を抜き出し、`scripts/all_build.py` で結合（パスは作成環境のものです）。

ページのコードは MIT License。データはそれぞれの出典のライセンスに従います。
