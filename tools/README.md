# 補助ツール

通常の解析はルートの[README](../README.md)に従ってください。
ここには過去の電源OFF調査・回路解析の補助ツールがあります。
PythonツールはPython 3を使用し、数値集計にはNumPy、グラフ生成にはMatplotlibが必要です。
個々のスクリプト先頭のimportと出力先も確認してください。

- `run_poweroff_suite.py`：保存済みの9条件を新しい出力先で再計算。
  `python3 tools/run_poweroff_suite.py /absolute/path/to/new-results`
  （g++と `output/poweroff_20261026/cases.json` が必要）
- `check_poweroff_cli.py`：`bin/fem`のCLIを検証し、過去の調査フォルダの検証JSONを更新。
- `analyze_poweroff.py`、`audit_poweroff.py`、`write_poweroff_report.py`：
  過去の調査結果の集計・監査・レポート再生成。
- `analyze_circuit_examples.py`：保存済み回路解析結果の比較・集計。
- `diagnose_extrusion.py`、`locate_poweroff_extrema.py`、
  `summarize_operator_probe.py`：円柱メッシュ・極値・演算子の調査。
- C++ / Fortranファイル：上記調査の専用プローブ。
  Fortran比較の一部は外部の参照実装が必要です。

スクリプトはプロジェクトルートを自分の配置から解決しますが、
保存済みモデル・過去の出力や専用バイナリを前提とするものがあります。
既存の調査結果を更新するツールを通常解析の手順として実行する必要はありません。

## 報告書の日本語グラフを再生成

```bash
python3 tools/localize_report_graphs.py
```

NumPy、Matplotlib、Noto Sans CJK JPフォントが必要です。保存済みCSV・電位データから、報告書の図と同じ解析フォルダの補足図をPNG・SVG形式で生成します。FEM解析、数値集計、報告書本文は更新しません。過去の解析スクリプトで図を作り直した場合も、最後にこのコマンドで日本語の図へ更新してください。

## 地中板モデル（2026-11-11）

このリポジトリで作成・解析・表示するためのツールです。既存の解析ソースを`src/`からビルドします。

```bash
# 通常の結果：一辺384 m、送受信中心間20 m、電極間6 m
./bin/fem buried_plate_large_conductive_L384_g250
./tools/view_buried_plate_large.sh conductive section
# 領域・近傍格子の21条件を生成して解析
python3 tools/run_buried_plate_large.py --extended
python3 tools/write_buried_plate_large_report.py
# 初期12 mモデルの6条件
python3 tools/run_buried_plate_study.py --refine
```

`prepare_buried_plate_viewt.py`は解析メッシュからviewt用の表面・表示設定を生成します。
`view_buried_plate_large.sh`は形状表示internal、領域表示context、電位断面sectionに対応します。
図は`buried_plate_plot_style.py`に従って日本語で生成します。
詳しい条件と結果は[地中板モデルの報告書](../output/buried_plate_large_20261111/report.md)、移動・再計算の確認は[作業場所変更の記録](../output/buried_plate_large_20261111/migration.md)を参照してください。

## 板の位置・材質による応答比較（2026-11-11）

```bash
python3 tools/study_buried_plate_effects.py
python3 tools/report_buried_plate_effects.py
```

位置7条件と導電率の段階比較を、位置ごとの同一メッシュの板なしと対にして解析します。
変化が大きかった位置では格子を細かくして再検証します。`--resume`で実行ファイルと入力ハッシュを検査した完了結果を再利用できます。
定常解析なので材質の比較対象は導電率です。報告書は[板の位置・導電率の影響](../output/buried_plate_effects_20261111/report.md)。
