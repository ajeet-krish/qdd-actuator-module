import json, os, math, re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset
import xml.etree.ElementTree as ET

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(REPO,'analysis','fea','results')
CFD = os.path.join(REPO,'analysis','cfd','results')
PLOTS = os.path.join(REPO,'analysis','plots')
REPORT = os.path.join(REPO,'analysis','report')
os.makedirs(PLOTS, exist_ok=True); os.makedirs(REPORT, exist_ok=True)
def jload(p): return json.load(open(p))
def jmaybe(p, default=None): return jload(p) if os.path.exists(p) else default

def read_vtu(path):
    root = ET.parse(path).getroot()
    pts = np.fromstring(root.find('.//Points/DataArray').text, sep=' ').reshape(-1,3)
    cd = {}
    cdnode = root.find('.//CellData')
    if cdnode is not None:
        for da in cdnode:
            name = da.attrib.get('Name')
            if not name: continue
            comps = int(da.attrib.get('NumberOfComponents','1'))
            arr = np.fromstring(da.text, sep=' ')
            cd[name] = arr.reshape(-1,comps) if comps>1 else arr
    cells = root.find('.//Cells')
    conn = np.fromstring(cells.find("DataArray[@Name='connectivity']").text, sep=' ', dtype=np.int64)
    offs = np.fromstring(cells.find("DataArray[@Name='offsets']").text, sep=' ', dtype=np.int64)
    return pts, cd, conn, offs

# ---------------- load all data ----------------
up = jmaybe(os.path.join(REPO,'analysis','thermal_upgrade_results.json'), {})
old = jmaybe(os.path.join(REPO,'analysis','results.json'), {})
natural = {v: jload(os.path.join(CFD, f'natural_{v}','summary.json')) for v in ('v1','v2')}
forced_slice = {}
for v in ('v1','v2'):
    for s in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
        p = os.path.join(CFD, f'forced_slice_{v}_{s:.1f}','summary.json')
        if os.path.exists(p): forced_slice[(v,s)] = jload(p)
forced3d = {}
forced3d_capped = {}
for v in ('v1','v2'):
    p = os.path.join(CFD, f'forced3d_{v}_2.0','summary.json')
    if os.path.exists(p): forced3d[v] = jload(p)
    p = os.path.join(CFD, f'forced3d_{v}_2.0_capped','summary.json')
    if os.path.exists(p): forced3d_capped[v] = jload(p)

housing = {}
for v in ('v1','v2'):
    housing[v] = {}
    for tag in ('lc1','lc2','lc2rev','ring_lc2'):
        p = os.path.join(RES, f'housing_{tag}_{v}.json')
        if os.path.exists(p): housing[v][tag] = jload(p)
carrier = {v: {} for v in ('v1','v2')}
for v in ('v1','v2'):
    for tag in ('torque50','lc1','lc2'):
        p = os.path.join(RES, f'carrier_{tag}_{v}.json')
        if os.path.exists(p): carrier[v][tag] = jload(p)
carrier_conv = {}
for mesh in ('coarse','med','fine'):
    carrier_conv[mesh] = {}
    for tag in ('torque50','lc2'):
        p = os.path.join(RES, f'carrier_conv_{mesh}_{tag}.json')
        if os.path.exists(p): carrier_conv[mesh][tag] = jload(p)
pin = {tag: jload(os.path.join(RES, f'pin_{tag}.json')) for tag in ('50nm','100nm') if os.path.exists(os.path.join(RES,f'pin_{tag}.json'))}
gear_old = {tag: jload(os.path.join(RES, f'gear_{tag}.json')) for tag in ('50nm','100nm') if os.path.exists(os.path.join(RES,f'gear_{tag}.json'))}
gear_fillet = {}
for preset in ('coarse','medium','fine'):
    gear_fillet[preset] = {}
    for tag in ('50nm','100nm'):
        p = os.path.join(RES, f'gear_filt_{preset}_{tag}.json')
        if os.path.exists(p): gear_fillet[preset][tag] = jload(p)

