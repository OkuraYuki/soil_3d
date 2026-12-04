# コマンド仕様

各節のリンクは原典。記載のないオプション、プロンプト、終了文字列は未確認。以下の例の数字はモデル依存であり既定値ではない。

## メッシュ・前処理
### [meg](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/meg.html)
- `meg` は object.dat、`meg filename` は指定ファイルを読み込む。GUI: Initial Mesh → Divide/Auto Division → Save。3-D Piling を選ぶと積み上げ用。Quit単独では解析ファイルが生成されない。
- GUI自動分割条件は step / nelem / nedge / nnode の指定値以上、length は最大辺長以下。選択条件のいずれかを満たせば停止。ログ読み込みで再現可能。
- v0.25のCLI: `-c` 自動分割・保存（ログ生成なし）、`-stXXXX` ステップ、`-elXXXX` 要素数、`-edXXXX` 辺数、`-noXXXX` 節点数、`-lnXXXX` 最大辺長、`-2D` 既定、`-3D` 立体積み上げ用、`-on1/-on0` 節点番号最適化、`-setXXXXX` 5桁真偽値（初期偏平除去、手動偏平除去、見えない外形使用、浮動節点使用、point接続、既定00001）、`-log:SSS` ログファイル指定（-cと使用、名前省略可）、`-hu` 更新履歴。
- 原典例: `meg -c -st1000 -3D`、`meg -c -el10000 -no0 -set00101 object.dat.p1`。
- 3D保存では in2d.dat, sin2d.dat, g.dat。旧版では in.dat/sin.dat を改名する記述あり。出力確認必須。
- エラー: syntax error と行番号、asin/acos DOMAIN error（NaN）、交差する多角形の Fatal Error。
### [ameg3d](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/ameg3d.html)
入力 in2d.dat、pile.dat → 出力 in.dat。起動 `ameg3d`、対話順序は節点並替え（1 xy、2 モータ用）、入力型（1節点、2辺）、出力型（1節点、2辺）。例 1,2,2。別版では4番目の入力もある（下記）。終了文言は溶湯手順で確認。
### [eedge / maketetra / mkbound](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/leveem-new.html)
|コマンド|入力|出力|原典の確認方法|
|---|---|---|---|
| eedge | bound.dat, in2d.dat, pile.dat | sin.dat | finished |
| maketetra -I | in.dat（-Iはバイナリ読込）, sin.dat | tetra.dat | 正常終了です。 |
| mkbound | 未確認 | 未確認 | 個別資料なし |
溶湯手順の maketetra -I に続く入力は175。意味未確認、流用禁止。同手順の ameg3d は1,2,2,2を入力し「無事、プログラムが終了しました。」が成功。第4入力の意味は未確認。
### [megami](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/megami.html)
`megami [オプション] [入力ファイル]`、既定 object3d.dat、-h ヘルプ。X Window。初期分割作成→自動分割（1回または反復）→保存。step, nelem, nedge, nnode 条件のOR、length は未実装と記載。出力 in.dat, sin.dat, ined.dat, megami.LB。積分面指定時 faces.dat, faces.dat.node。初期停止時は形状・面順を調べる。細分割停止時はfine倍率急変を確認。材料定数未指定やbound/face/integral分割記述に注意。
### [mesh2d v2.0](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/mesh2d.html)
`mesh2d [入力ファイル] [オプション]`、既定 object.dat、-e 辺形式、-nr リナンバリングなし、-f 二分割図。GUI: OK→初期メッシュ→Set Step→Repeat Fine→Quit(Save)。出力 in.dat,g.dat,sin.dat,move.dat（path省略時なし）。中間 initmesh.dat,meshlog1,meshlog2。二分割図は object.dat と final.dat を用意、通常実行後 mesh2d -f → in.final。初期節点数不一致・潰れ要素はエラー。
### [patch3D](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/patch3D.html)
megamiで固定部を分割し megami.LB を読み込んで可動部メッシュを結合。CLI引数、対話、出力名未確認。

