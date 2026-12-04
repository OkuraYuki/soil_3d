#!/usr/bin/env python3
"""板の位置・導電率を、位置別の同一メッシュ基準と対にして比較する。"""
from pathlib import Path
import argparse,csv,hashlib,json,subprocess,time
import numpy as np
from run_buried_plate_large import axis_grid,ELECTRODES
from run_buried_plate_study import EPS0,read_monitors
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/buried_plate_effects_20261111'
POSITIONS={
 'center':{'label':'中央・上端深さ0.5 m','dx':0.,'dy':0.,'top':.5},
 'near_tx':{'label':'送信側寄り（x方向−6 m）','dx':-6.,'dy':0.,'top':.5},
 'near_rx':{'label':'受信側寄り（x方向＋6 m）','dx':6.,'dy':0.,'top':.5},
 'side_minus':{'label':'横方向−4 m','dx':0.,'dy':-4.,'top':.5},
 'side_plus':{'label':'横方向＋4 m','dx':0.,'dy':4.,'top':.5},
 'depth2':{'label':'中央・上端深さ2 m','dx':0.,'dy':0.,'top':2.},
 'depth5':{'label':'中央・上端深さ5 m','dx':0.,'dy':0.,'top':5.},
}
SIGMAS=[1e-6,1e-4,1e-3,1e-2,1e-1,1.,100.]

def graded_axes(position,half,h):
    p=POSITIONS[position];bounds=[[p['dx']-.5,p['dx']],[p['dy']-2,p['dy']+2],[-p['top']-2.5,-p['top']]]
    axes=[]
    for a,b in zip('xyz',bounds):
        base=axis_grid(a,half,h)
        axis=np.unique(np.r_[base,np.arange(b[0]-.5,b[1]+.5+h/2,h)])
        for _ in range(30):
            d=np.diff(axis);extra=[]
            for i in range(len(d)-1):
                if d[i]>2*d[i+1]+1e-10:extra.append((axis[i]+axis[i+1])/2)
                if d[i+1]>2*d[i]+1e-10:extra.append((axis[i+1]+axis[i+2])/2)
            if not extra:break
            axis=np.unique(np.r_[axis,extra])
        assert all(np.any(axis==v) for v in b)
        assert max(np.max(np.diff(axis)[1:]/np.diff(axis)[:-1]),np.max(np.diff(axis)[:-1]/np.diff(axis)[1:]))<=2+1e-10
        axes.append(axis)
    return axes,bounds

def build_geometry(position,half,h,*,axes=None,electrode_layout=ELECTRODES):
    default_axes,bounds=graded_axes(position,half,h)
    if axes is None:
        axes=default_axes
    ax,ay,az=axes
    nx,ny,nz=[len(a)-1 for a in axes]
    z,y,x=np.meshgrid(az,ay,ax,indexing='ij');nodes=np.column_stack([x.ravel(),y.ravel(),z.ravel()]);del x,y,z
    k,j,i=np.indices((nz,ny,nx));base=(k*(nx+1)*(ny+1)+j*(nx+1)+i).ravel();del k,j,i
    dz=(nx+1)*(ny+1);offset=np.array([0,1,nx+2,nx+1,dz,dz+1,dz+nx+2,dz+nx+1])
    cubes=base[:,None]+offset;centers=(nodes[cubes[:,0]]+nodes[cubes[:,6]])/2
    volumes=np.prod(nodes[cubes[:,6]]-nodes[cubes[:,0]],axis=1)
    mids=np.where(centers[:,2]<0,2,1)
    mask=np.ones(len(centers),dtype=bool)
    for a,b in enumerate(bounds):mask&=(centers[:,a]>b[0])&(centers[:,a]<b[1])
    mids[mask]=3
    for mid,ex,ey in electrode_layout:
        e=(centers[:,0]>ex)&(centers[:,0]<ex+.5)&(centers[:,1]>ey)&(centers[:,1]<ey+.5)&(centers[:,2]>-1)&(centers[:,2]<.5)
        assert not np.any(e&mask),'Plate intersects electrode'
        mids[e]=mid
    material_volume={str(mid):float(volumes[mids==mid].sum()) for mid in range(1,8)}
    assert material_volume['3']==5 and all(material_volume[str(mid)]==.375 for mid in range(4,8))
    pattern=np.array([[0,1,2,6],[0,2,3,6],[0,3,7,6],[0,7,4,6],[0,4,5,6],[0,5,1,6]])
    elem=cubes[:,pattern].reshape(-1,4);material=np.repeat(mids,6);order=np.argsort(material,kind='stable');elem=elem[order];material=material[order]
    det=np.linalg.det(nodes[elem[:,1:]]-nodes[elem[:,0,None]])
    neg=det<0;elem[neg,0],elem[neg,1]=elem[neg,1].copy(),elem[neg,0].copy()
    assert np.min(abs(det))>0 and np.isclose(abs(det).sum()/6,(2*half)**3,rtol=1e-12)
    ranges=[]
    for mid in range(1,8):
        ids=np.flatnonzero(material==mid);ranges.append((int(ids[0])+1,int(ids[-1])+1,mid))
    electrodes={mid:np.unique(elem[material==mid]) for mid in range(4,8)}
    return dict(axes=axes,bounds=bounds,nodes=nodes,elem=elem,ranges=ranges,electrodes=electrodes,material_volume=material_volume,minimum_volume=float(abs(det).min()/6))

