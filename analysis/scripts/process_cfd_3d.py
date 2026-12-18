import numpy as np, json, struct, os, sys, glob
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K_AIR = 0.0261

def read_theta(path):
    b = open(path,'rb').read()
    assert b[:4] == b'T3D1'
    nx, ny, nz = struct.unpack_from('<III', b, 4)
    data = np.frombuffer(b, dtype='<f4', count=nx*ny*nz, offset=16).reshape(nz, ny, nx)
    return nx, ny, nz, data

def read_snapshot_parts(path):
    with open(path,'rb') as f:
        head=f.read(24)
        assert head[:4]==b'V3D1'
        nx,ny,nz=struct.unpack_from('<III',head,4)
        n=nx*ny*nz
        f.seek(24+6*n*4)
        solid=np.frombuffer(f.read(n),dtype='u1',count=n).copy()
    return nx,ny,nz,solid

def analyze(case_path, res_dir):
    case=json.load(open(case_path)); meta=json.load(open(os.path.join(res_dir,'meta.json')))
    nx,ny,nz,theta=read_theta(os.path.join(res_dir,'theta_3d.bin'))
    nx2,ny2,nz2,solid=read_snapshot_parts(os.path.join(res_dir,'snapshot_3d.bin'))
    assert (nx,ny,nz)==(nx2,ny2,nz2)
    dx=case['grid']['lx']/nx
    t=case['thermal']; Tamb=t['ambient_temp']; Twall=t['wall_temp']; dTref=t['delta_t_ref']
    ox=-(-0.070); oy=0.0; oz=-(-0.004)
    # recover offsets from case geometry kind offset
    off=case['geometry'][0]['kind']['MeshFile']['offset']; ox,oy,oz=off
    th=theta.reshape(nz,ny,nx); sol=solid.reshape(nz,ny,nx)
    x=(np.arange(nx)+0.5)*dx - ox; y=(np.arange(ny)+0.5)*dx - oy; z=(np.arange(nz)+0.5)*dx - oz
    X,Y,Z=np.meshgrid(x,y,z,indexing='ij')  # shape nx,ny,nz? careful match sol shape nz,ny,nx
    # We'll work with sol[z,y,x] shape and build coords per direction explicitly.
    r_fin = 0.048 if 'v2' in case_path else 0.046
    stats={k:{'area':0.0,'q':0.0} for k in ('fin','barrel','cap')}
    def accumulate(mask, th_fluid, rface, zface, is_horizontal_z):
        if not np.any(mask): return
        Tcell = Tamb + th_fluid[mask].astype(np.float64)*dTref
        qflux = K_AIR*(Twall - Tcell)/(0.5*dx)
        area = dx*dx*np.ones_like(qflux)
        q = qflux*area
        rr = rface[mask] if np.ndim(rface)>0 else np.full_like(q, rface)
        zz = zface[mask] if np.ndim(zface)>0 else np.full_like(q, zface)
        if is_horizontal_z:
            ext = ((zz >= 0.0075) & (zz <= 0.0215) & (rr > 0.0416)) | \
                  ((zz < 0.0062) & (rr > 0.0068) & (rr < 0.0450)) | \
                  ((zz > 0.0360) & (rr > 0.0068) & (rr < 0.0430))
        else:
            ext = (zz > 0.0075) & (zz < 0.0372) & (rr > 0.0416)
        fin = ext & (zz>=0.0080)&(zz<=0.0212)&(rr>0.0415)
        if is_horizontal_z:
            isfin = fin
        else:
            isfin = fin & ((rr > r_fin - 0.0008) | (rr > 0.04215))
        cap = ext & (~isfin) & ((zz <= 0.0082) | (zz >= 0.0368))
        barrel = ext & ~(isfin | cap)
        for name,m in (('fin',isfin),('barrel',barrel),('cap',cap)):
            stats[name]['area'] += float(area[m].sum())
            stats[name]['q'] += float(q[m].sum())
    # Direction +x: fluid cell ix, solid neighbor ix+1
    sf=sol[:,:,:-1]; sn=sol[:,:,1:]; thr=th[:,:,:-1]
    mask=(sf==0)&(sn==1)
    rface=np.sqrt((x[:-1]+0.5*dx)[None,None,:]**2 + y[None,:,None]**2)
    zface=z[:,None,None]*np.ones((1,ny,1))
    rface=np.broadcast_to(rface, mask.shape); zface=np.broadcast_to(zface, mask.shape)
    accumulate(mask, thr, rface, zface, False)
    # Direction -x: fluid ix, solid neighbor ix-1
    sf=sol[:,:,1:]; sn=sol[:,:,:-1]; thr=th[:,:,1:]
    mask=(sf==0)&(sn==1)
    rface=np.sqrt((x[1:]-0.5*dx)[None,None,:]**2 + y[None,:,None]**2)
    zface=z[:,None,None]*np.ones((1,ny,1))
    rface=np.broadcast_to(rface, mask.shape); zface=np.broadcast_to(zface, mask.shape)
    accumulate(mask, thr, rface, zface, False)
    # +y: fluid iy, solid neighbor iy+1
    sf=sol[:,:-1,:]; sn=sol[:,1:,:]; thr=th[:,:-1,:]
    mask=(sf==0)&(sn==1)
    rface=np.sqrt(x[None,None,:]**2 + (y[:-1]+0.5*dx)[None,:,None]**2)
    zface=np.broadcast_to(z[:,None,None], mask.shape)
    rface=np.broadcast_to(rface, mask.shape)
    accumulate(mask, thr, rface, zface, False)
    # -y
    sf=sol[:,1:,:]; sn=sol[:,:-1,:]; thr=th[:,1:,:]
    mask=(sf==0)&(sn==1)
    rface=np.sqrt(x[None,None,:]**2 + (y[1:]-0.5*dx)[None,:,None]**2)
    zface=np.broadcast_to(z[:,None,None], mask.shape)
    rface=np.broadcast_to(rface, mask.shape)
    accumulate(mask, thr, rface, zface, False)
    # +z: fluid iz, solid iz+1 (horizontal face at z center +0.5dx)
    sf=sol[:-1,:,:]; sn=sol[1:,:,:]; thr=th[:-1,:,:]
    mask=(sf==0)&(sn==1)
    rface=np.sqrt(x[None,None,:]**2 + y[None,:,None]**2)
    rface=np.broadcast_to(rface, mask.shape)
    zface=np.broadcast_to((z[:-1]+0.5*dx)[:,None,None], mask.shape)
    accumulate(mask, thr, rface, zface, True)
    # -z
    sf=sol[1:,:,:]; sn=sol[:-1,:,:]; thr=th[1:,:,:]
    mask=(sf==0)&(sn==1)
    rface=np.sqrt(x[None,None,:]**2 + y[None,:,None]**2)
    rface=np.broadcast_to(rface, mask.shape)
    zface=np.broadcast_to((z[1:]-0.5*dx)[:,None,None], mask.shape)
    accumulate(mask, thr, rface, zface, True)
    hreg={k:(stats[k]['q']/(stats[k]['area']*(Twall-Tamb)) if stats[k]['area']>0 else 0.0) for k in stats}
    asum=sum(stats[k]['area'] for k in stats); qsum=sum(stats[k]['q'] for k in stats)
    # flux history drift over final 1000 steps
    fh=meta.get('flux_history',[])
    drift=None
    if fh:
        final_step=fh[-1]['step']; qfinal=fh[-1]['q_surface_proxy_w']
        target=final_step-1000
        ref=min(fh, key=lambda d: abs(d['step']-target))
        drift=100.0*(qfinal-ref['q_surface_proxy_w'])/abs(ref['q_surface_proxy_w'])
    # mid-fin horizontal slice for plot (V2/V1 mid-gap near z=0.0162)
    z_slice_phys = 0.01621
    k=int(round((z_slice_phys+oz)/dx - 0.5)); k=max(0,min(nz-1,k))
    th_slice=th[k].copy(); sol_slice=sol[k].copy()
    # read u,v slice from snapshot binary
    with open(os.path.join(res_dir,'snapshot_3d.bin'),'rb') as f:
        n=nx*ny*nz
        f.seek(24)
        u=np.frombuffer(f.read(4*n),dtype='<f4',count=n)
        v=np.frombuffer(f.read(4*n),dtype='<f4',count=n)
    u_slice=u.reshape(nz,ny,nx)[k].copy(); v_slice=v.reshape(nz,ny,nx)[k].copy()
    X2,Y2=np.meshgrid(x,y,indexing='xy')
    np.savez_compressed(os.path.join(res_dir,'midfin_slice.npz'), theta=th_slice.astype(np.float32),
                        u=u_slice.astype(np.float32), v=v_slice.astype(np.float32), solid=sol_slice,
                        x=x.astype(np.float32), y=y.astype(np.float32), z_slice_phys=z[k])
    out={'id':case['id'],'nx':nx,'ny':ny,'nz':nz,'dx_m':dx,'steps':meta.get('steps_completed'),
         'h_fin_w_m2k':hreg['fin'],'h_barrel_w_m2k':hreg['barrel'],'h_cap_w_m2k':hreg['cap'],
         'h_area_mean_w_m2k':qsum/(asum*(Twall-Tamb)) if asum>0 else 0,
         'area_fin_m2':stats['fin']['area'],'area_barrel_m2':stats['barrel']['area'],'area_cap_m2':stats['cap']['area'],
         'q_fin_w':stats['fin']['q'],'q_barrel_w':stats['barrel']['q'],'q_cap_w':stats['cap']['q'],'q_total_w':qsum,
         'flux_drift_pct_final_1000':drift,'max_speed_lattice':meta.get('max_speed'),
         'midfin_slice_z_mm':float(z[k]*1e3),'wall_temp_c':Twall-273.15,'ambient_c':Tamb-273.15,
         'meta':meta}
    json.dump(out, open(os.path.join(res_dir,'summary.json'),'w'), indent=2)
    return out

if __name__=='__main__':
    for v in ('v1','v2'):
        cp=os.path.join(REPO,'analysis','cfd','cases',f'forced3d_{v}_2.0.json')
        for suffix in ('','_capped'):
            rd=os.path.join(REPO,'analysis','cfd','results',f'forced3d_{v}_2.0{suffix}')
            if os.path.exists(os.path.join(rd,'theta_3d.bin')):
                r=analyze(cp,rd)
                print(v, suffix or 'legacy', {k:round(r[k],3) if isinstance(r[k],float) else r[k] for k in ['h_fin_w_m2k','h_barrel_w_m2k','h_cap_w_m2k','h_area_mean_w_m2k','area_fin_m2','area_barrel_m2','area_cap_m2','q_total_w','flux_drift_pct_final_1000']})
