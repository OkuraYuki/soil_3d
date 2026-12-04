#!/usr/bin/env python3
"""位置・導電率の比較を、日本語図と検証付き報告にまとめる。"""
from pathlib import Path
import json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from buried_plate_plot_style import FONT
from study_buried_plate_effects import POSITIONS,ROOT,OUT
SHORT={'center':'中央\n上端0.5 m','near_tx':'送信側寄り\nx移動−6 m','near_rx':'受信側寄り\nx移動＋6 m','side_minus':'横移動\ny−4 m','side_plus':'横移動\ny＋4 m','depth2':'中央・深い\n上端2 m','depth5':'中央・深い\n上端5 m'}

def main():
    rows=json.loads((OUT/'results.json').read_text())
    def get(pos,s,h=.25,side=384):return next(r for r in rows if (r['position'],r['sigma_S_m'],r['h_m'],r['side_m'])==(pos,s,h,side))
    coarse=[r for r in rows if r['h_m']==.25 and r['side_m']==384]
    ref=get('center',.01)
    # 位置ごとの基準に対する相対変化。棒の色とハッチを併用。
    fig,ax=plt.subplots(figsize=(12,6),constrained_layout=True);x=np.arange(len(POSITIONS))
    for off,s,label,color,hatch in [(-.18,1e-4,'低導電率板：地中の1/100','#0072B2','//'),(.18,1.,'高導電率板：地中の100倍','#D55E00','\\')]:
        vals=[get(p,s)['change_percent'] for p in POSITIONS]
        bars=ax.bar(x+off,vals,.34,label=label,color=color,hatch=hatch,edgecolor='#444444',linewidth=.5)
        for b,val in zip(bars,vals):ax.annotate('{:+.2f}%'.format(val),(b.get_x()+b.get_width()/2,val),xytext=(0,4 if val>=0 else -5),textcoords='offset points',ha='center',va='bottom' if val>=0 else 'top',fontsize=9)
    ax.axhline(0,color='black',linewidth=.8);ax.set_xticks(x);ax.set_xticklabels([SHORT[p] for p in POSITIONS]);ax.set(ylabel='同じ位置・格子の板なしに対する電位差の変化 [%]',xlabel='板の位置（幅4 m・高さ2.5 m・厚さ0.5 mは共通）',title='地中板の位置による受信電位差の変化\n送受信中心間20 m・入力1 V・定常解析・近傍格子0.25 m')
    ax.margins(y=.25);ax.legend();ax.grid(axis='y',alpha=.25);fig.savefig(str(OUT/'position_effects.png'),dpi=160);plt.close(fig)
    # 出力電位差そのものをx・y・z方向別に表示。
    fig,axs=plt.subplots(1,3,figsize=(15,5),sharey=True,constrained_layout=True)
    groups=[(['near_tx','center','near_rx'],[-6,0,6],'x方向移動量 [m]','x方向：送信側 ← 中央 → 受信側'),
            (['side_minus','center','side_plus'],[-4,0,4],'y方向移動量 [m]','y方向：横方向の移動'),
            (['depth5','depth2','center'],[-5,-2,-.5],'板の上端のz座標 [m]（地表 z=0）','z方向：深い位置 ← → 浅い位置')]
    for ax,(positions,coords,xlabel,title) in zip(axs,groups):
        for sigma,label,style,color in [(1e-4,'低導電率板：0.0001 S/m','o-','#0072B2'),(1.,'高導電率板：1 S/m','s--','#D55E00'),(.01,'板なし（地中：0.01 S/m）','^:','#666666')]:
            ax.plot(coords,[get(pos,sigma)['difference_V']*1000 for pos in positions],style,color=color,label=label)
        ax.set(xlabel=xlabel,title=title,xticks=coords,ylim=(1.33,1.55));ax.grid(alpha=.25)
    axs[0].set_ylabel('出力電位差（受信＋側 − 受信−側）[mV]')
    axs[1].legend(fontsize=9,loc='lower center')
    fig.suptitle('地中板：x・y・z方向の位置による出力電位差\n共通：板4×2.5×0.5 m・送受信中心間20 m・入力1 V・定常解析・近傍格子0.25 m')
    fig.savefig(str(OUT/'position_voltage.png'),dpi=160);plt.close(fig)
    # 7段階の材質パラメータ。
    mat=sorted([r for r in coarse if r['position']=='center'],key=lambda r:r['sigma_S_m'])
    sig=[r['sigma_S_m'] for r in mat]
    fig,axs=plt.subplots(1,2,figsize=(13,5),constrained_layout=True)
    axs[0].semilogx(sig,[r['difference_V']*1000 for r in mat],'o-',color='#0072B2',label='受信2本の電位差')
    axs[0].axhline(ref['difference_V']*1000,color='gray',linestyle='--',label='板なし')
    axs[0].set(ylabel='出力電位差 [mV]',title='中央の板：導電率と受信電位差')
    for field,label,style,color in [('plus_V','受信＋側の変化','o-','#D55E00'),('minus_V','受信−側の変化','s--','#0072B2')]:axs[1].semilogx(sig,[1e6*(r[field]-ref[field]) for r in mat],style,color=color,label=label)
    axs[1].axhline(0,color='gray',linewidth=.8);axs[1].set(ylabel='板なしからの各受信電位の変化 [µV]',title='中央の板：受信電極それぞれの変化')
    for ax in axs:
        ax.axvline(.01,color='black',linestyle=':',label='地中と同じ導電率0.01 S/m');ax.set_xlabel('板の導電率 [S/m]（対数目盛）');ax.grid(alpha=.25);ax.legend(fontsize=9)
    fig.suptitle('材質の比較：位置・寸法・比誘電率10を固定、入力1 Vの定常解析');fig.savefig(str(OUT/'material_effects.png'),dpi=160);plt.close(fig)
    # 平面位置と深さを併記。
    fig,axs=plt.subplots(1,2,figsize=(13,6),constrained_layout=True)
    palette=['#009E73','#E69F00','#CC79A7','#56B4E9','#D55E00','#0072B2','#444444']
    for i,(pos,p) in enumerate(POSITIONS.items()):
        if p['top']==.5:
            axs[0].add_patch(Rectangle((p['dx']-.5,p['dy']-2),.5,4,fill=False,edgecolor=palette[i],linewidth=2,label=p['label']))
        if p['dx']==p['dy']==0:
            axs[1].add_patch(Rectangle((-.5,-p['top']-2.5),.5,2.5,fill=False,edgecolor=palette[i],linewidth=2,label=p['label']))
            axs[1].annotate('上端 深さ{} m'.format(p['top']),xy=(0,-p['top']),xytext=(1,-p['top']),arrowprops={'arrowstyle':'->','color':palette[i]},color=palette[i],va='center')
    for mid,xx,yy in [(4,-10.25,-3.25),(5,-10.25,2.75),(6,9.75,-3.25),(7,9.75,2.75)]:axs[0].add_patch(Rectangle((xx,yy),.5,.5,color='red' if mid<6 else 'blue'))
    axs[0].set(xlim=(-12,12),ylim=(-8,8),aspect='equal',xlabel='x座標 [m]',ylabel='y座標 [m]',title='上から見た板の位置（上端深さ0.5 m）')
    axs[0].legend(loc='lower center',fontsize=9);axs[0].grid(alpha=.2)
    axs[1].axhline(0,color='black',label='地表 z=0');axs[1].set(xlim=(-2,7),ylim=(-9,1),aspect='equal',xlabel='x座標 [m]',ylabel='高さz [m]',title='中央の板を深さ方向に移動（y方向は同じ）');axs[1].legend(loc='lower right',fontsize=9);axs[1].grid(alpha=.2)
    fig.suptitle('位置比較の配置：赤＝入力2本、青＝出力2本、送受信中心間20 m');fig.savefig(str(OUT/'positions.png'),dpi=160);plt.close(fig)
    # 同じ材質でも位置で応答曲線が変わることを直接比較。
    lateral=sorted([r for r in coarse if r['position']=='side_plus'],key=lambda r:r['sigma_S_m'])
    if len(lateral)==7:
        fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True)
        for series,label,style,color in [(mat,'中央：上端深さ0.5 m','o-','#0072B2'),(lateral,'横方向＋4 m：上端深さ0.5 m','s--','#D55E00')]:
            ax.semilogx([r['sigma_S_m'] for r in series],[r['change_percent'] for r in series],style,label=label,color=color)
        ax.axhline(0,color='gray',linewidth=.8);ax.axvline(.01,color='black',linestyle=':',label='地中と同じ導電率')
        ax.set(xlabel='板の導電率 [S/m]（対数目盛）',ylabel='同じ位置の板なしからの電位差の変化 [%]',title='板の材質応答は位置でも変わる：中央と横方向＋4 mの比較\n共通：板4×2.5×0.5 m・入力1 V・定常・近傍格子0.25 m')
        ax.legend();ax.grid(alpha=.25);fig.savefig(str(OUT/'material_position_interaction.png'),dpi=160);plt.close(fig)
    if len(lateral)==7:
        fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True)
        for series,label,style,color in [(mat,'中央：上端深さ0.5 m','o-','#0072B2'),(lateral,'横方向＋4 m：上端深さ0.5 m','s--','#D55E00')]:
            ax.semilogx([r['sigma_S_m'] for r in series],[r['difference_V']*1000 for r in series],style,label=label,color=color)
        ax.axvline(.01,color='black',linestyle=':',label='地中と同じ導電率：0.01 S/m')
        ax.set(xlabel='板の導電率 [S/m]（対数目盛）',ylabel='出力電位差（受信＋側 − 受信−側）[mV]',title='地中板：導電率と位置による出力電位差\n共通：板4×2.5×0.5 m・送受信中心間20 m・入力1 V・定常解析・近傍格子0.25 m')
        ax.legend();ax.grid(alpha=.25);fig.savefig(str(OUT/'material_position_voltage.png'),dpi=160);plt.close(fig)
    # 実際に得られた結果から報告。
    high=max((r for r in coarse if r['sigma_S_m']==1.),key=lambda r:abs(r['change_percent']))
    low=max((r for r in coarse if r['sigma_S_m']==1e-4),key=lambda r:abs(r['change_percent']))
    lines=['# 地中板の位置・導電率が出力電位に与える影響','',
           '作成日：2026-11-11（日本時間）。作業・結果保存先：`/home/ohkura/test_c+/fem`。','',
           '更新日：2026-11-13。出力電位差［mV］を縦軸とする位置・導電率比較グラフ、および節点数・要素数・自由度数を含む計算規模表を追加。','',
           '## 結果の要点','',
           '今回の仮寸法・定常電圧駆動では、板の位置と導電率の両方で受信電位差が変化した。高導電率板の最大変化は「{}」で{:+.3f}%（{:+.3f} µV）、低導電率板の最大変化は「{}」で{:+.3f}%（{:+.3f} µV）。これは調べた7位置の中での最大であり、空間全域の最適位置を探索した結果ではない。'.format(high['position_label'],high['change_percent'],high['change_uV'],low['position_label'],low['change_percent'],low['change_uV']), '',
           '## 比較条件','',
           '- 入力2本は0 Vと1 Vの固定電位。受信2本は電位固定・外部負荷なし。送受信中心間20 m、各側の電極中心間6 m。電極断面0.5×0.5 m、地中1 m・地上0.5 m。',
           '- 板は鉛直で幅4 m（y方向）、高さ2.5 m（z方向）、厚さ0.5 m（x方向）。中央の範囲はx=[−0.5,0], y=[−2,2], z=[−3,−0.5] m。回転・形状・大きさは変えていない。',
           '- 位置7条件：中央、x方向±6 m、y方向±4 m、中央の上端深さ2 mおよび5 m。板と電極の接触・交差はない。板の中心xは元々−0.25 mなので、送信側寄りと受信側寄りは厳密な鏡像配置ではなく、その差を送受信側の性質だけに帰していない。',
           '- 地中の導電率0.01 S/m。中央で板の導電率を1e-6、1e-4、1e-3、0.01、0.1、1、100 S/mの7段階で比較した。位置比較は地中の1/100と100倍を用いる。実在材料名や実測物性を仮定した値ではなく、電気的特性のパラメータ比較。',
           '- 比誘電率は地中・板10、空気・電極1。定常解析なので誘電率は結果に寄与しない。誘電性や周波数・時間応答による材質の違いは本比較の対象外。',
           '- 計算領域は一辺384 m、z=0を境に上半分空気・下半分地中。外周は零流束。近傍0.25 m・遠方最大32 m、直方体格子を6四面体に分割。追加位置の板の周囲も細かくし、隣接格子幅の比を2以下にした。',
           '- **位置ごとに同じメッシュで板なしを計算**し、板を置く予定の材料ID 3に地中と同じ物性を入れて基準とした。同じ位置の材質間でin.datのSHA256が一致することを検査。位置によりメッシュが異なるので、比較は位置ごとの基準からの変化率で行う。',
           '- 出力電位差は受信＋側−受信−側。入力電流を一定にする条件ではなく、1 V一定での応答である。','',
           '## 位置の影響（共通の近傍格子0.25 m）','',
           '| 板の位置 | 板なし [mV] | 低導電率板 [mV] | 変化率 | 高導電率板 [mV] | 変化率 |','|---|---:|---:|---:|---:|---:|']
    for pos in POSITIONS:
        a,b,c=[get(pos,s) for s in [.01,1e-4,1.]]
        lines.append('| {} | {:.6f} | {:.6f} | {:+.3f}% | {:.6f} | {:+.3f}% |'.format(a['position_label'],a['difference_V']*1000,b['difference_V']*1000,b['change_percent'],c['difference_V']*1000,c['change_percent']))
    lines+=['','![x・y・z方向の位置と出力電位差](position_voltage.png)','','縦軸は受信＋側−受信−側の出力電位差そのもの［mV］。x・y方向は中央からの移動量で、上端深さ0.5 mを共通とする。z方向は中央の板の上端座標で、負の値ほど深い。点は計算条件、線は点同士を結んだもので、連続的な位置探索の結果ではない。低導電率板ではx方向の両側で中央より大きく、y方向の両側で中央より小さい。高導電率板では逆の傾向となり、中央で深くすると出力電位差は大きくなる。全パネルで縦軸範囲を統一した。位置ごとに格子が異なるため、板なしの値にも差があり、小さな位置差には格子の影響を含む。','','![位置別の受信電位差の変化率](position_effects.png)','',
            '図は各位置で同じ格子の板なしを基準にした変化率。正の値は出力電位差の増加、負の値は減少を表す。板を置けば常に小さくなると一般化せず、実際に計算した配置ごとに増減を比較する。','',
            '![板の平面位置と深さ](positions.png)','',
            '配置図の左は地表から見た位置、右は中央の板の深さ。図の線は板の範囲を表し、流線や電流の向きを表していない。','',
            '## 材質（導電率）の影響：中央に固定','',
            '| 導電率 [S/m] | 地中に対する倍率 | 出力電位差 [mV] | 板なしからの差 [µV] | 変化率 |','|---:|---:|---:|---:|---:|']
    for r in mat:lines.append('| {:.6g} | {:.6g} | {:.6f} | {:+.3f} | {:+.3f}% |'.format(r['sigma_S_m'],r['sigma_ratio'],r['difference_V']*1000,r['change_uV'],r['change_percent']))
    if len(lateral)==7:
        lines+=['','横方向＋4 mに移した場合の導電率応答：','',
                '| 導電率 [S/m] | 出力電位差 [mV] | 板なしからの変化率 |','|---:|---:|---:|']
        for r in lateral:lines.append('| {:.6g} | {:.6f} | {:+.3f}% |'.format(r['sigma_S_m'],r['difference_V']*1000,r['change_percent']))
        lines+=['','![導電率と位置による出力電位差](material_position_voltage.png)','','縦軸は出力電位差そのもの［mV］。中央では導電率を上げるほど低下し、横方向＋4 mでは地中と同じ導電率0.01 S/mで最大となる。横軸は対数目盛で、点は計算条件、線は点同士の接続である。','','![位置と材質の相互作用](material_position_interaction.png)','',
                '中央と横方向の曲線が異なるため、単一の受信電位差だけから材質と位置を同時に一意に特定できるとはいえない。横方向では低・高導電率の両方で出力電位差が低下する条件がある。個々の電極電位は別の変化を含むので、同じ低下率でも場が同一とは限らない。']
    lines+=['','![中央の板の導電率と受信応答](material_effects.png)','',
            '導電率の横軸は対数目盛で、点が実際に計算した条件、線は点同士の接続。右図は受信電極それぞれの電位変化で、差動の出力電位差と区別する。各電極の絶対電位は約0.5 Vなので、小さな変化はµV単位で示した。絶対電位のモニター出力の丸めにより、右図には約0.1 µV単位の丸めが含まれる。','',
            '導電率を上げた際の電位差は一般に単純な比例関係ではない。この7点の比較から材質固有の関数を決定したり、未知の材質名を一意に推定したりはできない。位置・大きさも受信応答へ影響する。','',
            '## 格子・外周の確認','',
            '最初の位置比較で変化が最大だった位置と中央を選び、近傍0.125 mで同じ板なし・低導電率・高導電率の比較を再実行した。選んだ位置のみの確認であり、全7位置の格子収束を保証しない。','',
            '| 位置 | 板の導電率 [S/m] | 0.25 m格子での変化率 | 0.125 m格子での変化率 | 変化率の差 [ポイント] |','|---|---:|---:|---:|---:|']
    fine=[r for r in rows if r['h_m']==.125 and r['sigma_S_m']!=.01]
    for r in fine:
        c=get(r['position'],r['sigma_S_m']);lines.append('| {} | {} | {:+.3f}% | {:+.3f}% | {:+.3f} |'.format(r['position_label'],r['sigma_S_m'],c['change_percent'],r['change_percent'],r['change_percent']-c['change_percent']))
    if not fine:lines.append('| 確認未実施 | — | — | — | — |')
    lines+=['','外周確認は高導電率板の変化が最大の位置で実施した。384 mから768 mへ広げた場合：','',
            '| 導電率 [S/m] | 出力電位差の変化 | 384 mでの板の効果 | 768 mでの板の効果 |','|---:|---:|---:|---:|']
    boundary=[r for r in rows if r['side_m']==768]
    for r in boundary:
        c=get(r['position'],r['sigma_S_m']);lines.append('| {} | {:+.3f}% | {:+.3f}% | {:+.3f}% |'.format(r['sigma_S_m'],100*(r['difference_V']/c['difference_V']-1),c['change_percent'],r['change_percent']))
    if not boundary:lines.append('| 確認未実施 | — | — | — |')
    lines+=['','絶対電位差の空間離散化誤差は残るため、上記の格子比較と併せて読む。特に変化率の小さい条件は、計算で差が出たことと実機で識別・検出できることを分ける必要がある。雑音・電極接触抵抗・測定器の負荷はモデル化していない。','',
            '## 保存・再実行','',
            '{}解析の生データを保存。全条件でC++ソルバーの収束、電位の有限性と0〜1 V範囲、正の要素体積、全体積、板5 m³・各電極0.375 m³、非交差を確認。旧Fortranと同じ固定幅の独立読込チェックも各条件で実施した。旧Fortranソルバーそのものとの結果比較ではない。'.format(len(rows)), '',
            '- 入力：models/buried_effect_<位置>_<導電率>_L384_g250/（model.jsonに位置・物性・全座標・入力ハッシュ）。',
            '- 出力：output/同名モデル/。tempa.dat001が定常の全節点電位、analysis_summary.txtが受信電位差、run.logが実行ログ、fortran_check.logが形式確認、study_result.jsonが数値集計。',
            '- 結果一覧：results.csv / results.json。baseline_Vは同じ位置・メッシュの板なし、change_uVとchange_percentはそこからの変化。',
            '- 受信電位差はモニターから取得し、有効数字5桁で保存されるtempaの2節点を直接引き算していない。',
            '- 既存の通常モデル・ソルバーは変更していない。本報告のケースは専用名で追加。','',
            '```bash','cd /home/ohkura/test_c+/fem','python3 tools/study_buried_plate_effects.py',
            '# 同じ実行ファイル・入力ハッシュの完了結果を再利用する場合','python3 tools/study_buried_plate_effects.py --resume',
            'python3 tools/report_buried_plate_effects.py',
            '# 1条件の再計算例','./bin/fem buried_effect_near_rx_s1ep00_L384_g250',
            '# 送信側寄りの高導電率板の電位断面（深さ0.9 m）',
            './tools/view_buried_plate_effects.sh near_tx 1 section',
            '# 横方向＋4 mの低導電率板の形状',
            './tools/view_buried_plate_effects.sh side_plus 0.0001 internal','```','',
            '[報告書一覧](../../reports/README.md)']
    # 同じ位置・格子・領域の導電率条件をまとめ、実測ログの自由度も併記。
    mesh_lines=['## 計算規模・メッシュ条件','',
                '全41解析は四面体要素による定常解析。直方体格子を6四面体に分割し、遠方格子幅は最大32 m、隣接格子幅の比は2以下とした。領域は一辺の長さで表し、上半分が空気、下半分が地中。同じ行の導電率条件では同一メッシュを使用する。自由度数は各解析のanalysis_summary.txtのsolver_degrees_of_freedomを参照した。','',
                '| 板の位置 | 領域の一辺 [m] | 近傍格子幅 [m] | 節点数 | 四面体要素数 | 自由度数 | 板の導電率 [S/m] | 解析数 |',
                '|---|---:|---:|---:|---:|---:|---|---:|']
    grouped={}
    for r in rows:
        grouped.setdefault((r['position'],r['side_m'],r['h_m']),[]).append(r)
    for group in grouped.values():
        r=group[0]
        assert len({(v['nodes'],v['elements'],v['mesh_sha256']) for v in group})==1
        dofs=set()
        for v in group:
            summary=(ROOT/'output'/v['model']/'analysis_summary.txt').read_text()
            dofs.add(next((line.split(':',1)[1].strip() for line in summary.splitlines() if line.startswith('solver_degrees_of_freedom:')),'未確認'))
        mesh_lines.append('| {} | {:g} | {:g} | {:,} | {:,} | {} | {} | {} |'.format(r['position_label'],r['side_m'],r['h_m'],r['nodes'],r['elements'],'、'.join(sorted(dofs)), '、'.join('{:g}'.format(v['sigma_S_m']) for v in sorted(group,key=lambda v:v['sigma_S_m'])),len(group)))
    mesh_lines+=['','ソルバーは対称対角スケーリングと不完全コレスキー前処理付き共役勾配法（ICCG）。線形ソルバーの相対残差許容値は1e-8で、全条件の収束を確認済み。定常解析のため時間刻み・解析期間は設定しない。節点数・要素数はresults.json、自由度数・ソルバー条件は各解析のanalysis_summary.txtを参照する。','']
    index=lines.index('## 格子・外周の確認')
    lines[index:index]=mesh_lines
    (OUT/'report.md').write_text('\n'.join(lines)+'\n')
    sources=['src/main.cpp','src/electrostatic_analyzer.cpp','src/electrostatic_analyzer.h','tools/study_buried_plate_effects.py','tools/report_buried_plate_effects.py','tools/run_buried_plate_large.py','tools/run_buried_plate_study.py','tools/check_buried_plate_fortran.f90','tools/buried_plate_plot_style.py','tools/prepare_buried_plate_viewt.py','tools/view_buried_plate_effects.sh']
    (OUT/'source_hashes.json').write_text(json.dumps({fn:hashlib.sha256((ROOT/fn).read_bytes()).hexdigest() for fn in sources},indent=2)+'\n')
    print('Saved report and Japanese figures for',len(rows),'analyses.')

if __name__=='__main__':main()
