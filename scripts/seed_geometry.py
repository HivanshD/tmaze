"""
seed_geometry.py — create/refresh per-session maze geometry configs.

Geometry lives as DATA in config/geometry/{session}.json (not hard-coded in notebooks), so a
new recording date is added by seeding + eyeballing one file, never by editing analysis code.

Workflow for a new date:
  1. python scripts/seed_geometry.py --session <name>
     -> auto-fits polylines from the DLC cloud, writes the json (verified:false) + a QC overlay
        (output/<session>/geometry_qc.png) + projection-error / px-cm stats.
  2. Open the overlay. If the polylines track the maze, set "verified": true (optionally nudge
     coordinates). If not (e.g. rotated framing), fix the coordinates by hand, then verify.
  3. The analysis driver (run_session) refuses to run un-verified geometry unless --force.

`--all` seeds every session in config.yaml. 0711_TW1 is written pre-verified from the
hand-checked + data-fit-stem geometry used in the corrected master pipeline.
"""
import sys, json, argparse
import numpy as np, h5py, yaml
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import tmaze_methods as tm, tmaze_geometry as tg

FPS = 20.0
GEO_DIR = ROOT / 'config' / 'geometry'; GEO_DIR.mkdir(parents=True, exist_ok=True)
CFG = yaml.safe_load(open(ROOT / 'config' / 'config.yaml'))

# 0711 verified reference geometry: hand-drawn arms + data-fit stems (the corrected master run)
T1_HAND = {'stem': [[1080,1050],[1080,850],[1080,650],[1080,450],[1080,250],[1080,100]],
           'b1': [[1080,100],[1200,310],[1320,520],[1440,760],[1560,1050]],
           'b2': [[1560,1050],[1390,1050],[1220,1050],[1080,1050]]}
T2_HAND = {'stem': [[950,1050],[950,850],[950,650],[950,450],[950,250],[950,200]],
           'b1': [[950,200],[1050,390],[1170,580],[1310,790],[1450,1050]],
           'b2': [[1450,1050],[1290,1050],[1120,1050],[950,1050]],
           'b3': [[950,200],[840,390],[730,590],[610,800],[480,1050]],
           'b4': [[480,1050],[640,1050],[795,1050],[950,1050]]}
T1_ORDER = ['stem','b1','b2']; T2_ORDER = ['stem','b1','b2','b3','b4']


def aligned_dlc(session, trial):
    D = ROOT / 'data' / 'raw' / session
    pat = '*trial1_DLC.csv' if trial == 'trial1' else '*trial2_DLC.csv'
    hp = '*_cnmf.hdf5' if trial == 'trial1' else '*_cnmf(1).hdf5'
    with h5py.File(sorted(D.glob(hp))[0], 'r') as f:
        nf = f['estimates']['S'].shape[1]
    xr, yr, lr = tm.load_dlc(sorted(D.glob(pat))[0])
    c = CFG['sessions'][session]['trial1' if trial == 'trial1' else 'trial2']
    x, y = tm.align_dlc(xr, yr, lr, nf, c['tiff_start_index'], c['calculated_offset'], FPS, 1000)[:2]
    return x, y


def _fit_stem_correct(x, y, hand, order, kind):
    """Apply the data-fit-stem correction to a hand geometry (as in the corrected master)."""
    import importlib
    hint = (1080, 100, 1050) if kind == 'T1' else (950, 200, 1050)
    fit = tm.fit_stem_from_data(x, y, hint[0], hint[1], hint[2])
    br = {k: np.array(v, float) for k, v in hand.items()}
    if fit is None:
        return br
    stem_pts, _ = fit; top = stem_pts[-1]; base = stem_pts[0]
    old_j = np.array(hand['stem'][-1], float); old_b = np.array(hand['stem'][0], float)
    br['stem'] = stem_pts
    for b in order:
        if b == 'stem':
            continue
        P = br[b].copy()
        for i in range(len(P)):
            if np.allclose(P[i], old_j): P[i] = top
            elif np.allclose(P[i], old_b): P[i] = base
        br[b] = P
    return br