## ソルバ
### [femnpp / femnpp2](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/femnpp.html)
二次元磁界。入力 ID15 in.dat,25 sin.dat,30 g.dat,任意 move.dat, bh.dat（33は原典に疑問符）。出力16 d.dat,07 out。
実行例（各行Enter）:
```text
femnpp
99
d3
k
0 -1 1 0
0 0 0
```
99=オートファイル、k=確認。確認画面のN=否、M=追加。
IFIN=0新規、n=fort.17 のnステップ継続。NAXI=-1 xy、0 円筒軸対称。IFILE>=1 d.dat、>1 要素Bをfort.26にも出力、-1 d.dat先頭にin.dat。NJUMP=1 in.datをoutへ、0非出力。ILS/ILE両方非零の区間でgradφ・渦電流密度をoutへ、ILEのin.datをfort.55へ。IWRT=n以後のBをoutへ。例では ITERATION と ERRSUM の表示後プロンプトに復帰。
### [programs.html](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/programs.html)
|プログラム|用途|入力 (ID)|出力|
|---|---|---|---|
| eemjwf | 3D辺要素 jω | 15 in.dat,23 volt.dat,24 sina.dat,25 sin.dat,30 g.dat | 07 out,je.dat01（複素ベクトル）,q0.dat01（要素スカラ）,b.dat01（溶湯手順） |
| femeem | 3D磁界 | 15 in.dat,24 sina.dat,25 sin.dat,30 g.dat | 07 out |
| femegacy | 2D過渡 | 25 sin.dat,15 in.dat,30 g.dat,29 move.dat,20 rot.dat,IFIN指定時fort.17,存在時fort.34 | 07 out,in.dat.XXXX,g.dat.XXXX,d.dat.XXXX,fort.77,80,81,82,83 |
| femjwf / femjwf2 | 複素磁界 | 15 in.dat,16 d.dat,25 sin.dat,30 g.dat | lookgc -cで結果確認 |
femeem: Naname errorは境界が閉じていない。division by 0 を無視とする古い記述は現行運用では採用せず判定保留。
femegacy 実行時入力の順序: OPEN FILE CODE、IFIN（0全ゼロ、1 fort.17）、NAXI（-1?）、IFILE（1?）、NJUMP（0?）、ILS/ILE（定常時0）、IWRT（100?）。疑問符付きは未確定。
femjwf: d3未使用時d.datダミー必要。対話例 1 0 1 1 0（NKAI,NAXI,ILOSS,IFILE,NJUMP。NAXI=0 y軸対称）、0 0 0、1、1、1（出力選択）。最初のオートファイル入力は同ページに記載なし。
### [femeemt](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/femeemt.html)
原典の三次元熱解析。ID15 in.dat,24 sina.dat,50 thermo.dat。存在時に自動読込: tfaces.dat（熱放射）,q0.dat（発熱）,dblnod.dat（第2積分面/二重節点）,t0.dat.nodal（初期温度）。出力07 out,tempa.dat01（節点スカラ）。コマンド引数、対話順、正式終了文言は未確認。
エラー: unit50 thermo.dat のEOF（ファイル有無・内容を確認）、NTFCE > MTFCE（積分面配列上限）、t0.dat.node残存の問題（原典ではnodalとnodeが混在。原本削除せず作業コピーで調査）。温度が-273未満、極端な高温は境界・発熱材料を確認。
### [leveem](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/leveem.html)
15 in.dat,25 sin.dat,24 sina.dat,31 move.dat → 07 out,b.dat01,in.dat01（fort.51～）,f.dat01（fort.101～）,32 p.dat,33 pcheck,34 rh1check,36 rh2check,37 pfsur（後5種の意味未確認）。入力例: 99,d3,k,0（ined.dat不使用）。別の詳細版では最後1。プロンプト確認必須。