# fin efficiency from thermal radius results
def load_temps(d):
    b = open(os.path.join(d,'temperature_nodes.bin'),'rb').read()
    n = int(np.frombuffer(b,dtype='<u4',count=1,offset=0)[0])
    return np.frombuffer(b,dtype='<f4',count=n*4,offset=4).reshape(n,4)
fin_eff = {}
for v in ('v1','v2'):
    rmax = 0.046 if v=='v1' else 0.048
    for tag, folder in [('natural_conv','thermal_%s_natural_conv_25W'),('natural_rad','thermal_%s_natural_rad_25W'),('forced_2d','thermal_%s_forced2d_2.0ms_50W'),('forced_3d','thermal_%s_forced3d_2.0ms_50W')]:
        d = os.path.join(RES, folder % v)
        if not os.path.exists(os.path.join(d,'temperature_nodes.bin')): continue
        a = load_temps(d); x,y,z,T = a[:,0],a[:,1],a[:,2],a[:,3]
        r = np.hypot(x,y); Tc = T-273.15
        fin = (r>0.0423)&(r<=rmax+0.0003)&(z>=0.0082)&(z<=0.0212)
        base = (r>=0.0416)&(r<=0.0424)&(z>=0.0082)&(z<=0.0212)
        fin_eff[f'{v}_{tag}'] = {'t_fin_mean_c':float(Tc[fin].mean()),'t_base_mean_c':float(Tc[base].mean()),'eta_fin':float((Tc[fin].mean()-25)/max(Tc[base].mean()-25,1e-9))}

# sanity checks
g=9.81; beta=1/328.15; dT=60.0; nu_air=1.87e-5; alpha_air=2.65e-5; k_air=0.0283
elen = {}
for name,s in (('v1',0.00170),('v2',0.001325)):
    Ra=g*beta*dT*s**3/(nu_air*alpha_air)
    Nu=1/math.sqrt(576/Ra**2 + 2.873/math.sqrt(Ra))
    elen[name]={'gap_mm':s*1e3,'Ra_s':Ra,'Nu_s':Nu,'h_elenbaas_w_m2k':Nu*k_air/s}
elen['s_opt_mm']=2.714*(nu_air*alpha_air/(g*beta*dT))**0.25 * 1000.0
elen['h_ratio_v2_v1']=elen['v2']['h_elenbaas_w_m2k']/elen['v1']['h_elenbaas_w_m2k']
elen['cfd_fin_h_ratio_v2_v1']=natural['v2']['h_fin_w_m2k']/natural['v1']['h_fin_w_m2k']
m_mod=0.00125; z=18; r_s=m_mod*z/2; b=0.007; K_H=1.25; Y=0.308; Sy=850e6
def Ft(T): return (T/4/(3*r_s))*K_H
gear_sanity={}
for tag,T in (('50nm',50.0),('100nm',100.0)):
    ft=Ft(T); sig=ft/(b*m_mod*Y)
    fpin=2*ft; tau=fpin/(math.pi*0.008**2/4); Mb=fpin*0.0045; sb=32*Mb/(math.pi*0.008**3)
    ref = gear_fillet.get('fine',{}).get(tag) or gear_old.get(tag)
    if ref:
        gear_sanity[tag]={'torque_nm':T,'ft_n':ft,'lewis_bending_mpa':sig/1e6,
                          'fea_root_mpa':ref['max_von_mises_mpa'],'fea_over_lewis':ref['max_von_mises_mpa']/(sig/1e6),
                          'pin_load_n':fpin,'pin_shear_mpa':tau/1e6,'pin_bending_analytical_mpa':sb/1e6,
                          'pin_fea_max_vm_mpa':pin.get(tag,{}).get('max_von_mises_mpa',0)}
