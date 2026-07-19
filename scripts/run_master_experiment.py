"""
run_master_experiment.py — corrected, SESSION-AGNOSTIC T-maze place-cell / remapping pipeline.

Reproducible for any recording date:
    python scripts/run_master_experiment.py --session 0711_TW1
    python scripts/run_master_experiment.py --all
Requires a verified geometry config at config/geometry/<session>.json (create it with
scripts/seed_geometry.py, then eyeball output/<session>/geometry_qc.png and set verified:true).
Un-verified / unreliable geometry is skipped unless --force (then results are stamped UNVERIFIED).

Methods live in scripts/tmaze_methods.py (bits/spike SI, per-trial px/cm speed, traversal
split-half, mask-before-threshold). Config is chosen by cross-validated decoding, never by
cell count; remapping is reported on all matched cells with no pooled selection.
"""
import sys, time, json, argparse
import numpy as np, pandas as pd, yaml, h5py
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import tmaze_methods as tm

FPS = 20.0; DT = 1.0 / FPS
CFG = yaml.safe_load(open(ROOT / 'config' / 'config.yaml'))
SHARED = ['stem', 'b1', 'b2']
SIGNALS = ['smooth_S', 'raw_pos_S', 'thr90', 'rect_C']
SPEEDS = [2.0, 3.0, 5.0]; BINS = [10, 15, 20]


def load_geometry(session):
    p = ROOT / 'config' / 'geometry' / f'{session}.json'
    if not p.exists():
        raise FileNotFoundError(f'No geometry for {session}. Run: python scripts/seed_geometry.py --session {session}')
    g = json.load(open(p))
    for tk in ('trial1', 'trial2'):
        g[tk]['branch_dict'] = {b: np.array(v, float) for b, v in g[tk]['branches'].items()}
    return g


def build_matched(session, geom, out):
    log = out['log']
    DATA = ROOT / 'data' / 'raw' / session
    sess = CFG['sessions'][session]
    d1 = tm.load_cnmf(sorted(DATA.glob('*_cnmf.hdf5'))[0])
    d2 = tm.load_cnmf(sorted(DATA.glob('*_cnmf(1).hdf5'))[0])
    S1, S2, C1, C2, A1, A2 = d1['S'], d2['S'], d1['C'], d2['C'], d1['A'], d2['A']
    T1n, T2n = S1.shape[1], S2.shape[1]

    def dlc(trial, tk):
        pat = '*trial1_DLC.csv' if trial == 1 else '*trial2_DLC.csv'
        n = T1n if trial == 1 else T2n
        xr, yr, lr = tm.load_dlc(sorted(DATA.glob(pat))[0])
        c = sess[tk]
        return tm.align_dlc(xr, yr, lr, n, c['tiff_start_index'], c['calculated_offset'], FPS, 1000)
    x1, y1, lik1, _ = dlc(1, 'trial1'); x2, y2, lik2, _ = dlc(2, 'trial2')

    g1, g2 = geom['trial1'], geom['trial2']
    br1, o1 = g1['branch_dict'], g1['order']; br2, o2 = g2['branch_dict'], g2['order']
    stem1 = tm.poly_geom(br1['stem'])['total_len']; stem2 = tm.poly_geom(br2['stem'])['total_len']
    pxcm1, pxcm2 = stem1 / 89.0, stem2 / 89.0
    log(f'  px/cm T1={pxcm1:.2f} T2={pxcm2:.2f}  (geometry verified={geom.get("verified")}, reliable={geom.get("geometry_reliable")})')

    sp1 = tm.compute_speed(x1, y1, FPS, pxcm1); sp2 = tm.compute_speed(x2, y2, FPS, pxcm2)
    m1 = tm.build_mask(x1, y1, lik1, sp1, 0.9, 2.0, 50.); m2 = tm.build_mask(x2, y2, lik2, sp2, 0.9, 2.0, 50.)
    Cdf1 = tm.linearize_C(x1, y1, br1, o1, stem1); Cdf2 = tm.linearize_C(x2, y2, br2, o2, stem2)
    blen1 = {b: tm.poly_geom(br1[b])['total_len'] / pxcm1 for b in o1}
    blen2 = {b: tm.poly_geom(br2[b])['total_len'] / pxcm2 for b in o2}
    off = {}; acc = 0.
    for b in SHARED:
        off[b] = acc; acc += blen1.get(b, 0.)
    TOTAL = acc

    def shared_pos(df, blen):
        pos = np.full(len(df), np.nan)
        for b in SHARED:
            mb = (df['branch_id'] == b).values
            if mb.sum() == 0 or blen.get(b, 0) < 1e-6:
                continue
            frac = np.clip(df.loc[mb, 'dist_cm'].values / blen[b], 0., 1.)
            pos[mb] = (off[b] + frac * blen1[b]) / TOTAL
        return pos
    pos1 = shared_pos(Cdf1, blen1); pos1[~m1] = np.nan
    pos2 = shared_pos(Cdf2, blen2); pos2[~m2] = np.nan

    i_raw, j_raw, SIM = tm.register_cells(A1, A2, 0.6)
    K = len(i_raw)
    log(f'  matched pairs K={K}  median cosine {np.median(SIM[i_raw, j_raw]):.3f}  shared axis {TOTAL:.1f} cm')
    np.savez_compressed(out['cache'], S1=S1[i_raw], S2=S2[j_raw], C1=C1[i_raw], C2=C2[j_raw],
                        pos1=pos1, pos2=pos2, m1=m1, m2=m2, sp1=sp1, sp2=sp2,
                        pxcm1=pxcm1, pxcm2=pxcm2, TOTAL=TOTAL, K=K)