def qc(x, y, br, order):
    q = tg.geometry_qc(x, y, br, order, tm.linearize_C, tm.poly_geom)
    q['px_per_cm'] = round(q['stem_px'] / 89.0, 3)
    return q


def seed_session(session, save_overlay=True):
    out = {'session': session, 'stem_cm': 89.0, 'source': 'auto', 'verified': False}
    qcs = {}
    verified = session == '0711_TW1'
    brs = {}
    for trial, kind, order in [('trial1', 'T1', T1_ORDER), ('trial2', 'T2', T2_ORDER)]:
        x, y = aligned_dlc(session, trial)
        if session == '0711_TW1':
            br = _fit_stem_correct(x, y, T1_HAND if kind == 'T1' else T2_HAND, order, kind)
            out['source'] = 'hand-drawn arms + data-fit stems (verified)'
        else:
            br, order, _ = tg.fit_maze_geometry(x, y, kind)
        q = qc(x, y, br, order)
        qcs[trial] = q
        brs[trial] = (br, order, x, y)
        out[trial] = {'order': list(order),
                      'branches': {b: np.asarray(br[b], float).round(1).tolist() for b in order},
                      'qc': q}
    out['verified'] = verified
    # auto-reliability: both trials low projection error AND consistent, plausible px/cm.
    # (The same physical maze+camera should give px/cm ~10-11 on both trials; a mismatch means
    #  a corner/stem was mis-detected and the cm calibration cannot be trusted.)
    pc1, pc2 = qcs['trial1']['px_per_cm'], qcs['trial2']['px_per_cm']
    out['geometry_reliable'] = bool(
        all(qcs[t]['frac_gt50'] < 20 for t in qcs)
        and abs(pc1 - pc2) < 1.5 and all(8.0 <= p <= 13.0 for p in (pc1, pc2)))
    p = GEO_DIR / f'{session}.json'
    json.dump(out, open(p, 'w'), indent=2)
    if save_overlay:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        odir = ROOT / 'output' / session; odir.mkdir(parents=True, exist_ok=True)
        fig, axes = plt.subplots(1, 2, figsize=(13, 6))
        for ax, trial in zip(axes, ['trial1', 'trial2']):
            br, order, x, y = brs[trial]; ok = np.isfinite(x) & np.isfinite(y)
            ax.scatter(x[ok], y[ok], s=1, alpha=0.1, color='gray')
            for b in order:
                pp = np.asarray(br[b], float); ax.plot(pp[:, 0], pp[:, 1], '-o', lw=2, ms=3, label=b)
            ax.invert_yaxis(); ax.set_aspect('equal'); ax.legend(fontsize=7)
            q = qcs[trial]
            ax.set_title(f'{session} {trial}: projerr {q["median"]:.0f}px | >50px {q["frac_gt50"]:.0f}% | px/cm {q["px_per_cm"]}')
        plt.suptitle(f'{session} geometry  (verified={verified}, reliable={out["geometry_reliable"]})')
        plt.tight_layout(); plt.savefig(odir / 'geometry_qc.png', dpi=90, bbox_inches='tight'); plt.close()
    flag = 'VERIFIED' if verified else ('ok' if out['geometry_reliable'] else 'FLAG: high projerr — verify by hand')
    print(f'{session:14s} px/cm T1={qcs["trial1"]["px_per_cm"]} T2={qcs["trial2"]["px_per_cm"]}  '
          f'projerr T1={qcs["trial1"]["median"]:.0f} T2={qcs["trial2"]["median"]:.0f}px  [{flag}] -> {p.name}')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--session'); ap.add_argument('--all', action='store_true')
    a = ap.parse_args()
    targets = list(CFG['sessions'].keys()) if a.all else [a.session]
    for s in targets:
        seed_session(s)
