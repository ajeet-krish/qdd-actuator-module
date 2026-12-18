import json, os, math, re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import xml.etree.ElementTree as ET

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(REPO, 'analysis', 'fea', 'results')
CFD = os.path.join(REPO, 'analysis', 'cfd', 'results')
PLOTS = os.path.join(REPO, 'analysis', 'plots')
REPORT = os.path.join(REPO, 'analysis', 'report')
os.makedirs(PLOTS, exist_ok=True); os.makedirs(REPORT, exist_ok=True)

def jload(p):
    return json.load(open(p))

def read_vtu(path):
    root = ET.parse(path).getroot()
    pts_da = root.find('.//Points/DataArray')
    pts = np.fromstring(pts_da.text, sep=' ').reshape(-1, 3)
    cell_data = {}
    cd = root.find('.//CellData')
    if cd is not None:
        for da in cd:
            name = da.attrib.get('Name')
            if name:
                comps = int(da.attrib.get('NumberOfComponents', '1'))
                arr = np.fromstring(da.text, sep=' ')
                cell_data[name] = arr.reshape(-1, comps) if comps > 1 else arr
    cells = root.find('.//Cells')
    conn = np.fromstring(cells.find("DataArray[@Name='connectivity']").text, sep=' ', dtype=np.int64)
    offs = np.fromstring(cells.find("DataArray[@Name='offsets']").text, sep=' ', dtype=np.int64)
    return pts, cell_data, conn, offs

# ---------------- gather data ----------------
natural = {v: jload(os.path.join(CFD, f'natural_{v}', 'summary.json')) for v in ('v1','v2')}
forced_slice = {}
for v in ('v1','v2'):
    for s in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
        p = os.path.join(CFD, f'forced_slice_{v}_{s:.1f}', 'summary.json')
        if os.path.exists(p):
            forced_slice[(v,s)] = jload(p)

thermal = {}
for v in ('v1','v2'):
    for reg, folder in [('natural','thermal_%s_natural_%dW'), ('forced','thermal_%s_forced_2.0ms_%dW')]:
        for P in (25,50,75):
            d = os.path.join(RES, folder % (v, P))
            fp = os.path.join(d, 'thermal_result.json')
            if os.path.exists(fp):
                thermal[(v, reg, P)] = jload(fp)
sweep = {}
for v in ('v1','v2'):
    for P in ('50',):
        d = os.path.join(RES, f'thermal_{v}_natural_50W')
        if os.path.exists(os.path.join(d,'thermal_result.json')):
            sweep[(v,0.0)] = jload(os.path.join(d,'thermal_result.json'))
    for s in (0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0):
        d = os.path.join(RES, f'thermal_{v}_forced_{s:.1f}ms_50W')
        if os.path.exists(os.path.join(d,'thermal_result.json')):
            sweep[(v,s)] = jload(os.path.join(d,'thermal_result.json'))

def load_thermal_temps(v, reg):
    if reg == 'natural':
        d = os.path.join(RES, f'thermal_{v}_natural_50W')
    else:
        d = os.path.join(RES, f'thermal_{v}_forced_2.0ms_50W')
    b = open(os.path.join(d,'temperature_nodes.bin'),'rb').read()
    n = int(np.frombuffer(b, dtype='<u4', count=1, offset=0)[0])
    return np.frombuffer(b, dtype='<f4', count=n*4, offset=4).reshape(n,4)

# fin efficiency
fin_eff = {}
for v in ('v1','v2'):
    rmax = 0.046 if v == 'v1' else 0.048
    for reg in ('natural','forced'):
        a = load_thermal_temps(v, reg)
        x,y,z,T = a[:,0],a[:,1],a[:,2],a[:,3]
        r = np.hypot(x,y); Tc = T - 273.15
        fin = (r > 0.0423) & (r <= rmax+0.0003) & (z >= 0.0082) & (z <= 0.0212)
        base = (r >= 0.0416) & (r <= 0.0424) & (z >= 0.0082) & (z <= 0.0212)
        tf = float(Tc[fin].mean()); tb = float(Tc[base].mean())
        fin_eff[(v,reg)] = {'t_fin_mean_c': tf, 't_base_mean_c': tb, 'eta_fin': (tf-25.0)/max(tb-25.0,1e-9)}

housing = {v: {lc: jload(os.path.join(RES, f'housing_{lc}_{v}.json')) for lc in ('lc1','lc2')} for v in ('v1','v2')}
carrier = {v: {tag: jload(os.path.join(RES, f'carrier_{tag}_{v}.json')) for tag in ('torque50','lc1','lc2')} for v in ('v1','v2')}
pin = {tag: jload(os.path.join(RES, f'pin_{tag}.json')) for tag in ('50nm','100nm')}
gear = {tag: jload(os.path.join(RES, f'gear_{tag}.json')) for tag in ('50nm','100nm')}