## 条件生成・追加ツール
### [mksina](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/programs.html#mksina)
出力 sina.dat。対話順（1入力/行の原典例）:
1 電源（電流0/電圧1,2）、2 a.datXX、3 aeg.datXX、4 b0.datXX、5 err.datXX（出力1/なし0）、6 移動、7 収束窓を閉じる、8 nodal収束条件、9 DT変更（各1/0）、10 NSTEP、11 NWAVE（0DC/1sin/2exp/3free）、12 DT、13 周波数、14 線形0/非線形1、15 A0、16 DDMIN、17 DDCUT%、18 継続計算1/0、19 b出力間隔、20 je出力間隔。非線形や追加条件の分岐未確認。詳細溶湯例の終了: NORMAL END !!
### [溶湯解析詳細版](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/leveem-new.html)
|ツール|用途・依存|確認済操作|
|---|---|---|
|denryuu|電流入口/出口指定→sin.dat.J|GUI 材質情報→電流値設定→入口出口→パス＆データ作成→終了。入口出口の詳細未確認|
|femeemj|sin.dat.J→b.dat01|例99,dj,k,1,1。終盤の出力形式 0=12.4E,1=24.16E,2=12.4E binary,3=24.16E binary。二つの1の完全な意味未確認|
|makej0|b.dat01→j0.dat|各材料についてコイル1、その他0の例。正常終了です。|
|makesinb|磁界用sin.dat.B作成|同じ材料選択例。正常終了です。|
|eemjwf|sin.dat.B→b.dat01,je.dat01|例99,db,k,1,1|
|leveem|sin.dat.B等→f.datXX,b.datXX,in.datXX,je.datXX|例99,dl,k,1|
詳細は WORKFLOWS.md。
## 積分・力・損失
### [maxwell](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/maxwell.html)
maxwell.dat,in.dat,in2d.dat → faces.dat（要素平均）または faces.dat.node（節点平均）。`maxwell` 対話の平均選択0=要素、1=節点。他の入力は省略され未確認。
### [chikara v1.11](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/chikara.html)
J×B。入力 in2d.dat,in.dat,sin.dat,b.dat01、電流分布解析時は sin.dat.B と j0.dat を用いる記述。出力 f.dat01/f.dat.DB（オプション一覧では f.dat と表記）。-2,-i,-s,-b,-f 各ファイル名変更、-I in.dat.IB、-B/-D b.dat01.DBとf.dat.DB、-h。
例 `chikara -I -D -s sin.dat.B`。力ファイルなし→確認任意値、存在時1再使用/0再生成。対象0力/1トルク。トルクのみ支点xyz、軸方向xyzを追加。次に材料番号、2D要素開始終了、層開始終了。継続1、それ以外終了。各層と合計（NまたはN m）表示後「正常終了です。」。
### [eddyloss v4.0](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/eddyloss.html)
`eddyloss` 引数なし。in.dat,je.dat01,sins.dat,eddyloss.ini → eddyloss_out.txt。材料ごとに |Je|²/(2σ)。原典では非公開。
### [その他](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/programs.html)
|コマンド|入力|出力|
|---|---|---|
|makef|b.dat01,je.dat01|f.dat01（J×B）, viewt -b f.dat01|
|mkfjw|15 in.dat,26 b.dat01,27 je.dat01|28 f.dat01（原典はB×jEと表記）|
|mvfeloss|in2d.los（megのin.dat）,feloss2d.dat（fort.81）,in.dat,thermo.dat（eedgeのsin.dat）|q0.dat|
|mvjeloss|in2d.los,jeloss2d.dat（fort.83）,in.dat,thermo.dat|q0.dat|
|sumq0|in.dat,q0.dat1,q0.dat2|q0.dat|
引数・標準入力・成功文字列未確認。原典の符号規約や名前の違いを補正しない。
## 表示
### [viewt v0.21.3](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/viewt.html)
最低限 in.dat,tetra.dat。結果 b.dat01 または tempa.dat01。例 `viewt`、`viewt -n -b tempa.dat01`。オプション: -p 描画データ（tetra/hexa/tri）、-i 形状、-f faces、-b 結果の名前変更、-I in.dat.IB、-B/-F b.dat01.FB、-D b.dat01.DB、-c 複素、-n 節点、-e 要素スカラ、-a N 1..N、-a M-N範囲、-z 最大拡大率、-l 設定ファイル、-L location.dat、-h。fort.45はPostScript。GUIで表示できることを確認。
### 現行の viewt 1.04 を Windows に表示する