# torque calibration
Kt=0.132; R20=0.120; alpha_cu=0.00393; N=4; eta_g=0.95
R120=R20*(1+alpha_cu*100); c120=3*R120/(N*eta_g*Kt)**2
cal={'Kt_rms_nm_a':Kt,'R_ph_20_ohm':R20,'R_ph_120_ohm':R120,'N':N,'eta_g':eta_g,'c_120_w_per_nm2':c120}

# root sweep data
speeds=[0.0,0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0]
root_curves={'v1':{},'v2':{}}
for v in ('v1','v2'):
    r0 = up.get(f'{v}_root_natural_conv')
    if r0: root_curves[v][0.0] = r0
    for s in speeds[1:]:
        r3 = up.get(f'{v}_root_3dcal_{s:.1f}') or up.get(f'{v}_root_2d_{s:.1f}')
        r2 = up.get(f'{v}_root_2d_{s:.1f}')
        if r3: root_curves[v][s] = {'main':r3,'lower2d':r2}

# area reconciliation
area_rec = {}
for v in ('v1','v2'):
    tr = up.get(f'{v}_natural_conv_25W', {})
    cfd = natural[v]
    cfd_total = cfd['area_fin_m2']+cfd['area_barrel_m2']+cfd['area_cap_m2']
    fea_total_cm2 = tr.get('area_housing_external_total_cm2', 0)
    q_cfd = cfd['q_total_w']
    area_rec[v] = {
        'cfd_fin_area_cm2': cfd['area_fin_m2']*1e4,
        'cfd_total_envelope_area_cm2': cfd_total*1e4,
        'cfd_q_dT60_w': q_cfd,
        'fea_fin_sides_cm2': tr.get('area_fin_sides_cm2'),
        'fea_fin_tips_cm2': tr.get('area_fin_tips_cm2'),
        'fea_fin_total_cm2': tr.get('area_fin_total_cm2'),
        'fea_barrel_lugs_cm2': tr.get('area_barrel_lugs_cm2'),
        'fea_housing_end_cm2': tr.get('area_housing_end_cm2'),
        'fea_housing_external_total_cm2': fea_total_cm2,
        'fea_hidden_mating_excluded_cm2': tr.get('area_hidden_mating_excluded_cm2'),
        'omitted_encoder_cap_end_cm2': 72.96,
        'omitted_carrier_output_end_cm2': 36.47,
        'readme_fin_array_area_cm2': 120.479 if v=='v1' else 201.131,
        'readme_total_external_area_cm2': 211.364 if v=='v1' else 292.016,
        'implied_fea_q_dT60_area_ratio_w': q_cfd * (fea_total_cm2/(cfd_total*1e4)),
    }

results = {
    'project':'Hollow-Bore QDD Actuator Module CFD and FEA',
    'date':'2026-12-18',
    'thermal_upgrade': up,
    'natural_cfd': natural,
    'forced_slice_cfd': {f'{v}_{s:.1f}': forced_slice[(v,s)] for (v,s) in forced_slice},
    'forced3d_cfd': forced3d,
    'forced3d_capped_cfd': forced3d_capped,
    'fin_efficiency': fin_eff,
    'area_reconciliation': area_rec,
    'sanity_checks': {'elenbaas':elen,'gear_pin':gear_sanity},
    'torque_calibration': cal,
    'housing_fea': housing,
    'carrier_fea': carrier,
    'carrier_mesh_convergence': carrier_conv,
    'gear_fillet_fea': gear_fillet,
    'gear_sharp_fea': gear_old,
    'pin_fea': pin,
}
json.dump(results, open(os.path.join(REPO,'analysis','results.json'),'w'), indent=2)

# ---------------- plots ----------------
plt.rcParams.update({'font.size':9,'axes.grid':True,'grid.alpha':0.3})
colors={'v1':'#1f77b4','v2':'#d62728'}