# ---------------- analytical sanity checks ----------------
# Elenbaas compact correlation for symmetric isothermal vertical plates
g = 9.81; beta = 1.0/328.15; dT = 60.0; nu_air = 1.87e-5; alpha_air = 2.65e-5; k_air = 0.0283
elenbaas = {}
for name, s in (('v1', 0.00170), ('v2', 0.001325)):
    Ra_s = g*beta*dT*s**3/(nu_air*alpha_air)
    Nu_s = 1.0/math.sqrt(576.0/(Ra_s**2) + 2.873/math.sqrt(Ra_s))
    h_elen = Nu_s*k_air/s
    elenbaas[name] = {'gap_mm': s*1e3, 'Ra_s': Ra_s, 'Nu_s': Nu_s, 'h_elenbaas_w_m2k': h_elen}
s_opt = 2.714*(nu_air*alpha_air/(g*beta*dT))**0.25
elenbaas['s_opt_mm'] = s_opt*1e3
elenbaas['h_ratio_v2_v1'] = elenbaas['v2']['h_elenbaas_w_m2k']/elenbaas['v1']['h_elenbaas_w_m2k']
elenbaas['cfd_fin_h_ratio_v2_v1'] = natural['v2']['h_fin_w_m2k']/natural['v1']['h_fin_w_m2k']

# Lewis / AGMA tooth root check
m_mod = 0.00125; z = 18; r_s = m_mod*z/2.0; b = 0.007; K_H = 1.25; Y_lewis = 0.308; Sy_4340 = 850e6
def gear_ft(T_out):
    T_sun = T_out/4.0
    return (T_sun/(3.0*r_s))*K_H
sanity = {}
for T_out, tag in ((50.0,'50nm'), (100.0,'100nm')):
    Ft = gear_ft(T_out)
    sigma_lewis = Ft/(b*m_mod*Y_lewis)
    F_pin = 2.0*Ft
    pin_area = math.pi*(0.008**2)/4.0
    tau_pin = F_pin/pin_area
    lever = 0.0045
    M_pin = F_pin*lever
    sigma_bend = 32.0*M_pin/(math.pi*0.008**3)
    sanity[tag] = {
        'torque_nm': T_out, 'ft_n': Ft, 'lewis_bending_mpa': sigma_lewis/1e6,
        'fea_root_mpa': gear[tag]['max_von_mises_mpa'],
        'fea_over_lewis': gear[tag]['max_von_mises_mpa']/(sigma_lewis/1e6),
        'pin_load_n': F_pin, 'pin_shear_mpa': tau_pin/1e6,
        'pin_bending_analytical_mpa': sigma_bend/1e6,
        'pin_fea_max_vm_mpa': pin[tag]['max_von_mises_mpa'],
    }

# torque-loss calibration
Kt = 0.132; R_ph20 = 0.120; alpha_cu = 0.00393; N_gear = 4.0; eta_gear = 0.95
R_ph120 = R_ph20*(1.0 + alpha_cu*(120.0-20.0))
c120 = 3.0*R_ph120/(N_gear*eta_gear*Kt)**2
torque_cal = {'Kt_rms_nm_a':Kt,'R_ph_20_ohm':R_ph20,'R_ph_120_ohm':R_ph120,'N':N_gear,'eta_g':eta_gear,'c_120_w_per_nm2':c120}
speeds = [0.0,0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0]
torque_sweep = {'v1':[], 'v2':[]}
for v in ('v1','v2'):
    for s in speeds:
        if (v,s) in sweep:
            Rth = sweep[(v,s)]['rth_winding_ambient_c_per_w']
            P_allow = (120.0-25.0)/Rth
            tau = math.sqrt(max(P_allow,0.0)/c120)
            torque_sweep[v].append({'speed_ms':s,'rth_c_per_w':Rth,'p_allow_w':P_allow,'tau_cont_nm':tau})
ratio_2 = torque_sweep['v2'][4]['tau_cont_nm']/torque_sweep['v1'][4]['tau_cont_nm']
ratio_nat = torque_sweep['v2'][0]['tau_cont_nm']/torque_sweep['v1'][0]['tau_cont_nm']
ratio_4 = torque_sweep['v2'][8]['tau_cont_nm']/torque_sweep['v1'][8]['tau_cont_nm']
torque_gain = {'natural_ratio':ratio_nat,'forced_2ms_ratio':ratio_2,'forced_4ms_ratio':ratio_4}