このリポジトリでは、Linux 側の `/home/ohkura/bin/viewt` を Windows の MobaXterm に X11 転送して動作を確認した（2026-11-30）。

1. Windows で MobaXterm を起動し、**Session → SSH** で Linux PC に接続する。**Advanced SSH settings → X11-Forwarding** を有効にする。
2. MobaXterm の接続タブで `printenv DISPLAY` を実行し、`localhost:10.0` のような値を確認する。番号は接続ごとに変わる。空欄なら転送が成立していない。通常の地中板モデル起動スクリプトは、環境によってはこのとき Linux 側の画面 `:0` に表示する。
3. 同じ接続タブで、リポジトリのルートから次を実行する。表示中は接続タブを開いたままにする。

```bash
./tools/viewt_japanese.sh conductive section
```

[日本語表示用スクリプト](../tools/viewt_japanese.sh) は、Linux 側の Noto Sans Mono CJK JP を Xft 経由で使う。Linux 側に `cc`、`pkg-config`、Xft・X11 の開発ファイル、上記フォント、`ja_JP.UTF-8` ロケールが必要。動作確認では、メインメニュー、ステータス欄、表示設定ダイアログの日本語が読めた。一部の数値は欄の右端で切れて表示される。

#### 連続結果や任意の断面設定を日本語で表示する

通常の `viewt` でボタンやメニューが文字化けする場合は、ケースのディレクトリで日本語表示用スクリプトを使って開き直す。`--` 以降は ViewT の引数として渡る。日本語の描画には Linux 側のフォントを使うため、Windows の X サーバーに日本語フォントを追加する必要はない。

リポジトリのルートから、地中板ケースの32フレームを表示する例。

```bash
root="$PWD"
cd "$root/output/buried_plate_distance_pulse_20261130/cases/d20_w12_dt0.5_t16_conductive"
"$root/tools/viewt_japanese.sh" -- -a 1-32 -b tempa.dat%03d -n &
```

同じケースで比較図の「高導電率板あり・14.0 ns」を表示する場合は、深さ0.9 mと色尺度を保存した設定も渡す。

```bash
"$root/tools/viewt_japanese.sh" -- -n -b tempa.dat028 -l ../../viewt_reversal/after.location &
```

- 描画領域が白い場合は、左側の **再描画** を押す。
- 上の例は高導電率の地中板モデルを、深さ 0.9 m の XY 断面、電位 0〜1 V で開く。板の高さ中央を見るには、右下の切断位置を `-1.75` m に変更する。板周辺の電位変化を見たい場合は、色尺度の最小値を `0.46` V、最大値を `0.54` V に設定して再描画する。この範囲外は色尺度の端の色になる。
- 同じ表示を再現するには、`-l` で読み込む `.location` に断面位置（`CutValue`）、拡大率（`Scale`）、色尺度（`MinFlux` / `MaxFlux`）を保存する。既存設定を基にする場合は別名で保存する。

### [review](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/review.html)
2D表示。-i in.dat、-s sin.dat、-g g.dat、-d d.dat、-P lp1、-v vector.dat、-f review.dat の名前変更、-e 辺形式、-r step読み込み、-D倍精度、-c複素、-x非軸対称、-v Bベクトル読込、-R印刷ファイル保持、-h。積み上げ用表示時は in.dat/sin.datが同居しない作業コピーを用いる。古いd.dat,fort.7,fort.17が表示異常の原因。原本削除禁止。
### [lookgc](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/lookgc.html)
節点pick upで座標をコンソール表示。リソース不足で起動不能になることあり。溶湯詳細版の例 `lookgc -iin2d.dat -ssin2d.dat -e`、femjwfは `lookgc -c`、femegacyは -i/-g/-d または -v（ファイルを指定）。全オプション未確認。