# Plot 1 split natural and forced
fig, (axL, axR) = plt.subplots(1,2, figsize=(11,4.5))
pn=[5,10,15,25]; pf=[25,50,75]
for v in ('v1','v2'):
    lab=f'{v.upper()}'
    for tag,ls in (('conv','-'),('rad','--')):
        ys=[]; xs=[]
        for P in pn:
            key=f'{v}_natural_{tag}_{P}W'
            if key in up:
                xs.append(P); ys.append(up[key]['max_core_temp_c'])
        if xs: axL.plot(xs,ys,ls,marker='o' if tag=='conv' else '^',ms=4,color=colors[v],label=f'{lab} conv' if tag=='conv' else f'{lab} conv+rad')
axL.axhline(120,color='k',ls=':',lw=1.4); axL.text(13.5,124,'120 C limit',fontsize=7)
axL.set_xlim(4,26); axL.set_ylim(20,260)
axL.set_xlabel('Stator core loss (W)'); axL.set_ylabel('Peak stator core temperature (C)')
axL.set_title('Natural convection (5 to 25 W)')
axL.legend(fontsize=7,loc='upper left'); axL.grid(True,alpha=0.3)
for v in ('v1','v2'):
    xs=[];ys=[]
    for P in pf:
        key=f'{v}_forced2d_2.0ms_{P}W'
        if key in up:
            xs.append(P); ys.append(up[key]['max_core_temp_c'])
    if xs:
        axR.plot(xs,ys,'-o',color=colors[v],ms=4,label=f'{v.upper()} 2D vertical-slice estimate')

axR.axhline(120,color='k',ls=':',lw=1.4); axR.text(50,123,'120 C limit',fontsize=7)
axR.set_xlim(23,77); axR.set_ylim(60,180)
axR.set_xlabel('Stator core loss (W)'); axR.set_ylabel('Peak stator core temperature (C)')
axR.set_title('Forced crossflow at 2.0 m/s (2D vertical-slice estimate)')
axR.text(54.0,72.0,'2D vertical-slice conservative estimate\n(dead-cavity fin valleys)',fontsize=6.5,color='0.35')
axR.legend(fontsize=7,loc='upper left'); axR.grid(True,alpha=0.3)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'01_thermal_rating_curve.png'),dpi=300); plt.close(fig)

# Plot 2 exact root-found sweep (Path B primary 2D vertical-slice estimate)
fig, ax1 = plt.subplots(figsize=(7.4,4.8))
ax2 = ax1.twinx()
for v in ('v1','v2'):
    rths=[]; taus=[]; xs=[]
    r0 = root_curves[v].get(0.0)
    if r0:
        xs.append(0.0); rths.append(r0['Rth_120_c_per_w']); taus.append(r0['tau_cont_nm'])
    for s in speeds[1:]:
        r2 = up.get(f'{v}_root_2d_{s:.1f}')
        if r2:
            xs.append(s); rths.append(r2['Rth_120_c_per_w']); taus.append(r2['tau_cont_nm'])
    if xs:
        ax1.plot(xs,rths,'-o',color=colors[v],label=f'Rth {v.upper()} (2D slice estimate)')
        ax2.plot(xs,taus,'--s',color=colors[v],label=f'Torque {v.upper()} (2D slice estimate)')
ax1.set_xlabel('Ambient airspeed (m/s)'); ax1.set_ylabel('Rth at 120 C limit (C/W)')
ax2.set_ylabel('Continuous torque rating at 120 C (Nm)')
ax1.set_title('Exact 120 C root-found airflow sweep')
h1,l1=ax1.get_legend_handles_labels(); h2,l2=ax2.get_legend_handles_labels()
ax1.legend(h1+h2,l1+l2,loc='upper center',bbox_to_anchor=(0.5,-0.18),ncol=2,fontsize=6.5,frameon=False)
ax1.grid(True,alpha=0.3); ax2.grid(False)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'02_airflow_velocity_sweep.png'),dpi=300,bbox_inches='tight'); plt.close(fig)