def ensure_cache(session, rebuild=False):
    """Build (if needed) and return the matched-data cache for a session, plus geom + outdir.
    Convenience for notebooks that render figures inline."""
    geom = load_geometry(session)
    OUTDIR = ROOT / 'output' / session / 'master_corrected'; OUTDIR.mkdir(parents=True, exist_ok=True)
    cache = OUTDIR / 'matched_cache.npz'
    if rebuild or not cache.exists():
        LOG = []
        out = {'cache': cache, 'log': lambda m: (print(m, flush=True), LOG.append(str(m)))}
        build_matched(session, geom, out)
    z = np.load(cache)
    return {k: z[k] for k in z.files}, geom, OUTDIR


def run_session(session, force=False, rebuild=False):
    geom = load_geometry(session)
    OUTDIR = ROOT / 'output' / session / 'master_corrected'; OUTDIR.mkdir(parents=True, exist_ok=True)
    LOG = []
    out = {'cache': OUTDIR / 'matched_cache.npz', 'log': lambda m: (print(m, flush=True), LOG.append(str(m)))}
    log = out['log']
    log(f'\n===== SESSION {session} =====')
    ok_geom = geom.get('verified') or geom.get('geometry_reliable')
    if not ok_geom and not force:
        log(f'  SKIP: geometry not verified/reliable. Eyeball output/{session}/geometry_qc.png, '
            f'set verified:true in config/geometry/{session}.json, or re-run with --force.')
        return None
    stamp = 'VERIFIED' if geom.get('verified') else ('reliable-auto' if geom.get('geometry_reliable') else 'UNVERIFIED-FORCED')

    if rebuild or not out['cache'].exists():
        build_matched(session, geom, out)
    z = np.load(out['cache']); D = {k: z[k] for k in z.files}
    K = int(D['K']); TOTAL = float(D['TOTAL'])
    S1, S2, C1, C2 = D['S1'], D['S2'], D['C1'], D['C2']
    pos1, pos2, sp1, sp2 = D['pos1'], D['pos2'], D['sp1'], D['sp2']
    S_pool = np.concatenate([S1, S2], 1); C_pool = np.concatenate([C1, C2], 1)
    pos_pool = np.concatenate([pos1, pos2]); sp_pool = np.concatenate([sp1, sp2])
    mfin = np.concatenate([np.isfinite(pos1), np.isfinite(pos2)])

    # config search (decoding-ranked)
    rows = []
    for sig in SIGNALS:
        for spd in SPEEDS:
            mr = mfin & np.isfinite(sp_pool) & (sp_pool >= spd)
            E = tm.build_E_variant(S_pool, C_pool, mr, variant=sig)
            for nb in BINS:
                dec = tm.decode_position(E, pos_pool, mr, n_bins=nb)
                rows.append(dict(signal=sig, speed=spd, bins=nb, decoding=round(float(dec), 4),
                                 chance=round(1/nb, 4), skill=round(float(dec)/(1/nb), 3)))
    sweep = pd.DataFrame(rows).sort_values(['skill', 'decoding'], ascending=False)
    sweep.to_csv(OUTDIR / 'config_sweep_decoding.csv', index=False)
    best_speed = float(sweep.groupby('speed')['decoding'].mean().sort_values(ascending=False).index[0])
    at10 = sweep[(sweep.bins == 10) & (sweep.speed == best_speed)].sort_values('decoding', ascending=False)
    SIG, SPD, NB = str(at10.iloc[0]['signal']), best_speed, 10
    log(f'  chosen config: signal={SIG} speed={SPD} bins={NB}  (decoding {at10.iloc[0]["decoding"]}, chance {1/NB:.2f})')

    # honest per-trial funnel + all-matched remapping
    SIGMA, OCCF = 1.5, 0.25
    mr1 = np.isfinite(pos1) & np.isfinite(sp1) & (sp1 >= SPD); mr2 = np.isfinite(pos2) & np.isfinite(sp2) & (sp2 >= SPD)
    E1 = tm.build_E_variant(S1, C1, mr1, variant=SIG); E2 = tm.build_E_variant(S2, C2, mr2, variant=SIG)
    o1 = max(0.05, (mr1.sum()/FPS)/NB*OCCF); o2 = max(0.05, (mr2.sum()/FPS)/NB*OCCF)
    f1 = tm.run_funnel(E1, pos1, mr1, NB, SIGMA, o1, DT, n_shuf=500, seed=1)
    f2 = tm.run_funnel(E2, pos2, mr2, NB, SIGMA, o2, DT, n_shuf=500, seed=2)
    cr = tm.cross_trial_r(f1['R'], f2['R']); v = np.isfinite(cr)
    stable = float((cr[v] >= 0.3).mean()*100); remap = float((cr[v] < 0.1).mean()*100)
    log(f'  T1 full {int(f1["is_full"].sum())} | T2 full {int(f2["is_full"].sum())} | '
        f'remapping(all {int(v.sum())}): median r {np.nanmedian(cr):+.3f}  stable {stable:.1f}%  remap {remap:.1f}%')

    summary = dict(session=session, geometry_status=stamp, K=K, chosen_signal=SIG, chosen_speed=SPD,
                   chosen_bins=NB, decoding=float(at10.iloc[0]['decoding']),
                   px_per_cm_T1=float(D['pxcm1']), px_per_cm_T2=float(D['pxcm2']),
                   T1_full=int(f1['is_full'].sum()), T2_full=int(f2['is_full'].sum()),
                   median_cross_r=float(np.nanmedian(cr)), stable_pct=stable, remap_pct=remap, n_valid=int(v.sum()))
    json.dump(summary, open(OUTDIR / 'master_summary.json', 'w'), indent=2)
    pd.DataFrame({'cross_trial_r': cr}).to_csv(OUTDIR / 'cross_trial_r_all_matched.csv', index=False)
    open(OUTDIR / 'run_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG))
    return summary


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--session'); ap.add_argument('--all', action='store_true')
    ap.add_argument('--force', action='store_true'); ap.add_argument('--rebuild', action='store_true')
    a = ap.parse_args()
    targets = list(CFG['sessions'].keys()) if a.all else [a.session]
    results = []
    t0 = time.time()
    for s in targets:
        r = run_session(s, force=a.force, rebuild=a.rebuild)
        if r:
            results.append(r)
    if results:
        df = pd.DataFrame(results)
        summ = ROOT / 'output' / 'all_sessions_summary.csv'
        df.to_csv(summ, index=False)
        print(f'\n===== ALL SESSIONS ({time.time()-t0:.0f}s) =====')
        print(df[['session', 'geometry_status', 'K', 'chosen_signal', 'chosen_speed', 'decoding',
                  'stable_pct', 'remap_pct']].to_string(index=False))
        print(f'saved -> {summ}')
