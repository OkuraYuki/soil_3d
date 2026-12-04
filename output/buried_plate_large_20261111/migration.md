# 地中板モデルの作業場所変更と再解析

作成日：2026-11-11（日本時間）。今回の作業場所を `/home/ohkura/system-c` から **`/home/ohkura/test_c+/fem`** へ変更した。以後の入力・解析・集計・表示は本プロジェクト内で行う。元の場所のファイルは過去の作業控えとして残し、削除していない。

## 移した内容

- 初期12 m領域の6条件と、送受信中心間20 m・電極間6 mの拡大領域の21条件。計27モデルのin.dat、材料、固定電極、解析条件、モニター、model.json、viewt用表面と設定。
- 各モデルの電位ファイル・場データ・図・CSV・報告書。比較用の領域48/96/192/384/768 mと近傍格子0.25/0.125 mの条件を保持。
- モデル生成、Fortran形式読込確認、集計・図作成、viewt起動のツール。移動元の実行ファイルは流用せず、本プロジェクトのsrc/からビルドした。

移動先の既存ソルバー本体electrostatic_analyzer.cppは今回使用したソースと一致した。main.cppの既存差はバッチCSVの保存先がoutput/以下になる構成変更。既存のsrc/、通常モデル、config/models.datや従来のユーザー変更は保持している。27条件は専用の名前で追加し、既存モデルを上書きしていない。

## 再解析と確認

本プロジェクトの構成でビルドし、全27条件を通常のCLIで再実行した。

```bash
g++ -O2 -std=c++17 src/main.cpp src/electrostatic_analyzer.cpp -o bin/fem
./bin/fem buried_plate_large_conductive_L384_g250
```

- 全27条件で線形ソルバーが収束。
- 全27条件のtempa.dat001のSHA256が移動元と一致。保存された全節点電位が同じであることを確認。
- 全27条件で受信電位差と電極内電位偏差のモニター値が移動元と一致。
- 全27条件で独立したFortran固定幅読込、節点参照、正の要素体積、全体積、材料範囲、固定電極の確認に合格。
- 図を移動先の規則に合わせ日本語・単位付きで再生成し、配置図・格子図・電位比較図を画像として確認した。
- viewtは移動先のmodels/とoutput/のtempa.dat001を参照して起動した。

詳細の証拠はmigration/origin.json、migration/rerun_checks.json、migration/fortran_checks.log、migration/viewer.jsonに保存。各モデルの再実行ログはoutput/モデル名/run.log。comparison.csvのCLI実行時間は移動先での実測へ更新し、生成を省略した再実行ではgeneration_and_run_secondsを未計測としている。

## 現在の結果

通常用はL384_g250。入力はmodels/以下、結果は次の各フォルダのtempa.dat001。

| 条件 | 結果フォルダ | 出力電位差 |
|---|---|---:|
| 板なし | output/buried_plate_large_none_L384_g250/ | 1.515812 mV |
| 高導電率板 | output/buried_plate_large_conductive_L384_g250/ | 1.439399 mV |
| 低導電率板 | output/buried_plate_large_resistive_L384_g250/ | 1.521339 mV |

通常用は近傍0.25 m・遠方最大32 mで297,528節点。格子依存性が絶対電圧で約5%残ること、384 m→768 mの領域変更では約0.13%の変化であることも元の検証結果と同じ。

[解析条件・全比較表](report.md)、[結果の見方](results_viewing.md)、[共通の報告書一覧](../../reports/README.md)を参照。

## この場所での実行方法

```bash
cd /home/ohkura/test_c+/fem

# 通常モデルの解析
./bin/fem buried_plate_large_conductive_L384_g250

# 保存済みの電位分布をviewtで表示（深さ0.9 m）
./tools/view_buried_plate_large.sh conductive section

# 全21条件を生成して解析し直す
python3 tools/run_buried_plate_large.py --extended
python3 tools/write_buried_plate_large_report.py
```

実行ツールのルートは自身の配置から決まり、`src/`からビルドする。形状表示はinternal、計算領域の表示はcontext、電位断面はsection。表示が白くなった場合はviewt左側の「再描画」を押す。

初期12 mモデルの報告と図は過去の検証履歴として保存した。拡大モデルの日本語図はgeometry_distances.png、mesh_distances.png、potential_comparison.png。既存の報告書一覧には、初期・拡大・移動確認の報告と関連手順を追加した。
