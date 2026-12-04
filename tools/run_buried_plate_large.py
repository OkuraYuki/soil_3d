#!/usr/bin/env python3
"""Larger buried plate models: conforming graded Cartesian tetra meshes, SI units."""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess,time
import numpy as np
from run_buried_plate_study import read_monitors, EPS0, CASES
from prepare_buried_plate_viewt import prepare
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/buried_plate_large_20261111'
ELECTRODES=[(4,-10.25,-3.25),(5,-10.25,2.75),(6,9.75,-3.25),(7,9.75,2.75)]

def axis_grid(which,half,h):
    far=[-24,-20,-16,-12,-9,-7,-5,-4,4,5,7,9,12,16,20,24]
    if which=='x':
        groups=[[-24,-20,-16,-12,12,16,20,24],np.arange(-12,-11,.5),np.arange(-11,-9+h/2,h),
                np.arange(-9,-2,1.),np.arange(-2,-1,.5),np.arange(-1,1+h/2,h),np.arange(1,9,1.),
                np.arange(9,11+h/2,h),np.arange(11,12.5,.5)]
    elif which=='y': groups=[far,np.arange(-4,4+h/2,h)]
    else: groups=[far,np.arange(-4,-3.5,.5),np.arange(-3.5,1+h/2,h),[1.5,2,3]]
    outer=24
    while outer<half:
        groups.append([-outer*2,-outer*5/3,-outer*4/3,outer*4/3,outer*5/3,outer*2])
        outer*=2
    axis=np.unique(np.concatenate([np.asarray(g,dtype=float) for g in groups]))
    assert axis[0]==-half and axis[-1]==half and 0 in axis
    # Split transition intervals until adjacent widths differ by at most 2.
    for _ in range(20):
        widths=np.diff(axis);extra=[]
        for i in range(len(widths)-1):
            if widths[i]>2*widths[i+1]+1e-10: extra.append((axis[i]+axis[i+1])/2)
            if widths[i+1]>2*widths[i]+1e-10: extra.append((axis[i+1]+axis[i+2])/2)
        if not extra: break
        axis=np.unique(np.r_[axis,extra])
    assert np.max(np.maximum(np.diff(axis)[1:]/np.diff(axis)[:-1],np.diff(axis)[:-1]/np.diff(axis)[1:]))<=2+1e-10
    return axis

