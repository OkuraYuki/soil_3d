# viewtで地中板モデルを表示

2026-11-11、既存の `/home/ohkura/bin/viewt` を使用し、Xデスクトップ `:0` 上で実際に起動・描画を確認した。起動画面はviewt_desktop.png。

解析メッシュin.datから、材料ごとの表面三角形・要素対応を記録するtetra.datを追加生成した。各材料の内部面を除去し、外周の稜線と平面内の辺を区別している。解析入力in.dat・sin.datとソルバーは変更していない。

各モデルにviewt用の3種類の表示状態を保存。赤が入力電極2本、青が出力電極2本、黄色が板。context表示では空気と地中を塗りつぶさず、領域の外枠・地表の境界線を表示する。none条件では地中と同じ物性の仮想板領域を非表示にする。

femプロジェクトのルートで実行：

```bash
# 板と4本の電極を拡大表示
./tools/view_buried_plate.sh

# 全体の立方体領域と地表も外枠で表示
./tools/view_buried_plate.sh conductive h050 context

# 細格子モデル
./tools/view_buried_plate.sh conductive h025 internal

# 板なし／低導電率板
./tools/view_buried_plate.sh none h050 context
./tools/view_buried_plate.sh resistive h050 internal
```

viewtを直接使用する場合：

```bash
cd models/buried_plate_conductive_h050
viewt -l viewt_internal.location
# 全体表示は viewt -l viewt_context.location
```

ウィンドウを移動した直後などに白くなる場合は、左側の「再描画」を押す。viewt既存の描画動作によるもので、表示済みの2画面は再描画を実施して確認した。

端末にDISPLAYがない場合、起動スクリプトは既存ローカルXデスクトップ:0とユーザーのGDM認証ファイルを使用する。既にDISPLAYが設定されていればそれを優先する。

viewt用データの再生成：

```bash
python3 tools/prepare_buried_plate_viewt.py
```

これは6モデルすべてのtetra.dat・viewt用設定を再生成する。先の解析生成スクリプトを再実行してもtetra.datは自動更新しないため、メッシュを変更した場合はこちらも再実行する。
