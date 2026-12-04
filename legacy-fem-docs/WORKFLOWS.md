# 解析ワークフロー

以下は原典から確認した依存関係を整理したもので、現行実行ファイルの動作検証は未実施。具体的な入力値はユーザーのモデルから決定する。

## 2D磁界
```mermaid
flowchart TD
 O[object.dat] --> M[meg または mesh2d]
 M --> D[in.dat / sin.dat / g.dat]
 D --> F[femnpp]
 A[d3] --> F
 F --> R[d.dat / out]
 R --> V[lookgc または review]
```
原典: [meg](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/meg.html)、[mesh2d](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/mesh2d.html)、[femnpp](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/femnpp.html)。
1. 形状・材料・境界を定義、分割を保存。
2. 形状、材料、外形の件数整合確認。d3に必要IDを登録。
3. femnppの確認画面でファイル一覧照合、解析条件を入力。
4. 出力ログとd.datを確認。必要に応じ可視化。
過渡は femegacy、複素磁界は femjwf など別ソルバであり入力体系を混用しない。

## 3D積み上げ
```mermaid
flowchart TD
 O[object.dat] --> M[meg 3D]
 M --> I[in2d.dat]
 M --> S[sin2d.dat]
 I --> A[ameg3d]
 P[pile.dat] --> A
 I --> E[eedge]
 P --> E
 S --> B[bound.dat作成]
 B --> E
 A --> D[in.dat]
 E --> C[sin.dat]
 D --> T[maketetra]
 C --> T
 T --> V[tetra.dat / viewt]
 D --> F[対応するソルバ]
 C --> F
 X[sina.dat] --> F
```
原典: [溶湯詳細版](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/leveem-new.html)、[ameg3d](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/ameg3d.html)。
1. megの3D保存でin2d.dat,sin2d.dat,g.dat。境界側面の節点番号はlookgcで調べる。
2. pile.datの高さ面数とbound.datの層数を整合。材料範囲を確認。
3. ameg3dでin.dat、eedgeでsin.dat。各版でプロンプトを照合し、in.datの要素向き、座標、材料範囲を確認。
4. maketetra→tetra.dat、viewtで形状を確認（解析前にも可能）。
5. mksinaまたは確認済条件ファイルを準備し、目的に合うソルバを選ぶ。辺要素入力の作成・再利用方法は版別に要確認。

## 直接3Dメッシュ
object3d.dat→megami→in.dat/sin.dat/ined.dat/megami.LB（積分面指定時faces系）→適切な3Dソルバ。patch3Dはmegami.LBの固定部メッシュを使う別工程。原典 [megami](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/megami.html)、[patch3D](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/patch3D.html)。

## 熱解析
[旧femeemt](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/femeemt.html) の入力を準備。熱物性のthermo.datはsin.dat系書式だが磁界用物性値で代用しない。任意の放射境界は maxwell.dat→maxwell→faces.dat→tfaces.dat、発熱分布はq0.dat。d3の例（ファイルIDに基づく構成例で実行未検証）:
```
07out
15in.dat
24sina.dat
50thermo.dat
```
存在時自動読込のファイルをチェックして古いケースの入力が混入しないようにする。結果tempa.dat01→viewt -n -b tempa.dat01。
鉄損・渦電流損を組み合わせる旧手順: femegacy fort.81/83→feloss2d.dat/jeloss2d.dat→mvfeloss/mvjeloss→別々にq0.dat1/2へ保存→sumq0→q0.dat→femeemt。原典 [programs](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/programs.html)。

## 磁界・電磁力・溶湯（原典の一例）
[詳細手順](https://www1.gifu-u.ac.jp/~femlab/know/know/manual/leveem-new.html)
3D作成→mksina→denryuu（sin.dat.J）→femeemj（b.dat01）→makej0（j0.dat）→makesinb→eemjwf（磁界確認、省略可）→move.datとsina.dat.Lを用意→leveem→viewt。
オートファイル:
```text
# dj（この見出し行は実ファイルに書かない）
01in2d.dat
07out.J
15in.dat
24sina.dat
25sin.dat.J

# db
01in2d.dat
07out.B
15in.dat
24sina.dat
25sin.dat.B

# dl
07out
15in.dat
24sina.dat.L
25sin.dat.B
31move.dat
32p.dat
33pcheck
34rh1check
36rh2check
37pfsur
```
各ファイルは別々に作り、コメントと余分な空白行は含めず末尾改行。sina.dat.Lは反復数を別指定。leveem結果の形状in.datXXに結果b.datXX+1等が対応する原典例あり。例 viewt -c -i in.dat05 -b b.dat06、leviewt -k -a 10 -b b.dat%02d（版依存）。
電磁力のみは磁束/電流データを得てからchikara/makef/mkfjw。積分面はmaxwell、渦電流損はeddyloss。
## 自律実行のチェックポイント（追加運用ルール）
|段階|合格条件|失敗時|
|---|---|---|
|環境|対象コマンドが存在、版と作業ディレクトリ、GUI必要性を確認|実体不明なら調査|
|入力|必要ファイルすべて存在、同じケース、単位・固定幅・件数・ID整合|入力修正はコピーのみ|
|実行|プロンプト一致、標準出力・エラーを保存、終了コード確認|未知の質問を推測して入力しない|
|出力|期待ファイルが新規作成され、正しい種類・サイズ・件数|古いファイルを成功判定に使わない|
|収束|期待ステップ完了、ソルバ別の収束情報、非有限値なし|収束不明なら成功扱いしない|
|物理|境界値・材料・解のスケール・可視化確認、必要なら理論比較|計算実装とモデル設定を区別|
実行ログには実行日時、カレントディレクトリ、コマンド実体、引数、入力プロンプトと応答、入力ファイル識別情報、標準出力/エラー、終了コード、出力一覧、判定根拠を記録。

