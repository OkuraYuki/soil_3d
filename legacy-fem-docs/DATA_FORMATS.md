# データ仕様

固定幅の書式がある場合は明記する。原典に書式がない場合、空白区切りやバイナリABIを勝手に仮定しない。各節の原典リンク参照。

## オートファイル
[femnpp d3](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/femnpp.html#d3): 行頭2桁の論理ファイル番号、直後にファイル名（間に空白なし）。最後も改行。例:
```
07out
15in.dat
16d.dat
25sin.dat
30g.dat
```
IDはソルバ別に確認。29/31 move.dat、20 rot.dat/resist.dat、30 g.dat/BH関連、33 bh.dat/pcheck は用途やプログラムによって異なる。01 in2d.dat（溶湯例）、17 aeg.dat（継続）、21 wave.dat、22 time.dat、23 volt.dat、24 sina.dat、25 sin.dat、26 b.dat01/27 je.dat01/28 f.dat01（mkfjw）、41 in.final/42 faces.dat/43 move3d.dat、50 thermo.dat。leveem旧例の7outと詳細版07outの差に注意。

## 形状入力
### [object.dat (meg)](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/meg.html#object.dat)
変数は英字開始・英数字続き、最大256文字、浮動小数。四則演算、代入、括弧、整数/小数/指数表記、sqrt、sin/cos/tan（度）、asin/acos/atan（2引数、結果は度）。for(i=start,end,step){...}、C/C++コメント。factor=1000既定（座標÷factorでm）、thick=厚み[m]（factor非依存）。bound=形状、fig[材料番号]=形状。後勝ち。2D磁界の鉄は1～3、磁石は4以降、コイル・空気の順。3D積み上げ平面は材質指定不要。
|形状|構文|
|---|---|
|線|line {x1,y1,x2,y2[,x3,y3,...]}|
|矩形|box {x1,y1,x2,y2}|
|多角形|poly {x1,y1,x2,y2,x3,y3[, ...]}|
|曲線多角形|arcpoly {x1,y1,r1,n1,x2,y2,r2,n2,...}|
|円|circle {x,y,r,[a,]n}|
|扇|circle {x,y,r,n,a1,a2}|
|環|donut {x,y,r1,r2,n,[n2]}|
|環片|donut {x,y,r1,r2,n,[n2],a1,a2}|
角度は右が0度、反時計回り。円はn角形、扇のnは弧の辺数、a1<a2。環片は原記載0≤a1<a2≤359（更新履歴で360対応）。poly交差不可、arcpolyは4の倍数の引数、左回りで正半径は凸。r1内、r2外。
mat[id]={1,1,0} 空気/アルミ/コイル、{Mx,My,-1}磁石、{μx,μy,σ}鉄。coil={id,j}（A/m²）。fine[倍率]=材料番号またはbox/circle/donut範囲、-1は分割しない。point=point{x,y}、line{n,x1,y1,...}、poly{n,x1,y1,...}、circle{x,y,r,n[,a1,a2]}。nは配置節点数、polyは閉じる。path[id]=形状は原典積分路例。
### [object3d.dat (megami)](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/megami.html#s4)
四則演算・変数・for・Cコメント・sqrt/sin/cos/tan/asin/acos/atan（原典はラジアンと記載、megの度と異なる）。factor=1000既定。p[id]={x,y,z}で座標登録。fig[材質]=box{始点xyz,終点xyz} または {{面1の頂点順},{面2の頂点順},...}。凸分割、外から見て反時計回り、交差禁止、大形状から記述、後勝ち。bound/integral/face は面集合で一括記述、boundではbox不可。integralは内から見て時計回り。fine[倍率]=材料番号またはbox、既定1.0。mat[id]={μx,μy,μz,σ}、磁石{Mx,My,Mz,-1}、空気{1,1,1,0}。coil電流指定は本文2引数とサンプル4引数（xyz）の差あり、電圧指定未実装。point=point{x,y,z}は節点追加未実装。
### [mesh2d object.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/mesh2d.html)
megとは別文法: fig 材料番号=形状、mat 材料番号={νx,νy,σ}、path 積分路番号=line{...}、fine 倍率=材料番号/box。factor既定1000、bound省略なら自然境界、mat省略は空気、path省略時move.datなし。box/rect/circle/donut/line、変数は英字16文字以内、sin/cos/tan/sqrt、for。全体凸、交差禁止、後勝ち。

## メッシュ
### [in2d.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/in2d.dat.html)
ヘッダ順: 節点数下4桁(I4),要素数下4桁(I4),形状面番号(I4),0(I4),factor(E10.4),節点数上2桁(I4),要素数上2桁(I4)。後2項省略可、全項34バイト、区切り余分な空白なし。factor1000=mm,100=cm,1=m。
三角形の節点番号3個/要素。節点数<10000ならI4を18個/行、以上ならI6を12個/行（各72バイト）。座標はX,Y各24桁指数表記（精度不詳）、1節点/48バイト。
### [in.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/in.dat.html)
3D Fortran: ヘッダ4I8,E16.3（節点数,要素数,ダミー2,単位）。四面体節点番号4個/要素、8I8/行。座標XYZは3E24.12/節点。節点1→2,1→3,1→4の三重積が正の順序。2D通常形式は原典に「？」。in2d.datと同一視しない。
### [pile.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/pile.dat.html)
通常: 使用面数1、仮想面数0、高さ面数N（層数+1）、各面0 1 0 高さ。底面0、上向き正。例:
```
1
0
4
0 1 0 0.0
0 1 0 10.0
0 1 0 20.0
0 1 0 30.0
```
複数平面はNPAGEを指定し全平面で節点数・要素数・接続順を一致させる。座標のみ相違。各面の第二項がPAGE番号。統合in2d.datの具体レコードは原典図参照（未確認）。斜め積み上げは仮想面数>0、各仮想面の仮想節点数DとXY×D、三角領域数Eと節点番号3×E、高さ面数N、各面の積み上げタイプ・PAGE・仮想面番号・高さ（仮想面使用時D個）。仮想面なしでは定義省略、番号0。
### [ined.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/ined.dat.html)
ヘッダ 辺数,要素数,節点数（各I8）,factor(E16.5)。次に辺番号順の端点2個（小さい節点番号先、I8×8/行）、最後に要素ごと辺6本（I8×6）。辺順は原典図とin.datに依存、図の詳細未確認。
### [tetra.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/tetra.dat.html)
先頭 Nmat,Nelmsin,Nnod,Nelm,nply,nhed,ngrp。材料ごと id,nelmsin,Nelm,nply,nhed,ngrp。要素範囲 Nelmsin行（開始,終了,材料）。ポリゴンnply行（反時計回りの節点3,外形線フラグ3）。High Edge nhed行（n[0],n[1]）、grp ngrp行（開始,終了）。各ブロック材料順。固定幅とnhed詳細未確認。
### [megami.LB](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/megami.LB.html)
バイナリ: int節点数→各節点 long番号,double×3（factor除算済）,int属性（0仮想四面体、1内部、2面、3辺、4頂点）,long言語処理ID（外部0）。int辺数→各辺 long番号,long×2節点,int属性（0swap可、1不可、2一時不可）。int要素数→各要素 long×4節点,long×6辺,long×4隣接要素（外0）,long形状ID,long×4面ID。ABI・エンディアン未確認。

## 材料／境界／解析条件
### [bound.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/bound.dat.html)
順序:
1. Z層数、境界面数F。側面F-2行（2D節点開始、途中、終了）。
2. 側面固定1/自然0をF-2個、下面/上面の各フラグ。
3. 固定面の設定タイプ・値（側面例4 0、上下面例0 0）、ダミー0 0。
4. 2D形状数M、各形状の要素開始/終了（sin2d.dat参照）。
5. 各形状の材料区間数Ni、層開始/終了/材料番号×Ni。
6. コイル2D形状数Eと要素範囲、コイル数Gと形状番号/層開始/層終了/0×G、電流密度（A/m²）/方向x→y/方向x→z×G。熱解析では発熱量W/m³、電圧入力時第1項はコイル番号。
7. 材料数Nと定数×N。磁界: μx,μy,μz,σ、磁石: Bx,By,Bz,-1、普通コイル1,1,1,0。熱: Kx,Ky,Kz,s,e（原典の名称・単位とfemeemt変数が不整合、現行実装を確認）。
### [sin.dat / thermo.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/sin.dat.html)
2D順: 境界数,材料区間数,最大材料番号,不明2,3相フラグ → 境界節点開始/終了/ポテンシャル → 材料要素範囲/番号 → 材料 μx,μy,σ → 不明,収束係数,周波数,ICCG判定値,α,DDCUT → コイル数,スリット,電圧,計算法,収束窓,ICONV → コイル要素範囲/電流密度 → 材料ごと渦電流フラグ/スリットID/不明（通常1,0,0、スリット2,ID,0）→ ステップ数,上限,時間幅,不明。原典では行内不足項目は0と記載。静解析で電流がある場合は周波数非零。
3D順: NTBLK,NTMBLK,NTMATE,NPT2,NLV（固定節点数F,材料ブロック数,材料数N,節点数P,高さ面数L）→ F行 ISET1,ISET2,ITBTP,TVAL → NTMBLK行 ITSEM1,ITSEM2,ITMATE → N行 KX,KY,KZ,RO,CV（熱解析変数）→ NQT → IQT,QT×3 をNQT行。タイプ0下面、1高さ方向固定（同節点番号指定）、4磁界固定タイプ。固定温度の例ではタイプ1、同節点、温度を記述。熱物性のs/e順や単位は原コード確認が必要。
### [sina.dat femeem v4.3](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/sina.dat.html)
|レコード|順序・意味|
|---|---|
|1|IFVOLT（0電流、1電圧、2断面差）、IFADAT（nステップ/0なし）、IFAEG（同）、IFB0（1出力）、IFERR（1出力）、IFMOVE（0なし/1二分割/2ROTROT3D）、IFWOFF（0窓表示/1非表示）|
|2|NSTEP,NWAVE(0DC/1sin/2exp/3free),IFCONV（1 ICONV考慮）,IFTIME（1変更）,IFCONT（1継続）,IFBDAT,IFJE（nステップ、0常時出力）|
|3|DT(sec),TIME0(sec)|
|4|FREQ(Hz)|
|5|NNMAT（線形0）,MITE（0なら15）,IFMAG（0理想/1着磁線形/2非線形/3着磁器出力）|
|6 条件付き|材料番号、BHファイル番号-30の組×NNMAT（12I4）。d3へ31～を登録|
|7|BERR,BERR2(T)|
|8|A0収束係数|
|9|DDMIN,DDCUT(%)（初期指定割合では収束扱いしない）|
IFVOLT→23 volt.dat、NWAVE=3→21 wave.dat、IFTIME=1→22 time.dat、IFCONT=1→17 aeg.dat、TIME0指定。原典の表示例には余分な整数があり、版別の実際のFORMATを要確認。
### [volt.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/volt.dat.html)
ID23、IFVOLT=1。先頭 NVOLT,IFVR（0通常/1可変抵抗）。各コイル4行: V0,VTHT（Δt法=電圧最大値Vと位相deg、jω法=実部と虚部）、R0,L0（抵抗とΔt法H/jω法ωL）、NC（巻数）、SC(m²),VPULSE（0正弦、非零方形波比、NWAVE=1）。軸方向1/nモデルの指定電圧は1/n。原典R0単位表記Wは要確認。
### [wave.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/wave.dat.html) / [resist.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/resist.dat.html)
ID21/20、各条件 NWAVE=3 / IFVR=1。先頭NTIME（変更数+1）,DISCONT(0連続/1不連続)。NTIME行 TIME(sec),COEF1（初期値に対する比）,COEF2（不連続時）。不連続点の実装・補間は未確認。
### [time.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/time.dat.html)
ID22, IFTIME=1。NTIME,END-TIME(sec)→ NTIME行 CHANGE-TIME,NEW-DT(sec)。変更時刻を越えると新DT、初期はsina.datのDT。終了時間を越えると終了、NSTEP無効・反復上限99999（旧版）。
### [*.bh / *.tk / *.ts](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/bh.html)
B-H,T-K,T-σ同書式。I4サンプル数N,I4 Xが0.1倍数の点数K,A20コメント。該当データ位置(1始まり) I4×K。N行 X,Y各E12。原典サンプルの数値説明には不一致あり。

## 積分面・移動
### [maxwell.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/maxwell.dat.html)
立体数A、要素番号開始/終了×A、高さ面開始/終了、磁束平均法0上下2要素/1上下6要素。各立体について除外側面数B、側面節点開始/途中/終了×B、上面2+下面1（0～3）。末尾改行必須。複数立体時の高さ面レコード詳細未確認。
### [faces.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/faces.dat.html)
面数I7、各面6I7（節点3,固定2,隣接要素2）。全三角面の節点回り順統一。別の旧形式は [files.html](https://www1.gifu-u.ac.jp/~femlab/know/know/files.html#faces.dat) で例のみ。
### [faces.dat.node](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/faces.dat.node.html)
面数I7、面ごと3行: 第1行節点3,第1節点に属する要素数の負値,要素番号列。第2/3行は各節点に属する要素数負値と要素番号列（I7）。インデントは原典例を参照。
### [move.dat](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/move.dat.html)
溶湯用: 層数,形状数,表面張力フラグ→ 溶湯開始/終層→ 扇数A→ 1扇要素数E→ 各扇E要素番号（表面要素先）、表面節点2,0,0 → 密度kg/m³,加速係数→ 経線節点数K→ (A+1)経線それぞれK節点→ 領域開始/終層/角度→ 表面張力。角度昇順、2D番号、空気2層以上。詳細版は整数6桁・一部指数12桁、余分な空白行なし、末尾改行。二次元積分路用の詳細は原典も不明。
### [move3d.dat v4.27](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/move3d.dat.html)
ID43, in.final(41),faces.dat(42)必要。順序: IFTRQ,IFINDT,NSPRNG,IFCOG,NKYOKU,NCHPER → X-AXIS,Z-AXIS,WEIGHT → FDX,FDY,FDZ → MASS,SPRING-CONSTANT,INIT-FORCE → 追加ばね RATE,SPRING-CONSTANT,INIT-FORCE → DIST-MIN,DIST-MAX → DISTANCE,VELOCITY,HANE-COEF → NENSEI-COEF → STATIC-FRIC,DYNAMIC-FRIC,HOSEI → MOTOR1,2,3 → CHPER,CHRATE×NCHPER。
IFTRQ=0並進、1/2/3回転軸指定。IFINDT出力間隔（0なら1）。NSPRNG=ばね数（0なら1）、RATE 0～1昇順。負数の場合力の点列（N+1点、最後RATE=1、通常第2力0）。IFCOG=1コギング/2同期/3速度トルク、NCHPER=0なら刻み変更行省略。WEIGHTは対称モデル倍率（負数で逆向き）、FD成分は力方向。並進はkg,N/m,N,m,m/s、回転は慣性モーメント,Nm/rad,Nm,rad,rad/s。MOTOR1=コギング角または電気刻み、MOTOR2負荷、3初期電気角。CHPER rpmと倍率。HOSEI 0～1。条件による行有無や軸座標の詳細は原典参照。

## 後処理／出力
[files.html](https://www1.gifu-u.ac.jp/~femlab/know/know/files.html)
|ファイル|確認事項|
|---|---|
|g.dat|ID30、総線数、節点番号ペアの列|
|fort.79|電流密度→各コイルu,v,w相電流。特定プログラム専用らしい（未確定）|
|tfaces.dat|faces.datから作成。面ブロック数→ブロックごと面数,放射係数,外気温度→面データ。面行の全仕様未確認|
|q0.dat|要素発熱量、詳細レコード未確認|
|tempa.dat01|節点番号順の温度（原典+1PE12.4、tampaと誤記箇所あり）|
|b.dat01|三次元磁束ベクトル（詳細版femeemjでは電流分布結果にも同名使用）|
|je.dat01|渦電流密度ベクトル、eemjwf出力|
|f.dat01|力密度ベクトル。leveem形状解析のforce出力も同名|
|d.dat|2D磁気ベクトルポテンシャル|
|p.dat,pcheck,pfsur,rh1check,rh2check,rot.dat|名称/IDのみ、詳細未確認|
[eddyloss.ini](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/eddyloss.html): in=in.dat,je=je.dat01,sins=sins.dat、各ケース zai=材料番号、sigma=導電率（繰り返し可能）。//コメント例。
[out](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/out.html): テキスト。プログラム名/版、開始日時、最大・実際節点要素辺数、NSTEP/DT/FREQ、反復数/ALPHA、ICCG収束判定、各処理時間等。例では ICCG CONVERGENCE OK !、IN POST PROCESS、TOTAL PROCESS TIME が確認材料。電流は実部/虚部、絶対値、位相deg。全プログラム共通の成功文言ではない。