def material_tag(sigma):return ('s{:.0e}'.format(sigma)).replace('+','p').replace('-','m')

def model_name(position,sigma,h,half):return 'buried_effect_{}_{}_L{}_g{}'.format(position,material_tag(sigma),2*half,int(h*1000))

def write_model(geom,position,sigma,h,half,*,path=None,distance=20):
    name=model_name(position,sigma,h,half)
    if path is None:
        path=ROOT/'models'/name
    path.mkdir(parents=True,exist_ok=True)
    nodes,elem=geom['nodes'],geom['elem'];axes=geom['axes'];nxy=len(axes[0])*len(axes[1])
    with (path/'in.dat').open('w') as f:
        f.write(''.join('{:8d}'.format(v) for v in [len(nodes),len(elem),0,0])+'{:16.8E}\n'.format(1.))
        np.savetxt(f,(elem+1).reshape(-1,8),fmt='%8d',delimiter='');np.savetxt(f,nodes,fmt='%24.16E',delimiter='')
    props=[(1e-12,1),(.01,10),(sigma,10)]+[(1e3,1)]*4
    for fn,legacy in [('sin.dat',False),('thermo.dat',True)]:
        with (path/fn).open('w') as f:
            f.write(''.join('{:8d}'.format(v) for v in [0,7,7,nxy,len(axes[2])])+'\n')
            for row in geom['ranges']:f.write(''.join('{:8d}'.format(v) for v in row)+'\n')
            for s,er in props:f.write(''.join('{:16.8E}'.format(v) for v in [s]*3+([er,0] if legacy else [er*EPS0]*3))+'\n')
            f.write('{:8d}\n'.format(0))
    (path/'tmate.dat').write_text('{:4d}\n{:4d}{:12.5E}\n{:4d}{:12.5E}\n'.format(2,4,0.,5,1.))
    (path/'sina.dat.t').write_text('0\n1\n0\n')
    electrodes=geom['electrodes']
    with (path/'voltage_difference.dat').open('w') as f:
        f.write('{} {} receiver\n'.format(electrodes[6][0]+1,electrodes[7][0]+1))
        for mid in (6,7):
            for idx in electrodes[mid]:f.write('{} {} spread_{}_{}\n'.format(electrodes[mid][0]+1,idx+1,mid,idx+1))
    meta={'position':position,'position_label':POSITIONS[position]['label'],'sigma_S_m':sigma,'sigma_ratio_to_soil':sigma/.01,'plate_bounds_m':geom['bounds'],
          'domain_side_m':2*half,'input_output_center_distance_m':distance,'near_spacing_m':h,'nodes':len(nodes),'tetrahedra':len(elem),'volume_m3':(2*half)**3,
          'minimum_tet_volume_m3':geom['minimum_volume'],'material_volumes_m3':geom['material_volume'],'length_unit':'m','axis_coordinates_m':{a:v.tolist() for a,v in zip('xyz',axes)},
          'electrode_node_ids':{str(mid):(ids+1).tolist() for mid,ids in electrodes.items()},'properties_sigma_S_m_relative_epsilon':props}
    meta['input_sha256']={fn:hashlib.sha256((path/fn).read_bytes()).hexdigest() for fn in ['in.dat','sin.dat','thermo.dat','tmate.dat','sina.dat.t','voltage_difference.dat']}
    (path/'model.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    return name,meta

def run(position,sigma,h,half,geom,resume):
    predicted=model_name(position,sigma,h,half);dest=ROOT/'output'/predicted;meta_path=ROOT/'models'/predicted/'model.json'
    if resume and (dest/'study_result.json').exists():
        row=json.loads((dest/'study_result.json').read_text());m=json.loads(meta_path.read_text())
        for fn,sha in m['input_sha256'].items():assert hashlib.sha256((meta_path.parent/fn).read_bytes()).hexdigest()==sha
        assert 'last_solver_converged: yes' in (dest/'analysis_summary.txt').read_text()
        assert row['solver_sha256']==hashlib.sha256((OUT/'fem').read_bytes()).hexdigest()
        print('checked cache',predicted,flush=True);return row
    name,meta=write_model(geom,position,sigma,h,half);dest.mkdir(exist_ok=True)
    with (dest/'fortran_check.log').open('w') as f:subprocess.run([str(OUT/'check_fortran'),str(ROOT/'models'/name),str((2*half)**3)],stdout=f,stderr=subprocess.STDOUT,check=True)
    start=time.monotonic()
    with (dest/'run.log').open('w') as f:subprocess.run([str(OUT/'fem'),name],cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT,check=True)
    elapsed=time.monotonic()-start;text=(dest/'analysis_summary.txt').read_text();assert 'last_solver_converged: yes' in text
    monitors=read_monitors(text);r=monitors['receiver'];v=np.fromstring((dest/'tempa.dat001').read_text(),sep=' ')
    assert len(v)==meta['nodes'] and np.isfinite(v).all() and v.min()>=0 and v.max()<=1
    row={'model':name,'position':position,'position_label':meta['position_label'],'sigma_S_m':sigma,'sigma_ratio':sigma/.01,'h_m':h,'side_m':half*2,
         'nodes':meta['nodes'],'elements':meta['tetrahedra'],'minus_V':r[2],'plus_V':r[3],'difference_V':r[4],
         'electrode_max_deviation_V':max(abs(val[4]) for label,val in monitors.items() if label.startswith('spread')),'seconds':elapsed,
         'mesh_sha256':meta['input_sha256']['in.dat'],'solver_sha256':hashlib.sha256((OUT/'fem').read_bytes()).hexdigest()}
    (dest/'study_result.json').write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n');print(json.dumps(row,ensure_ascii=False),flush=True);return row

def save(rows):
    for row in rows:
        ref=next(r for r in rows if r['position']==row['position'] and r['h_m']==row['h_m'] and r['side_m']==row['side_m'] and r['sigma_S_m']==.01)
        assert ref['mesh_sha256']==row['mesh_sha256']
        row['baseline_V']=ref['difference_V'];row['change_uV']=1e6*(row['difference_V']-ref['difference_V']);row['change_percent']=100*(row['difference_V']/ref['difference_V']-1)
        row['common_mode_change_uV']=1e6*((row['plus_V']+row['minus_V'])/2-(ref['plus_V']+ref['minus_V'])/2)
    (OUT/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    with (OUT/'results.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');parser.add_argument('--coarse-only',action='store_true');args=parser.parse_args();OUT.mkdir(exist_ok=True)
    with (OUT/'build.log').open('w') as f:
        subprocess.run(['g++','-O2','-std=c++17','src/main.cpp','src/electrostatic_analyzer.cpp','-o',str(OUT/'fem')],cwd=str(ROOT),check=True,stdout=f,stderr=subprocess.STDOUT)
        subprocess.run(['gfortran','-O2','tools/check_buried_plate_fortran.f90','-o',str(OUT/'check_fortran')],cwd=str(ROOT),check=True,stdout=f,stderr=subprocess.STDOUT)
    rows=[]
    for position in POSITIONS:
        geom=build_geometry(position,192,.25)
        for sigma in ([.01]+[s for s in SIGMAS if s!=.01] if position=='center' else [.01,1e-4,1.]):
            rows.append(run(position,sigma,.25,192,geom,args.resume));save(rows)
        del geom
    # 横方向では低・高導電率の双方が同符号になったため、材質応答を追加確認。
    geom=build_geometry('side_plus',192,.25)
    for sigma in [1e-6,1e-3,1e-1,100.]:
        rows.append(run('side_plus',sigma,.25,192,geom,args.resume));save(rows)
    del geom
    if not args.coarse_only:
        extremes=[max((r for r in rows if r['sigma_S_m']==s),key=lambda r:abs(r['change_percent']))['position'] for s in [1e-4,1.]]
        selected=list(dict.fromkeys(['center']+extremes))
        for position in selected:
            geom=build_geometry(position,192,.125)
            for sigma in [.01,1e-4,1.]:rows.append(run(position,sigma,.125,192,geom,args.resume));save(rows)
            del geom
        # Check the outer boundary at the position with largest conductive effect.
        position=extremes[1];geom=build_geometry(position,384,.25)
        for sigma in [.01,1e-4,1.]:rows.append(run(position,sigma,.25,384,geom,args.resume));save(rows)
    print('Completed',len(rows),'analyses',flush=True)

if __name__=='__main__':main()