# ---------------- results.json ----------------
results = {
    'project':'Hollow-Bore QDD Actuator Module CFD and FEA',
    'date':'2026-12-17',
    'thermal_cfd': {'natural': natural, 'forced_slice': {f'{v}_{s:.1f}': forced_slice[(v,s)] for (v,s) in forced_slice}},
    'thermal_solid_fea': {f'{v}_{reg}_{P}W': thermal[(v,reg,P)] for (v,reg,P) in thermal},
    'fin_efficiency': {f'{v}_{r}': fin_eff[(v,r)] for (v,r) in fin_eff},
    'airflow_sweep': torque_sweep,
    'torque_calibration': torque_cal,
    'torque_gain': torque_gain,
    'housing_fea': housing,
    'carrier_fea': carrier,
    'pin_fea': pin,
    'gear_fea': gear,
    'sanity_checks': {'elenbaas': elenbaas, 'gear_pin': sanity},
}
json.dump(results, open(os.path.join(REPO,'analysis','results.json'),'w'), indent=2)

# ---------------- plots ----------------
plt.rcParams.update({'font.size':9,'axes.grid':True,'grid.alpha':0.3})

# Plot 1 thermal rating curve
fig, ax = plt.subplots(figsize=(7.2,4.6))
powers = [25,50,75]
colors = {'v1':'#1f77b4','v2':'#d62728'}
for v, label in (('v1','V1 baseline'),('v2','V2 high cooling light')):
    for reg, style, marker in (('natural','--','o'),('forced','-','s')):
        ys = [thermal[(v,reg,P)]['max_core_temp_c'] for P in powers]
        ax.plot(powers, ys, style, marker=marker, color=colors[v], label=f'{label}, {reg}')
ax.axhline(120, color='k', ls=':', lw=1.5)
ax.text(26, 128, '120 C continuous limit', fontsize=8)
ax.set_xlabel('Stator core loss (W)'); ax.set_ylabel('Peak stator core temperature (C)')
ax.set_title('Thermal rating: peak stator temperature vs loss')
ax.legend(fontsize=7, loc='upper left')
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'01_thermal_rating_curve.png'), dpi=300); plt.close(fig)

# Plot 2 airflow sweep
fig, ax1 = plt.subplots(figsize=(7.2,4.6))
ax2 = ax1.twinx()
for v in ('v1','v2'):
    rths = [d['rth_c_per_w'] for d in torque_sweep[v]]
    taus = [d['tau_cont_nm'] for d in torque_sweep[v]]
    ax1.plot(speeds[:len(rths)], rths, '-o', color=colors[v], label=f'Rth {v.upper()}')
    ax2.plot(speeds[:len(taus)], taus, '--s', color=colors[v], label=f'Torque {v.upper()}')
ax1.set_xlabel('Ambient airspeed (m/s)'); ax1.set_ylabel('Winding-to-ambient Rth (C/W)')
ax2.set_ylabel('Continuous torque rating (Nm)')
ax1.set_title('Airflow velocity sweep: Rth and continuous torque at 120 C limit')
ax1.axvline(2.0, color='gray', ls=':', lw=1)
h1,l1 = ax1.get_legend_handles_labels(); h2,l2 = ax2.get_legend_handles_labels()
ax1.legend(h1+h2, l1+l2, fontsize=7, loc='upper right')
ax1.grid(True, alpha=0.3); ax2.grid(False)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'02_airflow_velocity_sweep.png'), dpi=300); plt.close(fig)

# Plot 3 carrier trade
mass = {'v1':81.54, 'v2':78.22}
fig, ax1 = plt.subplots(figsize=(6.4,4.4))
ax2 = ax1.twinx()
xs = [mass['v1'], mass['v2']]
kt = [carrier[v]['torque50']['torsional_stiffness_nm_per_rad'] for v in ('v1','v2')]
stress = [carrier[v]['lc2']['max_von_mises_mpa'] for v in ('v1','v2')]
pocket = [carrier[v]['lc2']['pocket_web_max_von_mises_mpa'] for v in ('v1','v2')]
ax1.plot(xs, kt, '-o', color='#1f77b4', label='Torsional stiffness (torque-only)')
ax2.plot(xs, stress, '-s', color='#d62728', label='Peak von Mises, LC2')
ax2.plot(xs, pocket, ':^', color='#ff7f0e', label='Pocket web von Mises, LC2')
for x,y in zip(xs,kt): ax1.annotate(f'{y/1e6:.3f} MNm/rad', (x,y), textcoords='offset points', xytext=(4,6), fontsize=7)
for x,y in zip(xs,stress): ax2.annotate(f'{y:.1f} MPa', (x,y), textcoords='offset points', xytext=(4,-12), fontsize=7)
ax1.set_xlabel('Carrier mass (g)'); ax1.set_ylabel('Torsional stiffness (Nm/rad)')
ax2.set_ylabel('Peak von Mises stress (MPa)')
ax1.set_title('Carrier lightening trade: stiffness, stress and mass')
h1,l1 = ax1.get_legend_handles_labels(); h2,l2 = ax2.get_legend_handles_labels()
ax1.legend(h1+h2, l1+l2, fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'03_carrier_lightening_trade.png'), dpi=300); plt.close(fig)

