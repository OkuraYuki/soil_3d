# 未確認・原典不整合

原典: [目次](https://www1.gifu-u.ac.jp/~femlab/know/know/know.htm)。リンク付きデータ・プログラムの各ページおよびleveem詳細版をChromeから閲覧。図だけの情報はその図の文字・配置を検証していない。目次にリンクがない項目は名称のみ確認。実際のプログラムは実行していない。

|対象|未確認事項・差異|
|---|---|
|femeemt改造版|準静電界の物性・初期値・過渡境界・受信回路・出力フォーマット・入出力ID。原典は熱解析のみ|
|ameg3d|独立マニュアル3入力、leveem詳細4入力。第4入力の意味|
|eedge|直接マニュアルなし。詳細溶湯手順で入出力とfinishedを確認、オプションや分岐は未確認|
|maketetra|直接マニュアルなし。-Iと入力175の例のみ（意味不明）、通常版の入力・オプション確認必要|
|mkbound|目次掲載なし。仕様は未確認|
|ined.dat|要素内6辺の順は図依存|
|in.dat|通常2Dフォーマットは原典にも不明|
|pile.dat|複数平面を統合する正確なレコード列は図依存|
|sin.dat/thermo.dat|原典の熱物性s/e説明とRO/CV変数の順・単位、2D「？」項目|
|sina.dat|異なる版のサンプルに項目数差。固定幅や追加フラグ、熱版仕様|
|volt.dat|抵抗単位W表記、NWAVEの参照先sin.datとsina.datの違い、IFVOLT=2別書式|
|move.dat|femnpp 31、femegacy 29、leveem 31。2D積分路の後半詳細なし|
|leveem|最後の入力0と1の異なる例、出力番号の意味|
|maxwell|省略された対話、異なるfaces形式、tfaces変換法|
|chikara|f.dat01/f.dat/f.dat.DBの表記差、sin.dat.B/j0.datの正確な読込条件|
|mkfjw / makef|外積の順序が原典で異なる、実装の符号規約を確認|
|megami|角度単位（megと違う）、coilの引数数、cube/boxの表記差、point/length未実装|
|d.dat,b.dat01,je.dat01,f.dat01,q0.dat,q0.dat01|名前・用途のみ、詳細なレコードやバイナリ構造未確認|
|p.dat,pcheck,pfsur,rh1check,rh2check,rot.dat|書式未確認|
|その他|b0.dat,a.dat,aeg.dat,err.dat,dblnod.dat,t0.dat.nodal/t0.dat.node,fort.17,fort.34,sins.dat,j0.dat,各種ログの書式未確認|
|正常終了|明示メッセージが原典にないツールについて、終了コード・成功文言を断定しない|
|現行環境|SSH側のインストール場所、ビルド版、実行権限、GUI可否、既存ケースのファイル書式未確認|

## 現行版の補足手順
Codexは読み取り専用で既存のrunスクリプト、入力例、実行ログ、Fortran OPEN/READ/WRITE/FORMAT、C/C++引数処理を調査し、確認できた版・根拠を追記する。ソース変更は行わない。原典と現行実装が異なる場合は両者を別記する。