def generate(half,h,case,sigma):
    axes=[axis_grid(a,half,h) for a in 'xyz']; ax,ay,az=axes
    nx,ny,nz=[len(a)-1 for a in axes]
    z,y,x=np.meshgrid(az,ay,ax,indexing='ij'); nodes=np.column_stack([x.ravel(),y.ravel(),z.ravel()]); del x,y,z
    k,j,i=np.indices((nz,ny,nx)); base=(k*(nx+1)*(ny+1)+j*(nx+1)+i).ravel(); del k,j,i
    offsets=np.array([0,1,nx+2,nx+1,(nx+1)*(ny+1),(nx+1)*(ny+1)+1,(nx+1)*(ny+1)+nx+2,(nx+1)*(ny+1)+nx+1])
    cubes=base[:,None]+offsets
    centers=(nodes[cubes[:,0]]+nodes[cubes[:,6]])/2
    cubevol=np.prod(nodes[cubes[:,6]]-nodes[cubes[:,0]],axis=1)
    material=np.where(centers[:,2]<0,2,1)
    material[(centers[:,0]>-.5)&(centers[:,0]<0)&(abs(centers[:,1])<2)&(centers[:,2]>-3)&(centers[:,2]<-.5)]=3
    for mid,ex,ey in ELECTRODES:
        material[(centers[:,0]>ex)&(centers[:,0]<ex+.5)&(centers[:,1]>ey)&(centers[:,1]<ey+.5)&(centers[:,2]>-1)&(centers[:,2]<.5)]=mid
    pattern=np.array([[0,1,2,6],[0,2,3,6],[0,3,7,6],[0,7,4,6],[0,4,5,6],[0,5,1,6]])
    elem=cubes[:,pattern].reshape(-1,4); mats=np.repeat(material,6)
    order=np.argsort(mats,kind='stable'); elem=elem[order]; mats=mats[order]
    det=np.linalg.det(nodes[elem[:,1:]]-nodes[elem[:,0,None]])
    neg=det<0; elem[neg,0],elem[neg,1]=elem[neg,1].copy(),elem[neg,0].copy()
    assert np.min(abs(det))>0
    assert np.isclose(abs(det).sum()/6,(half*2)**3,rtol=1e-12)
    volumes={str(mid):float(cubevol[material==mid].sum()) for mid in range(1,8)}
    assert volumes['3']==5 and all(volumes[str(mid)]==.375 for mid in range(4,8))
    assert np.isclose(volumes['1']+.5,(half*2)**3/2)
    name='buried_plate_large_{}_L{}_g{}'.format(case,half*2,int(h*1000))
    path=ROOT/'models'/name; path.mkdir(parents=True,exist_ok=True)
    with (path/'in.dat').open('w') as f:
        f.write(''.join('{:8d}'.format(v) for v in [len(nodes),len(elem),0,0])+'{:16.8E}\n'.format(1.))
        np.savetxt(f,(elem+1).reshape(-1,8),fmt='%8d',delimiter=''); np.savetxt(f,nodes,fmt='%24.16E',delimiter='')
    ranges=[]
    for mid in range(1,8):
        ids=np.flatnonzero(mats==mid);ranges.append((int(ids[0])+1,int(ids[-1])+1,mid))
    props=[(1e-12,1),(.01,10),(sigma,10)]+[(1e3,1)]*4
    for filename,legacy in [('sin.dat',False),('thermo.dat',True)]:
        with (path/filename).open('w') as f:
            f.write(''.join('{:8d}'.format(v) for v in [0,7,7,(nx+1)*(ny+1),nz+1])+'\n')
            for row in ranges:f.write(''.join('{:8d}'.format(v) for v in row)+'\n')
            for sigma,er in props:
                vals=[sigma]*3+([er,0] if legacy else [EPS0*er]*3)
                f.write(''.join('{:16.8E}'.format(v) for v in vals)+'\n')
            f.write('{:8d}\n'.format(0))
    (path/'tmate.dat').write_text('{:4d}\n{:4d}{:12.5E}\n{:4d}{:12.5E}\n'.format(2,4,0.,5,1.))
    (path/'sina.dat.t').write_text('0\n1\n0\n')
    electrodes={mid:np.unique(elem[mats==mid]) for mid in range(4,8)}
    with (path/'voltage_difference.dat').open('w') as f:
        f.write('{} {} receiver\n'.format(electrodes[6][0]+1,electrodes[7][0]+1))
        for mid in (6,7):
            for idx in electrodes[mid]: f.write('{} {} spread_{}_{}\n'.format(electrodes[mid][0]+1,idx+1,mid,idx+1))
    metadata={'length_unit':'m','domain_side_m':half*2,'near_spacing_m':h,'far_spacing_m':max(np.diff(a).max() for a in axes),
              'axis_coordinates_m':{a:v.tolist() for a,v in zip('xyz',axes)},'nodes':len(nodes),'tetrahedra':len(elem),
              'cell_count':len(cubes),'volume_m3':float(abs(det).sum()/6),'minimum_tet_volume_m3':float(abs(det).min()/6),
              'material_volumes_m3':volumes,'input_output_center_distance_m':20,'electrode_pair_center_distance_m':6,
              'electrode_bounds_m':{str(mid):[[ex,ex+.5],[ey,ey+.5],[-1,.5]] for mid,ex,ey in ELECTRODES},
              'plate_bounds_m':[[-.5,0],[-2,2],[-3,-.5]],'properties_sigma_S_m_relative_epsilon':props,
              'electrode_node_ids':{str(mid):(ids+1).tolist() for mid,ids in electrodes.items()}}
    metadata['input_sha256']={fn:hashlib.sha256((path/fn).read_bytes()).hexdigest() for fn in ['in.dat','sin.dat','thermo.dat','tmate.dat','sina.dat.t','voltage_difference.dat']}
    (path/'model.json').write_text(json.dumps(metadata,indent=2)+'\n')
    return name,nodes,axes,material

