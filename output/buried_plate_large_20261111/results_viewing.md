# 今回の結果を見る

通常の結果は以下の各フォルダのtempa.dat001。定常解析のため各条件1ファイル。297,528節点の電位[V]がin.datの節点順で保存されている。先頭3列はXYZではなく、各列が順番に節点電位を表す。

- 板なし：output/buried_plate_large_none_L384_g250/tempa.dat001
- 高導電率板：output/buried_plate_large_conductive_L384_g250/tempa.dat001
- 低導電率板：output/buried_plate_large_resistive_L384_g250/tempa.dat001

viewtで地中深さ0.9 mの電位断面を表示：

```bash
./tools/view_buried_plate_large.sh conductive section
./tools/view_buried_plate_large.sh none section
./tools/view_buried_plate_large.sh resistive section
```

viewtの-nは節点スカラー、-bにtempa.dat001を渡している。解析メッシュin.datと材料表面tetra.datはmodels/同名モデル/から読み込む。白くなった場合は「再描画」を押す。色の範囲は0〜1 V。

viewt_potential_section.pngは実際のviewt表示を保存したもの。potential_comparison.pngは3条件のz=−1 m断面と板なしとの差分。comparison.csvの電位差は解析モニターから取得した値で、tempaの丸め済み節点電位を引き算した値より精度が高い。

近傍0.125 mの確認結果は、上記のフォルダ名のg250をg125へ変更した場所にある。L48/L96/L192/L768は領域検討用。通常の比較にはL384を使用する。
