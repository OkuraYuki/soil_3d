#!/usr/bin/env python3
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from buried_plate_plot_style import CASE_LABELS
from matplotlib.patches import Rectangle
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/buried_plate_large_20261111'

def main():
    rows=json.loads((OUT/'comparison.json').read_text())
    def get(side,h,case):return next(r for r in rows if (r['side_m'],r['near_h_m'],r['case'])==(side,h,case))
    fig,axs=plt.subplots(1,2,figsize=(13,6),constrained_layout=True)
    for ax,old in zip(axs,[True,False]):
        d=6 if old else 20;pair=3 if old else 6;half=6 if old else 14
        ax.set(xlim=(-half,half),ylim=(-6,6),aspect='equal',xlabel='x座標 [m]',ylabel='y座標 [m]',title='前回の配置（入力1 V・定常解析）' if old else '拡大した配置（計算領域は一辺384 m）')
        points=[(-2.75,-1.25),(-2.75,1.75),(3.25,-1.25),(3.25,1.75)] if old else [(-10,-3),(-10,3),(10,-3),(10,3)]
        for i,(x,y) in enumerate(points):
            ax.add_patch(Rectangle((x-.25,y-.25),.5,.5,color='red' if i<2 else 'blue'))
        ax.add_patch(Rectangle((-.5,-2),.5,4,color='orange',alpha=.8))
        x0=points[0][0];x1=points[2][0]
        ax.annotate('',xy=(x0,4.7),xytext=(x1,4.7),arrowprops={'arrowstyle':'<->'});ax.text((x0+x1)/2,4.85,str(d)+' m',ha='center')
        ax.annotate('',xy=(x0-.8,points[0][1]),xytext=(x0-.8,points[1][1]),arrowprops={'arrowstyle':'<->'});ax.text(x0-1,points[0][1]+pair/2,str(pair)+' m',ha='right',va='center')
        ax.text(0,-5.3,'電極：断面0.5×0.5 m・地中部分1 m\n板：幅4 m・高さ2.5 m・厚さ0.5 m',ha='center',fontsize=9)
        ax.grid(alpha=.2)
    fig.savefig(str(OUT/'geometry_distances.png'),dpi=160);plt.close(fig)
    lines=['# 距離を広げた地中板モデル（2026-11-11）','',
           '送受信中心間を6 mから20 mへ、各側の電極中心間を3 mから6 mへ広げた。外周の影響を確認し、通常表示・比較用には一辺384 mの計算領域を選んだ。384 mは送受信距離ではなく、外側の人工的な零流束境界を遠ざけるための領域寸法。電極断面、埋設深さ、板寸法、材料物性と1 V定常電圧駆動は前回を維持した。', '',
           '## 寸法','',
           '| 項目 | 前回 | 新モデル |','|---|---:|---:|',
           '| 立方体の計算領域 | 一辺12 m | 一辺384 m（対照48/96/192/768 m） |',
           '| 送信側・受信側の中心間 | 6 m | 20 m |',
           '| 入力2本／出力2本それぞれの中心間 | 3 m | 6 m |',
           '| 電極断面 | 0.5×0.5 m | 同じ |',
           '| 電極の地中部分／地上部分 | 1 m／0.5 m | 同じ |',
           '| 板の幅×高さ×厚さ | 4×2.5×0.5 m | 同じ |',
           '| 板の上端／下端の深さ | 0.5 m／3 m | 同じ |','',
           '新電極中心のXY座標は入力(-10,±3) m、出力(10,±3) m。板の範囲はx=[−0.5,0], y=[−2,2], z=[−3,−0.5] m。地表z=0、上半分は空気・下半分は地中。各電極の正確な範囲と節点はmodel.jsonに保存。寸法は比較検証用の仮設定であり、現場の装置仕様として確定した値ではない。','',
           '## 参考情報','',
           '旧recモデルのobject.datに、電極付近25・中間50・遠方100という細分化の先例を確認した。旧モデルはfactor=1000で、viewtでの隣接電極中心間は0.1 m相当。旧立方体model_50はviewtで一辺0.5 m相当で、今回の20 m配置を直接指定する情報ではない。','',
           '[EPAのElectrical Resistivity](https://www.epa.gov/environmental-geophysics/electrical-resistivity)も、電極配置は対象・深さ・調査目的に応じて選び、大きな間隔では解像度が低下することを説明している。今回の板は拡大せず、離れたときの応答の違いを比較した。','',
           'Google Driveの土壌試験資料も調べたが、確認できた電極間2 cmは小型容器内の試験条件であり、20 m配置の根拠には採用していない。原資料・URL・単位換算上の注意は[distance_references.md](distance_references.md)、ローカル設定の抜粋とハッシュはlocal_reference_evidence.json。','',
           '## 計算量を抑えるメッシュ','',
           '電極・板の近傍は0.25 m、遠方へ向かって段階的に粗くした。隣接格子幅の比は最大2。384 m領域で最大32 m、768 m領域で最大64 mの幅になる。直交する座標列を共有する直方体格子を各6四面体に分割し、接続しない中間節点（hanging node）を作らない。全体形状は立方体だが、不等間隔部の小領域は直方体であり、全セルを立方体にはしていない。','',
           '| 計算領域 | 近傍幅 [m] | 節点数 | 四面体数 | 板なしCLI実行時間 [s] |','|---:|---:|---:|---:|---:|']
    seen=set()
    for r in rows:
        key=(r['side_m'],r['near_h_m'])
        if key in seen:continue
        seen.add(key);rr=get(*key,'none');lines.append('| {} | {} | {:,} | {:,} | {:.2f} |'.format(rr['side_m'],rr['near_h_m'],rr['nodes'],rr['elements'],rr['solver_cli_seconds']))
    uniform_nodes=(int(384/.25)+1)**3;uniform_tets=6*int(384/.25)**3
    mainrow=get(384,.25,'none')
    lines+=['','384 m領域を全域0.25 m幅にすると約{:,}節点・{:,}要素となる。段階的な粗分化では{:,}節点・{:,}要素で、同じ全域一様格子に比べ節点数を約{:.3f}%削減した。実行時間は当環境での1回のCLI実測で、生成・描画時間は含まない。'.format(uniform_nodes,uniform_tets,mainrow['nodes'],mainrow['elements'],100*(1-mainrow['nodes']/uniform_nodes)), '',
            '## 出力電位差の比較','',
            '| 領域 [m] | 近傍幅 [m] | 板なし [mV] | 高導電率板 [mV] | 板なし比 | 低導電率板 [mV] | 板なし比 |',
            '|---:|---:|---:|---:|---:|---:|---:|']
    for side,h in sorted(seen):
        a,b,c=[get(side,h,case) for case in ['none','conductive','resistive']]
        lines.append('| {} | {} | {:.6f} | {:.6f} | {:+.3f}% | {:.6f} | {:+.3f}% |'.format(side,h,a['difference_V']*1000,b['difference_V']*1000,b['change_percent'],c['difference_V']*1000,c['change_percent']))
    lines+=['','領域検討（384 m → 768 m、近傍0.25 m）では出力電位差が次の割合で変化した。']
    for case in ['none','conductive','resistive']:
        a,b=get(384,.25,case),get(768,.25,case)
        lines.append('- {}: {:+.3f}%'.format(case,100*(b['difference_V']/a['difference_V']-1)))
    lines+=['','近傍格子検討（384 m領域、0.25 m → 0.125 m）では次の割合で変化した。']
    for case in ['none','conductive','resistive']:
        a,b=get(384,.25,case),get(384,.125,case)
        lines.append('- {}: {:+.3f}%'.format(case,100*(b['difference_V']/a['difference_V']-1)))
    lines+=['','外周の影響と近傍の離散化誤差は別に評価した。絶対電位差に残る格子依存性は上記のとおりで、メッシュ独立の厳密値とは扱わない。特に低導電率板による小さな変化の検出可能性は、雑音・接触条件も含めた別の検討が必要。通常表示・比較用は軽い0.25 m版、0.125 m版は確認用として保存した。','',
           '地中σ=0.01 S/m、板σ=1または0.0001 S/m、空気σ=1e-12 S/m、電極σ=1000 S/m。比誘電率は地中・板10、空気・電極1。定常なので誘電率は計算結果に寄与しない。出力はy正側−y負側の受信電極内基準節点差。受信電極は固定電位や接地を与えていない。','',
           '## 確認と保存先','',
           '{}条件すべてC++ソルバー収束、電位0〜1 V、材料体積、全体積、正の要素体積、材料範囲を確認。旧Fortranと同じ固定幅読込のチェックも全条件で合格。旧Fortranソルバー自体との結果比較は今回行っていない。'.format(len(rows)), '',
           '各model.jsonに全座標列・材料・電極節点・入力SHA256を保存。受信電極内の最大基準節点偏差は通常384 mモデルで{:.3g} V以下。'.format(max(get(384,.25,c)['receiver_max_deviation_V'] for c in ['none','conductive','resistive'])), '',
           '- 入力：models/buried_plate_large_{none,conductive,resistive}_L384_g250/',
           '- 通常結果：output/同名モデル/（run.log、analysis_summary.txt、tempa.dat001、field.vtk）',
           '- g125は近傍0.125 mの確認モデル。L768は外周確認用。',
           '- field.vtk：ParaView用の直交格子表示。potential_Vが節点電位、material_idが材料ID。FEM解析要素そのものは四面体。',
           '- geometry_distances.png：前回との配置距離比較。mesh_distances.png：全域と近傍の格子。potential_comparison.png：z=−1 m断面。',
           '- 表の電位差はモニター出力から取得。場のファイルと図はtempaの有効数字5桁に従い、微小な差の評価には使わない。','',
           '再実行：','',
           '```bash','python3 tools/run_buried_plate_large.py --extended',
           '# 入力ハッシュと収束を確認して既存結果を再利用する場合',
           'python3 tools/run_buried_plate_large.py --extended --resume',
           'python3 tools/write_buried_plate_large_report.py',
           '# 表示（赤：入力2本、青：出力2本、黄：板）',
           './tools/view_buried_plate_large.sh',
           './tools/view_buried_plate_large.sh conductive context',
           '```','',
           'viewtで移動直後に白くなった場合は左側「再描画」を押す。旧12 mモデル、既存models.dat、ソルバー、既存fem/fem.exeは変更していない。Fortran形式確認ツールは検証対象の全体積を第2引数で指定できるように拡張した（省略時は旧12 mモデルの1728 m³）。']
    (OUT/'report.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':main()
