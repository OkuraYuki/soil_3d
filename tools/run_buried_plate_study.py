#!/usr/bin/env python3
"""Generate Fortran-layout tetra meshes and run the unmodified C++ solver."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/buried_plate_20261111'
EPS0 = 8.854187e-12  # same constant as legacy Fortran gtemp2
CASES = [('none', .01), ('conductive', 1.), ('resistive', .0001)]

def generate(h, case, plate_sigma):
    n = int(round(12 / h)); axis = np.linspace(-6, 6, n+1)
    z, y, x = np.meshgrid(axis, axis, axis, indexing='ij')
    nodes = np.column_stack([x.ravel(), y.ravel(), z.ravel()])
    k, j, i = np.indices((n,n,n)); base = (k*(n+1)**2+j*(n+1)+i).ravel()
    offsets = np.array([0,1,n+2,n+1,(n+1)**2,(n+1)**2+1,(n+1)**2+n+2,(n+1)**2+n+1])
    cubes = base[:,None]+offsets
    centers = nodes[cubes].mean(axis=1)
    mat = np.where(centers[:,2] < 0, 2, 1)
    plate = ((centers[:,0] > -.5)&(centers[:,0] < 0)&(abs(centers[:,1]) < 2)&(centers[:,2] > -3)&(centers[:,2] < -.5))
    # Keep identical geometry/connectivity and material ranges across all cases.
    mat[plate] = 3
    for mid, ex, ey in [(4,-3,-1.5),(5,-3,1.5),(6,3,-1.5),(7,3,1.5)]:
        mask = ((centers[:,0] > ex)&(centers[:,0] < ex+.5)&(centers[:,1] > ey)&(centers[:,1] < ey+.5)&(centers[:,2] > -1)&(centers[:,2] < .5))
        mat[mask] = mid
    pattern = np.array([[0,1,2,6],[0,2,3,6],[0,3,7,6],[0,7,4,6],[0,4,5,6],[0,5,1,6]])
    elem = cubes[:,pattern].reshape(-1,4); mids = np.repeat(mat,6)
    order = np.argsort(mids,kind='stable'); elem=elem[order]; mids=mids[order]
    edges=nodes[elem[:,1:]]-nodes[elem[:,0,None]]
    det=np.linalg.det(edges)
    neg=det<0; elem[neg,0],elem[neg,1]=elem[neg,1].copy(),elem[neg,0].copy()
    assert np.all(abs(det-h**3)<1e-12) or np.all(abs(abs(det)-h**3)<1e-12)
    assert abs(abs(det).sum()/6-12**3)<1e-8
    name='buried_plate_{}_{}'.format(case, 'h050' if h==.5 else 'h025')
    path=ROOT/'models'/name; path.mkdir(parents=True,exist_ok=True)
    with (path/'in.dat').open('w') as f:
        f.write(''.join('{:8d}'.format(v) for v in [len(nodes),len(elem),0,0])+'{:16.8E}\n'.format(1.))
        np.savetxt(f,(elem+1).reshape(-1,8),fmt='%8d',delimiter='')
        np.savetxt(f,nodes,fmt='%24.16E',delimiter='')
    ranges=[]
    for mid in range(1,8):
        ids=np.flatnonzero(mids==mid); assert len(ids)>0
        ranges.append((int(ids[0]+1),int(ids[-1]+1),mid))
    props=[(1e-12,1),(.01,10),(plate_sigma,10),(1e3,1),(1e3,1),(1e3,1),(1e3,1)]
    if case=='none': props[2]=props[1]
    for filename,legacy in [('sin.dat',False),('thermo.dat',True)]:
        with (path/filename).open('w') as f:
            f.write(''.join('{:8d}'.format(v) for v in [0,7,7,(n+1)**2,n+1])+'\n')
            for row in ranges: f.write(''.join('{:8d}'.format(v) for v in row)+'\n')
            for sigma,er in props:
                values=[sigma]*3+([er,0.] if legacy else [er*EPS0]*3)
                f.write(''.join('{:16.8E}'.format(v) for v in values)+'\n')
            f.write('{:8d}\n'.format(0))
    (path/'tmate.dat').write_text('{:4d}\n{:4d}{:12.5E}\n{:4d}{:12.5E}\n'.format(2,4,0.,5,1.))
    (path/'sina.dat.t').write_text('0\n1\n0\n')
    electrode_nodes={mid:np.unique(elem[mids==mid]) for mid in range(4,8)}
    refs={mid:int(ids[0])+1 for mid,ids in electrode_nodes.items()}
    with (path/'voltage_difference.dat').open('w') as f:
        f.write('{} {} receiver\n'.format(refs[6],refs[7]))
        for mid in (6,7):
            for idx in electrode_nodes[mid]:
                f.write('{} {} spread_{}_{}\n'.format(refs[mid],int(idx)+1,mid,int(idx)+1))
    metadata={'length_unit':'m','cell_size_m':h,'domain_m':[-6,6],'surface_z_m':0,
              'plate_bounds_m':[[-.5,0],[-2,2],[-3,-.5]],'plate_sigma_S_per_m':plate_sigma,
              'properties_sigma_S_m_relative_epsilon':props,'nodes':len(nodes),'tetrahedra':len(elem),
              'cube_cells':n**3,'volume_m3':float(abs(det).sum()/6),'minimum_tet_volume_m3':float(abs(det).min()/6),
              'material_volumes_m3':{str(mid):float(np.count_nonzero(mids==mid)*h**3/6) for mid in range(1,8)},
              'electrode_node_ids':{str(mid):(ids+1).tolist() for mid,ids in electrode_nodes.items()}}
    metadata['input_sha256']={fn:hashlib.sha256((path/fn).read_bytes()).hexdigest() for fn in ['in.dat','sin.dat','thermo.dat','tmate.dat','sina.dat.t','voltage_difference.dat']}
    (path/'model.json').write_text(json.dumps(metadata,indent=2)+'\n')
    return name,nodes,elem,mids

def read_monitors(text):
    found={}; label=None
    for line in text.splitlines():
        if line.startswith('label: '): label=line[7:]
        if label and line.startswith('1,'):
            found[label]=[float(v) for v in line.split(',')]; label=None
    return found

def run(h,case,sigma):
    name,nodes,elem,mids=generate(h,case,sigma)
    dest=ROOT/'output'/name; dest.mkdir(parents=True,exist_ok=True)
    with (dest/'run.log').open('w') as log:
        subprocess.run([str(OUT/'fem'),name],cwd=str(ROOT),stdout=log,stderr=subprocess.STDOUT,check=True)
    text=(dest/'analysis_summary.txt').read_text(); monitors=read_monitors(text)
    v=np.loadtxt(str(dest/'tempa.dat001')).ravel() if len(nodes)%6==0 else np.array([float(a) for a in (dest/'tempa.dat001').read_text().split()])
    assert len(v)==len(nodes) and np.isfinite(v).all()
    assert v.min()>=-1e-5 and v.max()<=1+1e-5
    # ParaView compatible field output.
    with (dest/'field.vtk').open('w') as f:
        f.write('# vtk DataFile Version 3.0\nBuried plate steady potential\nASCII\nDATASET UNSTRUCTURED_GRID\nPOINTS {} double\n'.format(len(nodes)))
        np.savetxt(f,nodes,fmt='%.9g')
        f.write('CELLS {} {}\n'.format(len(elem),len(elem)*5))
        np.savetxt(f,np.column_stack([np.full(len(elem),4),elem]),fmt='%d')
        f.write('CELL_TYPES {}\n'.format(len(elem))); np.savetxt(f,np.full(len(elem),10),fmt='%d')
        f.write('POINT_DATA {}\nSCALARS potential_V double 1\nLOOKUP_TABLE default\n'.format(len(nodes))); np.savetxt(f,v,fmt='%.9g')
        f.write('CELL_DATA {}\nSCALARS material_id int 1\nLOOKUP_TABLE default\n'.format(len(elem))); np.savetxt(f,mids,fmt='%d')
    receiver=monitors['receiver']
    spread=max(abs(row[4]) for label,row in monitors.items() if label.startswith('spread'))
    row={'case':case,'h_m':h,'nodes':len(nodes),'elements':len(elem),'receiver_minus_V':receiver[2], 'receiver_plus_V':receiver[3], 'difference_V':receiver[4],'receiver_max_deviation_V':spread}
    print(json.dumps(row),flush=True)
    return row,nodes,v

def main():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from buried_plate_plot_style import CASE_LABELS
    from matplotlib.patches import Rectangle
    parser=argparse.ArgumentParser(); parser.add_argument('--refine',action='store_true'); args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'build.log').open('w') as log:
        subprocess.run(['g++','-O2','-std=c++17','src/main.cpp','src/electrostatic_analyzer.cpp','-o',str(OUT/'fem')],cwd=str(ROOT),stdout=log,stderr=subprocess.STDOUT,check=True)
    results=[]; fields=[]
    for h in ([.5,.25] if args.refine else [.5]):
        for case,sigma in CASES:
            row,nodes,v=run(h,case,sigma); results.append(row)
            if h==(.25 if args.refine else .5): fields.append((case,nodes,v))
    for row in results:
        base=next(r['difference_V'] for r in results if r['case']=='none' and r['h_m']==row['h_m'])
        row['change_percent']=100*(row['difference_V']/base-1)
    with (OUT/'comparison.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0])); w.writeheader(); w.writerows(results)
    (OUT/'comparison.json').write_text(json.dumps(results,indent=2)+'\n')
    fig,axs=plt.subplots(2,3,figsize=(15,9),constrained_layout=True)
    for col,(case,nodes,v) in enumerate(fields):
        mask=nodes[:,2]==-1.; axis=np.unique(nodes[:,0]); image=v[mask].reshape(len(axis),len(axis))
        m=axs[0,col].imshow(image,origin='lower',extent=[-6,6,-6,6],vmin=0,vmax=1,cmap='viridis')
        axs[0,col].set_title(CASE_LABELS[case]+'：深さ1 mの定常電位（入力1 V）'); fig.colorbar(m,ax=axs[0,col],label='電位 [V]')
        diff=image-fields[0][2][mask].reshape(image.shape)
        m=axs[1,col].imshow(diff,origin='lower',extent=[-6,6,-6,6],vmin=-.05,vmax=.05,cmap='RdBu_r')
        axs[1,col].set_title('板なしからの電位変化（同じ格子・入力1 V）'); fig.colorbar(m,ax=axs[1,col],label='電位 [V]')
        for ax in axs[:,col]:
            if case!='none': ax.add_patch(Rectangle((-.5,-2),.5,4,fill=False,edgecolor='orange',linewidth=2))
            for x,y in [(-3,-1.5),(-3,1.5),(3,-1.5),(3,1.5)]: ax.add_patch(Rectangle((x,y),.5,.5,fill=False,edgecolor='red'))
            ax.set_xlabel('x座標 [m]'); ax.set_ylabel('y座標 [m]')
    fig.savefig(str(OUT/'potential_comparison.png'),dpi=160); plt.close(fig)
    fig=plt.figure(figsize=(9,7)); ax=fig.add_subplot(111,projection='3d')
    ax.bar3d([-.5],[-2],[-3],[.5],[4],[2.5],alpha=.6,color='orange')
    for x,y,label in [(-3,-1.5,'入力0 V'),(-3,1.5,'入力1 V'),(3,-1.5,'出力−'),(3,1.5,'出力＋')]:
        ax.bar3d([x],[y],[-1],[.5],[.5],[1.5],color='red' if x<0 else 'blue',alpha=.8); ax.text(x,y,.8,label)
    xx,yy=np.meshgrid([-6,6],[-6,6]); ax.plot_surface(xx,yy,np.zeros_like(xx),alpha=.12,color='gray')
    ax.set(xlim=(-6,6),ylim=(-6,6),zlim=(-6,6),xlabel='x座標 [m]',ylabel='y座標 [m]',zlabel='z座標 [m]',title='前回の仮配置：地表z=0、上半分は空気・下半分は地中')
    fig.savefig(str(OUT/'geometry.png'),dpi=160); plt.close(fig)

if __name__=='__main__': main()