# Plot 3 carrier trade
mass={'v1':81.54,'v2':78.22}
fig, ax1 = plt.subplots(figsize=(6.8,4.6))
ax2 = ax1.twinx()
xs=[mass['v1'],mass['v2']]
kt=[carrier[v]['torque50']['torsional_stiffness_nm_per_rad'] for v in ('v1','v2')]
stress=[carrier[v]['lc2']['max_von_mises_mpa'] for v in ('v1','v2')]
pocket=[carrier[v]['lc2']['pocket_web_max_von_mises_mpa'] for v in ('v1','v2')]
ax1.plot(xs,kt,'-o',color='#1f77b4',label='Torsional stiffness (torque-only)')
ax2.plot(xs,stress,'-s',color='#d62728',label='Peak von Mises, LC2')
ax2.plot(xs,pocket,':^',color='#ff7f0e',label='Pocket web, LC2')
for x,y in zip(xs,kt):
    ha = 'right' if x > 81.0 else 'left'
    off = (-6,6) if x > 81.0 else (6,6)
    ax1.annotate(f'{y/1e6:.3f} MNm/rad',(x,y),textcoords='offset points',xytext=off,ha=ha,fontsize=7)
for x,y in zip(xs,stress):
    ha = 'right' if x > 81.0 else 'left'
    off = (-6,-12) if x > 81.0 else (6,-12)
    ax2.annotate(f'{y:.1f} MPa',(x,y),textcoords='offset points',xytext=off,ha=ha,fontsize=7)
ax1.set_xlabel('Carrier mass (g)'); ax1.set_ylabel('Torsional stiffness (Nm/rad)')
ax2.set_ylabel('Peak von Mises stress (MPa)')
ax1.margins(x=0.18,y=0.12); ax2.margins(y=0.18)
ax1.set_xlim(77.4,82.3)
ax1.set_title('Carrier lightening trade', pad=24)
h1,l1=ax1.get_legend_handles_labels(); h2,l2=ax2.get_legend_handles_labels()
ax1.legend(h1+h2,l1+l2,loc='lower center',bbox_to_anchor=(0.5,1.00),ncol=3,fontsize=6.5,frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'03_carrier_lightening_trade.png'),dpi=300); plt.close(fig)

# Plot 4 left natural, right 3D horizontal mid-fin slice
fig, axes = plt.subplots(1,2, figsize=(11.5,4.8))
ax = axes[0]
d = np.load(os.path.join(CFD,'natural_v2','fields.npz'))
u,v,th,solid,x,z = d['u'],d['v'],d['theta'],d['solid'],d['x'],d['z']
T = 25 + th*60; Tplot=np.ma.masked_where(solid==1,T)
Xm=x*1e3; Zm=z*1e3
im=ax.pcolormesh(Xm,Zm,Tplot,shading='auto',cmap='inferno',vmin=25,vmax=85)
ax.contourf(Xm,Zm,solid,levels=[0.5,1.5],colors=['0.78'],alpha=0.95)
step=2; xs=np.linspace(Xm[0],Xm[-1],len(Xm[::step])); zs=np.linspace(Zm[0],Zm[-1],len(Zm[::step]))
us=np.ma.masked_where(solid[::step,::step]==1,u[::step,::step].astype(float)); vs=np.ma.masked_where(solid[::step,::step]==1,v[::step,::step].astype(float))
ax.streamplot(xs,zs,us,vs,color='white',linewidth=0.4,density=1.0,arrowsize=0.55)
ax.set_xlim(35,90); ax.set_ylim(-10,65); ax.set_aspect('equal')
ax.set_xlabel('r (mm)'); ax.set_ylabel('z (mm)'); ax.set_title('V2 natural convection (axisymmetric r-z)',fontsize=9); ax.grid(False)
cb=fig.colorbar(im,ax=ax,fraction=0.045,pad=0.02); cb.set_label('Temperature (C)')
ax = axes[1]
slicep = os.path.join(CFD,'forced3d_v2_2.0_capped','midfin_slice.npz')
if os.path.exists(slicep):
    d=np.load(slicep)
    x=d['x']*1e3; y=d['y']*1e3; th=d['theta']; solid=d['solid']; u=d['u']; v=d['v']
    Xm,Ym=np.meshgrid(x,y,indexing='xy')
    T=25+th*60; Tp=np.ma.masked_where(solid==1,T)
    im=ax.pcolormesh(Xm,Ym,Tp,shading='auto',cmap='inferno',vmin=25,vmax=85)
    ax.contourf(Xm,Ym,solid,levels=[0.5,1.5],colors=['0.78'],alpha=0.95)
    st=3; xs=np.linspace(x[0],x[-1],len(x[::st])); ys=np.linspace(y[0],y[-1],len(y[::st]))
    us=np.ma.masked_where(solid[::st,::st]==1,u[::st,::st].astype(float)); vs=np.ma.masked_where(solid[::st,::st]==1,v[::st,::st].astype(float))
    ax.streamplot(xs,ys,us,vs,color='white',linewidth=0.45,density=1.2,arrowsize=0.6)
    ax.set_aspect('equal'); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)')
    ax.set_title('V2 forced 3D, 2.0 m/s, mid-fin x-y slice (capped solid interior)',fontsize=9); ax.grid(False)
    cb=fig.colorbar(im,ax=ax,fraction=0.045,pad=0.02); cb.set_label('Temperature (C)')