def run(half,h,case,sigma):
    predicted='buried_plate_large_{}_L{}_g{}'.format(case,half*2,int(h*1000))
    if RESUME and predicted in CACHE:
        path=ROOT/'models'/predicted; meta=json.loads((path/'model.json').read_text())
        for fn,sha in meta['input_sha256'].items(): assert hashlib.sha256((path/fn).read_bytes()).hexdigest()==sha
        dest=ROOT/'output'/predicted
        assert 'last_solver_converged: yes' in (dest/'analysis_summary.txt').read_text()
        axes=[np.asarray(meta['axis_coordinates_m'][a]) for a in 'xyz']
        v=np.fromstring((dest/'tempa.dat001').read_text(),sep=' ')
        print('Reusing checked result '+predicted,flush=True)
        return CACHE[predicted],(axes,v)
    t=time.monotonic(); name,nodes,axes,material=generate(half,h,case,sigma)
    dest=ROOT/'output'/name;dest.mkdir(parents=True,exist_ok=True)
    with (dest/'fortran_format_check.log').open('w') as log:
        subprocess.run([str(OUT/'check_fortran'),str(ROOT/'models'/name),str((half*2)**3)],stdout=log,stderr=subprocess.STDOUT,check=True)
    start=time.monotonic()
    with (dest/'run.log').open('w') as log:subprocess.run([str(OUT/'fem'),name],cwd=str(ROOT),stdout=log,stderr=subprocess.STDOUT,check=True)
    elapsed=time.monotonic()-start
    text=(dest/'analysis_summary.txt').read_text(); assert 'last_solver_converged: yes' in text
    monitors=read_monitors(text);r=monitors['receiver']
    v=np.fromstring((dest/'tempa.dat001').read_text(),sep=' ');assert len(v)==len(nodes) and np.isfinite(v).all() and v.min()>=0 and v.max()<=1
    # Compact ParaView rectilinear field; the underlying FE elements remain tetrahedra.
    with (dest/'field.vtk').open('w') as f:
        f.write('# vtk DataFile Version 3.0\nGraded buried plate potential (m, V)\nASCII\nDATASET RECTILINEAR_GRID\nDIMENSIONS {} {} {}\n'.format(*[len(a) for a in axes]))
        for label,a in zip('XYZ',axes):
            f.write('{}_COORDINATES {} double\n'.format(label,len(a)));np.savetxt(f,a,fmt='%.12g')
        f.write('POINT_DATA {}\nSCALARS potential_V double 1\nLOOKUP_TABLE default\n'.format(len(v)));np.savetxt(f,v,fmt='%.12g')
        f.write('CELL_DATA {}\nSCALARS material_id int 1\nLOOKUP_TABLE default\n'.format(len(material)));np.savetxt(f,material,fmt='%d')
    row={'model':name,'side_m':half*2,'near_h_m':h,'case':case,'nodes':len(nodes),'elements':int(len(material)*6),'receiver_minus_V':r[2],'receiver_plus_V':r[3],'difference_V':r[4],
         'receiver_max_deviation_V':max(abs(rr[4]) for label,rr in monitors.items() if label.startswith('spread')),'solver_cli_seconds':elapsed,'generation_and_run_seconds':time.monotonic()-t}
    print(json.dumps(row),flush=True)
    # Only primary models need viewer surfaces; controls retain input and fields.
    if half in (24,192) and h==.25:
        prepare(ROOT/'models'/name)
    return row,(axes,v)