# Plot 4 field contours + streamlines across fin array (V2 natural and forced 2.0)
fig, axes = plt.subplots(1,2, figsize=(11,4.8))
for ax, (label, path, xlim, zlim) in zip(axes, [
    ('V2 natural convection (axisymmetric r-z)', os.path.join(CFD,'natural_v2','fields.npz'), (35,90), (-10,65)),
    ('V2 forced crossflow 2.0 m/s (center-plane slice)', os.path.join(CFD,'forced_slice_v2_2.0','fields.npz'), (-65,65), (-10,60)),
]):
    d = np.load(path)
    u,v,th,solid,x,z = d['u'],d['v'],d['theta'],d['solid'],d['x'],d['z']
    T = 25.0 + th*60.0
    Tplot = np.ma.masked_where(solid==1, T)
    Xm = x*1e3; Zm = z*1e3
    im = ax.pcolormesh(Xm, Zm, Tplot, shading='auto', cmap='inferno', vmin=25, vmax=85)
    ax.contourf(Xm, Zm, solid, levels=[0.5,1.5], colors=['0.75'], alpha=0.9)
    step = 3 if 'forced' in label else 2
    xs = np.linspace(Xm[0], Xm[-1], len(Xm[::step])); zs = np.linspace(Zm[0], Zm[-1], len(Zm[::step]))
    us = np.ma.masked_where(solid[::step,::step]==1, u[::step,::step].astype(float))
    vs = np.ma.masked_where(solid[::step,::step]==1, v[::step,::step].astype(float))
    ax.streamplot(xs, zs, us, vs, color='white', linewidth=0.45, density=1.1, arrowsize=0.6)
    ax.set_xlim(*xlim); ax.set_ylim(*zlim)
    ax.set_aspect('equal'); ax.set_xlabel('r or x (mm)'); ax.set_ylabel('z (mm)')
    ax.set_title(label, fontsize=9)
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.02); cb.set_label('Temperature (C)')
fig.suptitle('Fin array temperature contours and streamlines', fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'04_fin_array_temperature_streamlines.png'), dpi=300); plt.close(fig)

# Plot 5 carrier pocket stress
pts, cd, conn, offs = read_vtu(os.path.join(RES,'carrier_lc2_v2.vtu'))
vm = cd['VonMises']/1e6
nc = len(offs)
cent = np.zeros((nc,3))
for i in range(nc):
    s0 = 0 if i == 0 else offs[i-1]
    s1 = offs[i]
    cent[i] = pts[conn[s0:s1]].mean(axis=0)
mask = (cent[:,2] > 0.0335) & (cent[:,2] < 0.0422) & (np.hypot(cent[:,0],cent[:,1]) > 0.010) & (np.hypot(cent[:,0],cent[:,1]) < 0.024)
fig, ax = plt.subplots(figsize=(5.8,5.2))
sc = ax.scatter(cent[mask,0]*1e3, cent[mask,1]*1e3, c=vm[mask], s=2.5, cmap='turbo', vmin=0, vmax=np.percentile(vm[mask],99.5))
ax.set_aspect('equal'); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)')
ax.set_title('V2 carrier pocket-web von Mises, LC2')
cb = fig.colorbar(sc, ax=ax); cb.set_label('von Mises (MPa)')
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'05_carrier_pocket_von_mises.png'), dpi=300); plt.close(fig)

# Plot 6 gear tooth root stress contour
pts, cd, conn, offs = read_vtu(os.path.join(RES,'gear_100nm.vtu'))
vm = cd['VonMises']/1e6
nc = len(offs)
tris = conn.reshape(nc, 3)
tri = mtri.Triangulation(pts[:,0]*1e3, pts[:,1]*1e3, tris)
fig, ax = plt.subplots(figsize=(6.2,4.8))
tpc = ax.tripcolor(tri, facecolors=vm, cmap='turbo', shading='flat', vmin=0, vmax=vm.max())
cb = fig.colorbar(tpc, ax=ax); cb.set_label('von Mises (MPa)')
ax.set_aspect('equal'); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)')
ax.set_title('Planet tooth sector, von Mises at 100 Nm (K_H = 1.25)')
fig.tight_layout(); fig.savefig(os.path.join(PLOTS,'06_gear_tooth_root_stress.png'), dpi=300); plt.close(fig)

print('plots done')