else:
    ax.text(0.5,0.5,'3D slice not available',ha='center')
fig.suptitle('Fin array temperature contours and streamlines',fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'04_fin_array_temperature_streamlines.png'),dpi=300); plt.close(fig)

# Plot 5 smooth carrier surface contour (top-facing exterior faces, hidden-face culled, capped 0-50 MPa)
pts, cd, conn, offs = read_vtu(os.path.join(RES,'carrier_lc2_v2.vtu'))
vm = cd['VonMises']/1e6
nc = len(offs)
faces = {}
for i in range(nc):
    s0 = 0 if i==0 else offs[i-1]; s1 = offs[i]
    c = conn[s0:s1]
    corners = c[:4] if len(c)>=10 else c[:3]
    if len(corners) == 4:
        for f in [(0,1,2),(0,1,3),(0,2,3),(1,2,3)]:
            tri = tuple([int(corners[f[0]]),int(corners[f[1]]),int(corners[f[2]])])
            key = tuple(sorted(tri))
            if key in faces: faces[key]['count'] += 1
            else: faces[key] = {'count':1,'tri':tri,'vm':vm[i]}
cand=[]
for key,info in faces.items():
    if info['count'] != 1: continue
    tri = info['tri']
    p0,p1,p2 = pts[tri[0]],pts[tri[1]],pts[tri[2]]
    c = (p0+p1+p2)/3.0
    if c[2] < 0.0335 or np.hypot(c[0],c[1]) > 0.032: continue
    n = np.cross(p1-p0, p2-p0)
    if n[2] < 0: tri = (tri[0],tri[2],tri[1]); n=-n
    if n[2] <= 0.92*np.linalg.norm(n): continue
    cand.append({'tri':tri,'vm':info['vm'],'z':float(c[2]),'c':c})

def _covered(x, y, tris_arr):
    if len(tris_arr)==0: return False
    a=pts[tris_arr[:,0],:2]; b=pts[tris_arr[:,1],:2]; c=pts[tris_arr[:,2],:2]
    v0=b-a; v1=c-a; v2=np.array([x,y])[None,:]-a
    den=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]
    good=np.abs(den)>1e-18
    u=np.zeros(len(den)); v=np.zeros(len(den))
    u[good]=(v2[good,0]*v1[good,1]-v1[good,0]*v2[good,1])/den[good]
    v[good]=(v0[good,0]*v2[good,1]-v2[good,0]*v0[good,1])/den[good]
    return bool(np.any(good & (u>=0) & (v>=0) & (u+v<=1.0)))

# drop lower-level triangles fully hidden behind higher exterior triangles in top view
kept=[]
for i,td in enumerate(cand):
    higher=np.array([o['tri'] for o in cand if o['z'] > td['z']+0.0005])
    if len(higher)>0:
        tri=td['tri']
        pts_test=[td['c'][:2]] + [pts[tri[k],:2] for k in range(3)]
        if all(_covered(q[0],q[1],higher) for q in pts_test):
            continue
    kept.append(td)