def plots(fields):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from buried_plate_plot_style import CASE_LABELS
    from matplotlib.patches import Rectangle
    fig,axs=plt.subplots(2,3,figsize=(16,9),constrained_layout=True)
    for col,(case,axes,v) in enumerate(fields):
        ax,ay,az=axes;image=v.reshape(len(az),len(ay),len(ax))[np.flatnonzero(az==-1)[0]]
        baseline=fields[0][2].reshape(len(az),len(ay),len(ax))[np.flatnonzero(az==-1)[0]]
        for row,values in [(0,image),(1,image-baseline)]:
            a=axs[row,col];m=a.pcolormesh(ax,ay,values,shading='auto',vmin=0 if row==0 else -.005,vmax=1 if row==0 else .005,cmap='viridis' if row==0 else 'RdBu_r')
            a.set(xlim=(-14,14),ylim=(-7,7),aspect='equal',xlabel='x座標 [m]',ylabel='y座標 [m]',title=CASE_LABELS[case]+('：深さ1 mの定常電位（入力1 V）' if row==0 else '：板なしからの電位変化'))
            for mid,ex,ey in ELECTRODES:a.add_patch(Rectangle((ex,ey),.5,.5,fill=False,edgecolor='red' if mid<6 else 'blue'))
            if case!='none':a.add_patch(Rectangle((-.5,-2),.5,4,fill=False,edgecolor='orange'))
            fig.colorbar(m,ax=a,label='電位 [V]' if row==0 else '板なしからの電位差 [V]')
    fig.savefig(str(OUT/'potential_comparison.png'),dpi=160);plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(14,6),constrained_layout=True);ax,ay,az=fields[0][1]
    for a,bounds in zip(axs,[(ax.min(),ax.max(),ay.min(),ay.max()),(-12,12,-5,5)]):
        a.vlines(ax,ay.min(),ay.max(),color='#999999',linewidth=.4);a.hlines(ay,ax.min(),ax.max(),color='#999999',linewidth=.4)
        a.set(xlim=bounds[:2],ylim=bounds[2:],aspect='equal',xlabel='x座標 [m]',ylabel='y座標 [m]')
        for mid,ex,ey in ELECTRODES:a.add_patch(Rectangle((ex,ey),.5,.5,color='red' if mid<6 else 'blue'))
        a.add_patch(Rectangle((-.5,-2),.5,4,color='orange'))
        a.annotate('',xy=(-10,4.5),xytext=(10,4.5),arrowprops={'arrowstyle':'<->'});a.text(0,4.5,'20 m',ha='center',va='bottom')
    axs[0].set_title('一辺{} mの計算領域：地表面の格子'.format(int(ax.max()-ax.min())));axs[1].set_title('電極・板の近傍格子（送受信中心間20 m）')
    fig.savefig(str(OUT/'mesh_distances.png'),dpi=160);plt.close(fig)

def main():
    global RESUME,CACHE
    parser=argparse.ArgumentParser();parser.add_argument('--primary-only',action='store_true');parser.add_argument('--extended',action='store_true');parser.add_argument('--resume',action='store_true');args=parser.parse_args();OUT.mkdir(parents=True,exist_ok=True)
    RESUME=args.resume; CACHE={}
    if RESUME and (OUT/'progress.json').exists(): CACHE={r['model']:r for r in json.loads((OUT/'progress.json').read_text())}
    with (OUT/'build.log').open('w') as log:
        subprocess.run(['g++','-O2','-std=c++17','src/main.cpp','src/electrostatic_analyzer.cpp','-o',str(OUT/'fem')],cwd=str(ROOT),stdout=log,stderr=subprocess.STDOUT,check=True)
        subprocess.run(['gfortran','-O2','tools/check_buried_plate_fortran.f90','-o',str(OUT/'check_fortran')],cwd=str(ROOT),stdout=log,stderr=subprocess.STDOUT,check=True)
    rows=[];fields=[]
    plan=[(24,.25)] if args.primary_only else [(24,.25),(48,.25),(24,.125)]
    if args.extended: plan += [(96,.25),(192,.25),(384,.25),(192,.125)]
    for half,h in plan:
        for case,sigma in CASES:
            row,(axes,v)=run(half,h,case,sigma);rows.append(row)
            if half==(192 if args.extended else 24) and h==.25:fields.append((case,axes,v))
            (OUT/'progress.json').write_text(json.dumps(rows,indent=2)+'\n')
    for row in rows:
        base=next(r['difference_V'] for r in rows if r['case']=='none' and r['side_m']==row['side_m'] and r['near_h_m']==row['near_h_m'])
        row['change_percent']=100*(row['difference_V']/base-1)
    with (OUT/'comparison.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'comparison.json').write_text(json.dumps(rows,indent=2)+'\n');plots(fields)

RESUME=False
CACHE={}
if __name__=='__main__':main()
