#!/usr/bin/env python3
"""Create viewt's tetra.dat from the actual FEM mesh and material ranges."""
from pathlib import Path
import argparse
import json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def prepare(path):
    with (path/'in.dat').open() as f:
        hdr=f.readline().split(); nn,ne=map(int,hdr[:2]); data=np.fromstring(f.read(),sep=' ')
    elem=data[:4*ne].astype(np.int64).reshape(ne,4)
    xyz=data[4*ne:].reshape(nn,3)
    rows=(path/'sin.dat').read_text().splitlines(); nb,nr,nm=map(int,rows[0].split()[:3])
    ranges=[tuple(map(int,row.split())) for row in rows[1+nb:1+nb+nr]]
    faces=[]; counts=[]
    for start,end,mid in ranges:
        tet=elem[start-1:end]
        tri=tet[:,[[1,2,3],[0,3,2],[0,1,3],[0,2,1]]].reshape(-1,3)
        _,index,count=np.unique(np.sort(tri,axis=1),axis=0,return_index=True,return_counts=True)
        boundary=tri[index[count==1]]
        assert np.all((count==1)|(count==2))
        faces.append(boundary); counts.append(len(boundary))
    def ints(f,values,width=8): f.write(''.join(('{:'+str(width)+'d}').format(int(v)) for v in values)+'\n')
    with (path/'tetra.dat').open('w') as f:
        ints(f,[nm,nm,nn,ne,sum(counts),0,0])
        for (start,end,mid),count in zip(ranges,counts): ints(f,[mid,1,end-start+1,count,0,0])
        for start,end,mid in ranges: ints(f,[start,end,mid])
        for boundary in faces:
            p=xyz[boundary-1]
            normals=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            normals/=np.linalg.norm(normals,axis=1)[:,None]
            edges=boundary[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
            _,inverse=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True)
            sums=np.zeros((inverse.max()+1,3))
            np.add.at(sums,inverse,np.repeat(normals,3,axis=0))
            sharp=(np.sum(sums*sums,axis=1)<3.9)[inverse].reshape(-1,3)
            for tri,flags in zip(boundary,sharp):
                f.write(''.join('{:8d}'.format(int(v)) for v in tri)+''.join('{:2d}'.format(int(v)) for v in flags)+'\n')
    (path/'viewt.init').write_text('')
    import re
    template=(ROOT/'tools/buried_plate_viewt.location.template').read_text()
    meta={}
    context_scale=.045; internal_scale=.12
    if (path/'model.json').exists():
        meta=json.loads((path/'model.json').read_text())
        if 'domain_side_m' in meta:
            context_scale=.576/meta['domain_side_m']
            internal_scale=.9/meta['input_output_center_distance_m']
    for mode in ['internal','context','potential','section']:
        state=template
        for key,value in [('Nmat','7'),('Scale',str(context_scale if mode=='context' else internal_scale)),('O','0 0 0'),('R','30 -25 -30'),('M','0 0 0'),('MaxFlux','1'),('MinFlux','0')]:
            state=re.sub(r'^'+key+r' +\=.+$',key+' = '+value,state,flags=re.M)
        if mode=='section':
            state=re.sub(r'^R +\=.+$','R = 0 0 0',state,flags=re.M)
            state=re.sub(r'^CutMode +\=.+$','CutMode = 3',state,flags=re.M)
            state=re.sub(r'^CutValue +\=.+$','CutValue = -0.9',state,flags=re.M)
        start=state.index('Fview,Color,'); end=state.index('Fshowfaces',start)
        rows=['Fview,Color,Finmen,Fmesh,Fgaikei,Fpolycut,Fvector,Fscalar =']
        for mid in range(1,8):
            visible=int(mid>=3 or mode=='context' or (mode=='section' and mid==2))
            # Suppress the fictitious plate region in the homogeneous baseline.
            if mid==3 and ('none' in path.name or meta.get('sigma_S_m')==.01) and mode!='section': visible=0
            fill=int(mid>=3); mesh=int(mid>=3); contour=int((mode=='potential' and mid>=3) or mode=='section')
            rows.append('{} {} {} {} 1 0 0 {}'.format(visible,{1:10,2:4,3:3,4:0,5:0,6:16,7:16}[mid],fill,mesh,contour))
        state=state[:start]+'\n'.join(rows)+'\n'+state[end:]
        (path/('viewt_'+mode+'.location')).write_text(state)
    print('{}: {} nodes, {} elements, {} surface triangles'.format(path.name,nn,ne,sum(counts)))

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('model',nargs='?'); args=parser.parse_args()
    paths=[ROOT/'models'/args.model] if args.model else sorted((ROOT/'models').glob('buried_plate_*'))
    for path in paths: prepare(path)