cand=kept
tris=np.array([td['tri'] for td in cand],dtype=int); fcol=np.array([td['vm'] for td in cand])
# vertex-averaged stress on visible skin for smoother shading
vsum=np.zeros(len(pts)); vcnt=np.zeros(len(pts))
for t,val in zip(tris,fcol):
    for nid in t: vsum[nid]+=val; vcnt[nid]+=1
vavg=np.zeros(len(pts)); nz=vcnt>0; vavg[nz]=vsum[nz]/vcnt[nz]
tri_obj=mtri.Triangulation(pts[:,0]*1e3, pts[:,1]*1e3, tris)
fig, ax = plt.subplots(figsize=(6.0,5.2))
tpc=ax.tripcolor(tri_obj, np.clip(vavg,0,50), cmap='turbo', shading='gouraud', vmin=0, vmax=50)
ax.set_aspect('equal'); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)')
ax.set_title('V2 carrier pocket-web von Mises, LC2\n(color capped 0 to 50 MPa; pin-bore peak 68.6 MPa)', fontsize=9)
cb=fig.colorbar(tpc,ax=ax); cb.set_label('von Mises (MPa)')
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'05_carrier_pocket_von_mises.png'),dpi=300); plt.close(fig)

# Plot 6 filleted gear contour + inset
gear_vtu = os.path.join(RES,'gear_filt_fine_100nm.vtu')
if not os.path.exists(gear_vtu): gear_vtu = os.path.join(RES,'gear_100nm.vtu')
pts, cd, conn, offs = read_vtu(gear_vtu)
vm = cd['VonMises']/1e6
nc = len(offs)
conn_list=[]
for i in range(nc):
    s0=0 if i==0 else offs[i-1]; s1=offs[i]
    conn_list.append(conn[s0:s1])
if all(len(c)==3 for c in conn_list):
    tris=np.array(conn_list,dtype=int)
else:
    tris=np.array([c[:3] for c in conn_list],dtype=int)
vsum=np.zeros(len(pts)); vcnt=np.zeros(len(pts))
for t,val in zip(tris,vm):
    for nid in t: vsum[nid]+=val; vcnt[nid]+=1
vavg=np.zeros(len(pts)); nz=vcnt>0; vavg[nz]=vsum[nz]/vcnt[nz]
tri_obj=mtri.Triangulation(pts[:,0]*1e3, pts[:,1]*1e3, tris)
fig, ax = plt.subplots(figsize=(6.6,5.2))
tpc=ax.tripcolor(tri_obj, vavg, cmap='turbo', shading='gouraud')
cb=fig.colorbar(tpc,ax=ax); cb.set_label('von Mises (MPa)')
ax.set_aspect('equal'); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)')
ax.set_title('Filleted planet tooth sector (r_f = 0.375 mm), von Mises at 100 Nm\nnodal-averaged contour; element peak 602.5 MPa', fontsize=9)
gj = jmaybe(os.path.join(RES,'gear_filt_fine_100nm.json'), {})
wx = gj.get('worst_x_mm', 9.8); wy = gj.get('worst_y_mm', 0.9)
ax.plot([wx],[wy],'k+',ms=8,mew=1.2)
# inset around tensile root fillet
a = inset_axes(ax, width='38%', height='38%', loc='upper right', borderpad=0.8)
a.tripcolor(tri_obj, vavg, cmap='turbo', shading='gouraud')
a.set_xlim(wx-1.4, wx+1.4); a.set_ylim(wy-1.4, wy+1.4)
a.set_aspect('equal'); a.tick_params(labelsize=5); a.grid(False)
a.set_title('root fillet zoom', fontsize=6)
for s in a.spines.values(): s.set_edgecolor('k')
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'06_gear_tooth_root_stress.png'),dpi=300); plt.close(fig)
print('plots and results.json done')
