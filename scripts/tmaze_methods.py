"""
tmaze_methods.py — Corrected, single-source-of-truth methods for the T-maze CA1
place-cell / remapping pipeline.

This module replaces the buggy inline helpers that were copy-pasted (byte-identical)
into the shared setup of NB1..NB5. Every correction relative to those helpers is
marked with a `# FIX:` comment and explained. See docs/corrections_log.md for the
full rationale and before/after.

Design principles (why these methods "make sense"):
  1. Calibration is per-trial and DATA-DERIVED (px/cm from the stem polyline), never the
     stale config value 5.0.
  2. Spatial information is Skaggs bits/spike (occupancy-weighted, divided by mean rate).
  3. Reliability (split-half) uses ODD/EVEN TRAVERSALS within a single trial, so it can
     never accidentally measure cross-trial stability (the old pooled temporal-midpoint
     split did exactly that).
  4. Signal thresholds are computed on RUNNING frames only (mask applied before percentile).
  5. Cell selection for a stability claim is NEVER done on pooled T1+T2 data.

Dependencies: numpy, scipy, pandas, h5py, scikit-learn.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
import h5py
import scipy.sparse as sp
from scipy.ndimage import gaussian_filter1d as gf1d
from scipy.optimize import linear_sum_assignment
from sklearn.linear_model import RidgeClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import LabelEncoder

STEM_CM_DEFAULT = 89.0   # physical stem length (tape-measured, external ground truth)


# ============================================================================
# 1. Loading
# ============================================================================
def load_cnmf(path):
    """Load accepted-neuron rows from a CaImAn CNMF-E HDF5. Returns dict S,C,A,dims,idx.

    S,C returned as (n_accepted, T). A returned as CSC (n_pixels, n_accepted).
    NOTE on indexing: `idx_components` is used AS STORED (no -1). The legacy
    scripts/data_loader_enhanced.py subtracts 1 (MATLAB->Python); these files are
    already 0-based (verified: max(idx) < K_total and count matches accepted totals).
    """
    out = {}
    with h5py.File(str(path), 'r') as f:
        est = f['estimates']
        idx_good = est['idx_components'][()].astype(int).ravel()
        out['idx'] = idx_good
        for key in ('S', 'C'):
            dset = est[key]
            shape = dset.shape
            if shape[0] > shape[1]:                  # stored (T x K_total)
                arr = dset[()].astype(np.float32)
                out[key] = arr[:, idx_good].T.copy()
            else:                                    # stored (K_total x T)
                idx_sorted = np.sort(idx_good)
                sort_order = np.argsort(np.argsort(idx_good))
                arr = dset[idx_sorted, :].astype(np.float32)
                out[key] = arr[sort_order, :]
            del arr
        out['dims'] = tuple(int(v) for v in (est if 'dims' in est else f)['dims'][()])
        A_obj = est['A']
        if isinstance(A_obj, h5py.Group) and {'data', 'indices', 'indptr', 'shape'}.issubset(A_obj.keys()):
            A_full = sp.csc_matrix(
                (A_obj['data'][()].astype(np.float32),
                 A_obj['indices'][()].astype(np.int32),
                 A_obj['indptr'][()].astype(np.int32)),
                shape=tuple(int(v) for v in A_obj['shape'][()]))
            out['A'] = A_full[:, idx_good]
        else:
            out['A'] = None
    return out


def load_dlc(path, bodypart='bodypart1', lik_thresh=0.9, max_jump_px=50., max_gap=5):
    """Load + clean DLC CSV. Returns x, y, likelihood (cleaning identical to original)."""
    df = pd.read_csv(str(path), header=[1, 2], index_col=0)
    x = df[bodypart]['x'].values.astype(float)
    y = df[bodypart]['y'].values.astype(float)
    lik = df[bodypart]['likelihood'].values.astype(float)
    n = len(x)
    bad = lik < lik_thresh
    x[bad] = np.nan; y[bad] = np.nan
    dx = np.diff(x, prepend=x[0]); dy = np.diff(y, prepend=y[0])
    bj = np.sqrt(dx**2 + dy**2) > max_jump_px
    x[bj] = np.nan; y[bj] = np.nan
    for arr in (x, y):
        ni = np.where(~np.isfinite(arr))[0]; i = 0
        while i < len(ni):
            s = ni[i]; j = i
            while j + 1 < len(ni) and ni[j + 1] == ni[j] + 1:
                j += 1
            e = ni[j]
            if (e - s + 1) <= max_gap and s > 0 and e < n - 1:
                arr[s:e+1] = np.interp(np.arange(s, e+1), [s-1, e+1], [arr[s-1], arr[e+1]])
            i = j + 1
    for _ in range(2):
        ok = np.isfinite(x) & np.isfinite(y)
        if ok.sum() < 50:
            break
        xlo, xhi = np.percentile(x[ok], [1, 99]); ylo, yhi = np.percentile(y[ok], [1, 99])
        xp = (xhi - xlo) * 0.1; yp = (yhi - ylo) * 0.1
        nb = ok & ((x < xlo-xp) | (x > xhi+xp) | (y < ylo-yp) | (y > yhi+yp))
        x[nb] = np.nan; y[nb] = np.nan
    return x, y, lik


def align_dlc(x_c, y_c, lik_c, n_neural, tiff_start, offset_sec, fps, fpt):
    """Align cleaned DLC to neural frame timestamps via the TIFF-crop offset.

    Both DLC and neural are sampled at `fps` (verified 20 Hz on all sessions). The
    CNMF HDF5 is a cropped segment starting `tiff_start*fpt` frames into the recording;
    `offset_sec` is the fine sync correction. Returns xo, yo, lik_o, stats.
    """
    n_dlc = len(x_c)
    t_n = np.arange(n_neural) / fps
    t_d = np.arange(n_dlc) / fps
    total = float(tiff_start) * float(fpt) / fps + float(offset_sec)
    t_ds = t_d - total
    valid = np.isfinite(x_c) & np.isfinite(y_c)
    if valid.any():
        tv = t_ds[valid]
        xo = np.interp(t_n, tv, x_c[valid], left=np.nan, right=np.nan)
        yo = np.interp(t_n, tv, y_c[valid], left=np.nan, right=np.nan)
        vl = valid & np.isfinite(lik_c)
        lo = np.interp(t_n, t_ds[vl], lik_c[vl], left=0., right=0.) if vl.any() else np.zeros(n_neural)
        for i in np.where(np.diff(tv) > 0.75)[0]:
            g = (t_n > tv[i]) & (t_n < tv[i+1])
            xo[g] = np.nan; yo[g] = np.nan; lo[g] = 0.
    else:
        xo = np.full(n_neural, np.nan); yo = np.full(n_neural, np.nan); lo = np.zeros(n_neural)
    return xo, yo, lo, dict(pct_valid=100 * np.isfinite(xo).mean())


# ============================================================================
# 2. Speed  (FIX #2: data-derived per-trial px/cm, not config 5.0)
# ============================================================================
def compute_speed(x, y, fps, px_per_cm, smooth=1):
    """Instantaneous speed in cm/s.

    FIX: `px_per_cm` is now a REQUIRED argument and should be the per-trial value
    derived from the stem polyline (~9.5-10.7), NOT the stale config default 5.0
    which made every reported speed ~2x too high.
    """
    dx = np.diff(x, prepend=x[0]); dy = np.diff(y, prepend=y[0])
    spd = np.sqrt(dx**2 + dy**2) * fps / float(px_per_cm)
    if smooth > 0:
        ok = np.isfinite(spd); spd[~ok] = 0.
        spd = gf1d(spd, smooth); spd[~ok] = np.nan
    return spd


def build_mask(x, y, lik, spd, lt=0.9, st=2.0, jt=50.):
    """Boolean quality mask: finite pos + likelihood + min speed + no jump."""
    fx = np.isfinite(x) & np.isfinite(y)
    ol = np.isfinite(lik) & (lik >= lt)
    osp = np.isfinite(spd) & (spd >= st)
    dx_ = np.full_like(x, np.nan); dy_ = np.full_like(y, np.nan)
    dx_[1:] = x[1:] - x[:-1]; dy_[1:] = y[1:] - y[:-1]
    j_ = np.sqrt(dx_**2 + dy_**2)
    oj = np.ones(len(x), bool); vj = np.isfinite(j_); oj[vj] = j_[vj] <= jt
    return fx & ol & osp & oj


# ============================================================================
# 3. Polyline geometry + linearization
# ============================================================================
def poly_geom(pts):
    pts = np.asarray(pts, float)
    segs = np.diff(pts, axis=0)
    lens = np.linalg.norm(segs, axis=1)
    dirs = segs / np.maximum(lens[:, None], 1e-12)
    cum = np.concatenate([[0.], np.cumsum(lens)])
    return dict(pts=pts, segs=segs, lens=lens, dirs=dirs, cum=cum, total_len=float(cum[-1]))


def project_to_poly(px, py, geom):
    pt = np.array([px, py], float)
    P, D, L, C = geom['pts'], geom['dirs'], geom['lens'], geom['cum']
    best_arc, best_d2 = 0., np.inf
    for j in range(len(L)):
        t = float(np.clip((pt - P[j]).dot(D[j]), 0., L[j]))
        foot = P[j] + t * D[j]
        d2 = float(np.sum((pt - foot)**2))
        if d2 < best_d2:
            best_d2 = d2; best_arc = C[j] + t
    return best_arc, float(np.sqrt(best_d2))


def build_geoms(branch_dict, order):
    return {b: poly_geom(branch_dict[b]) for b in order}


def px_to_cm(arc_px, stem_len_px, stem_cm=STEM_CM_DEFAULT):
    return arc_px * stem_cm / max(stem_len_px, 1e-12)


def linearize_C(x_px, y_px, branch_dict, order, stem_len_px,
                switch_margin_px=20., stem_cm=STEM_CM_DEFAULT):
    """Sticky/hysteresis branch assignment. Returns DataFrame with branch_id, arc, cm, err."""
    geoms = build_geoms(branch_dict, order)
    cur = order[0]
    rows = []
    for t in range(len(x_px)):
        xt, yt = float(x_px[t]), float(y_px[t])
        if not (np.isfinite(xt) and np.isfinite(yt)):
            rows.append((t, np.nan, None, np.nan, np.nan, np.nan)); continue
        best_br, best_d = order[0], np.inf
        for nm in order:
            _a, d = project_to_poly(xt, yt, geoms[nm])
            if d < best_d:
                best_d = d; best_br = nm
        _ca, curr_d = project_to_poly(xt, yt, geoms[cur])
        if best_br != cur and best_d < curr_d - switch_margin_px:
            cur = best_br
        arc, d = project_to_poly(xt, yt, geoms[cur])
        rows.append((t, arc, cur, round(px_to_cm(arc, stem_len_px, stem_cm), 4), d, xt))
    df = pd.DataFrame(rows, columns=['frame', 'arc_px', 'branch_id',
                                     'dist_cm', 'proj_err_px', 'x'])
    return df


# ============================================================================
# 3b. FIX: data-derived polyline correction (replaces hand-placed pixel coords)
# ============================================================================
def fit_stem_from_data(x, y, x_hint, y_top_hint, y_bot_hint, win_px=120.):
    """Recenter/extend a vertical stem polyline from the DLC cloud.

    Takes frames near the hand-drawn stem (|x - x_hint| < win_px) and returns a
    corrected vertical polyline: x = median observed x, y spanning the observed
    1st..99th percentile. This removes (a) the ~28 px lateral offset seen on T1 and
    (b) the ~95 px too-short top seen on T2 — both of which distort px/cm.
    """
    ok = np.isfinite(x) & np.isfinite(y) & (np.abs(x - x_hint) < win_px)
    ok &= (y >= min(y_top_hint, y_bot_hint) - win_px) & (y <= max(y_top_hint, y_bot_hint) + win_px)
    if ok.sum() < 50:
        return None
    x_fit = float(np.median(x[ok]))
    y_lo, y_hi = np.percentile(y[ok], [1, 99])
    top, bot = (y_lo, y_hi) if y_top_hint < y_bot_hint else (y_hi, y_lo)
    pts = np.array([[x_fit, bot], [x_fit, top]], float)
    # densify to 6 nodes to match original resolution
    ys = np.linspace(bot, top, 6)
    pts = np.column_stack([np.full(6, x_fit), ys])
    return pts, float(abs(top - bot))


# ============================================================================
# 4. Rate maps + place-cell metrics
# ============================================================================
def rate_map(E, pos, mask, n_bins, sigma, min_occ, dt):
    ok = mask & np.isfinite(pos)
    if ok.sum() < 10:
        return None, None, None
    pv = pos[ok]; Ev = E[:, ok]
    edges = np.linspace(0., 1., n_bins + 1)
    sbin = 0.5 * (edges[:-1] + edges[1:])
    ix = np.clip(np.digitize(pv, edges) - 1, 0, n_bins - 1)
    occ_r = np.bincount(ix, minlength=n_bins).astype(float) * dt
    occ = gf1d(occ_r, sigma, mode='nearest') if sigma > 0 else occ_r
    R = np.zeros((E.shape[0], n_bins), float)
    for k in range(E.shape[0]):
        raw_a = np.bincount(ix, weights=Ev[k], minlength=n_bins).astype(float)
        a = gf1d(raw_a, sigma, mode='nearest') if sigma > 0 else raw_a
        R[k] = np.where(occ >= min_occ, a / np.maximum(occ, 1e-12), np.nan)
    return R, sbin, occ


def nan_r(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 3:
        return np.nan
    aa = a[m] - a[m].mean(); bb = b[m] - b[m].mean()
    da = np.sqrt((aa**2).mean()); db = np.sqrt((bb**2).mean())
    if da < 1e-12 or db < 1e-12:
        return np.nan
    return float((aa / da * bb / db).mean())


def _traversal_epochs(run_idx, gap=5):
    """Split sorted running-frame indices into contiguous traversals (gap>gap frames)."""
    if len(run_idx) == 0:
        return []
    splits = np.where(np.diff(run_idx) > gap)[0] + 1
    return np.split(run_idx, splits)


def split_half(E, pos, mask, n_bins, sigma, min_occ, dt, gap=5):
    """Split-half reliability by ODD/EVEN TRAVERSALS (FIX #3).

    The original split at the pooled temporal midpoint; on concatenated T1+T2 that made
    first-half ~= all-T1 and second-half ~= all-T2, so it partly measured cross-trial
    stability (the mechanism behind the fake 97.7%). This version alternates whole
    running epochs between the two halves, so both halves sample the entire session.
    Intended to be called PER TRIAL.
    """
    ok = mask & np.isfinite(pos)
    run_idx = np.where(ok)[0]
    if len(run_idx) < 20:
        return np.full(E.shape[0], np.nan)
    epochs = _traversal_epochs(run_idx, gap=gap)
    idxA = np.concatenate([epochs[i] for i in range(0, len(epochs), 2)]) if epochs else np.array([], int)
    idxB = np.concatenate([epochs[i] for i in range(1, len(epochs), 2)]) if len(epochs) > 1 else np.array([], int)
    edges = np.linspace(0., 1., n_bins + 1)

    def _rm(tidx):
        if len(tidx) < 5:
            return None
        pv = pos[tidx]; ok2 = np.isfinite(pv)
        if ok2.sum() < 5:
            return None
        pv = pv[ok2]; Ev = E[:, tidx][:, ok2]
        ix = np.clip(np.digitize(pv, edges) - 1, 0, n_bins - 1)
        occ_r = np.bincount(ix, minlength=n_bins).astype(float) * dt
        occ = gf1d(occ_r, sigma, mode='nearest') if sigma > 0 else occ_r
        R = np.zeros((E.shape[0], n_bins), float)
        for k in range(E.shape[0]):
            raw_a = np.bincount(ix, weights=Ev[k], minlength=n_bins).astype(float)
            a = gf1d(raw_a, sigma, mode='nearest') if sigma > 0 else raw_a
            R[k] = np.where(occ >= min_occ, a / np.maximum(occ, 1e-12), np.nan)
        return R
    R1, R2 = _rm(idxA), _rm(idxB)
    if R1 is None or R2 is None:
        return np.full(E.shape[0], np.nan)
    return np.array([nan_r(R1[k], R2[k]) for k in range(E.shape[0])])


def spatial_info(R, occ, clip=None):
    """Skaggs spatial information in BITS/SPIKE (FIX #1: divide by mean rate).

    Old code returned sum(p*r*log2(r/mr)) = mr * bits/spike, i.e. bits/SECOND, but the
    docstring/label said bits/spike and the clip was on the wrong scale. Correct Skaggs:
        SI = sum_i p_i * (r_i/mr) * log2(r_i/mr)   [bits/spike]
    `clip` optionally caps SI (default None = no clip; the shuffle test handles inflation).
    """
    s = occ / np.nansum(occ)
    SI = np.full(R.shape[0], np.nan)
    for k in range(R.shape[0]):
        r = R[k]; ok = np.isfinite(r) & (r > 0) & (s > 0)
        if ok.sum() < 2:
            continue
        mr = np.nansum(r * s)
        if mr < 1e-12:
            continue
        si = float(np.nansum(s[ok] * (r[ok] / mr) * np.log2(r[ok] / mr)))  # FIX: /mr inside
        SI[k] = min(si, clip) if clip is not None else si
    return SI


def shuffle_timeshift(E, pos, mask, n_bins, sigma, min_occ, dt, n=500, seed=0, clip=None):
    """Time-shift null: circularly shift position vs neural activity. Returns SI 95th pct."""
    rng = np.random.RandomState(seed)
    ok = mask & np.isfinite(pos)
    T_run = ok.sum()
    if T_run < 20:
        return np.full(E.shape[0], np.nan)
    run_idx = np.where(ok)[0]
    out = np.full((E.shape[0], n), np.nan)
    for s in range(n):
        shift = rng.randint(T_run // 4, 3 * T_run // 4)
        pos_sh = pos.copy()
        pos_sh[run_idx] = pos[np.roll(run_idx, shift)]
        R_s, _, occ_s = rate_map(E, pos_sh, mask, n_bins, sigma, min_occ, dt)
        if R_s is not None:
            out[:, s] = spatial_info(R_s, occ_s, clip=clip)
    return np.nanpercentile(out, 95, axis=1)


def peak_rate(R):
    return np.array([np.nanmax(R[k]) if np.any(np.isfinite(R[k])) else 0. for k in range(R.shape[0])])


def field_contiguity(R, min_bins=2, peak_frac=0.25):
    has = np.zeros(R.shape[0], bool)
    for k in range(R.shape[0]):
        r = R[k]; ok = np.isfinite(r)
        if not ok.any():
            continue
        pk = np.nanmax(r)
        if pk < 1e-12:
            continue
        above = (r >= pk * peak_frac) & ok
        c = 0
        for b in above:
            c = c + 1 if b else 0
            if c >= min_bins:
                has[k] = True; break
    return has


def decode_position(E, pos, mask, n_bins=10, n_folds=3, alpha=1.0):
    """Cross-validated ridge-classifier position decoding accuracy (unbiased primary metric)."""
    ok = mask & np.isfinite(pos)
    if ok.sum() < 50:
        return np.nan
    X = E[:, ok].T; pv = pos[ok]
    edges = np.linspace(0., 1., n_bins + 1)
    y = np.clip(np.digitize(pv, edges) - 1, 0, n_bins - 1)
    cnts = np.bincount(y, minlength=n_bins)
    vcls = np.where(cnts >= 3)[0]
    if len(vcls) < 3:
        return np.nan
    keep = np.isin(y, vcls)
    le = LabelEncoder(); y_e = le.fit_transform(y[keep])
    clf = RidgeClassifier(alpha=alpha)
    n_sp = min(n_folds, int(np.bincount(y_e).min()))
    if n_sp < 2:
        return np.nan
    try:
        skf = StratifiedKFold(n_splits=n_sp)
        accs = []
        for tr, te in skf.split(X[keep], y_e):
            clf.fit(X[keep][tr], y_e[tr])
            accs.append((clf.predict(X[keep][te]) == y_e[te]).mean())
        return float(np.mean(accs))
    except Exception:
        return np.nan


def build_E_variant(S_raw, C_raw, mask, variant='smooth_S', smooth_fr=5, pctile=90):
    """Build signal matrix E. FIX #4: mask applied BEFORE percentile threshold.

    variants: thr90 (smooth->per-neuron pctile on RUNNING frames), smooth_S (smooth, no thr),
    raw_pos_S (positive S), rect_C (rectified C).
    """
    if variant == 'rect_C':
        if C_raw is None:
            raise ValueError('C not available for rect_C')
        E = np.maximum(C_raw, 0.).astype(float)
    else:
        E = np.maximum(S_raw, 0.).astype(float)
    if variant in ('thr90', 'smooth_S'):
        E = gf1d(E, float(smooth_fr), axis=1, mode='nearest')
    E[:, ~mask] = 0.                                    # FIX: mask FIRST
    if variant == 'thr90':
        for k in range(E.shape[0]):
            pos_ = E[k, E[k] > 0]                       # percentile now over running frames only
            if pos_.size >= 10:
                E[k, E[k] < np.percentile(pos_, pctile)] = 0.
    return E


def run_funnel(E, pos, mask, n_bins, sigma, min_occ, dt, n_shuf=500,
               peak_thr=0.3, trav_thr=0.20, sh_thr=0.3, clip=None, seed=0):
    """Full place-cell funnel. Returns dict of arrays + boolean stage masks.

    Note: split_half here is odd/even traversals (see split_half). Call this on a single
    trial (or explicitly document if pooling). eligible/lax/mod/full stages as before but
    with corrected SI (bits/spike) and corrected reliability.
    """
    R, sbin, occ = rate_map(E, pos, mask, n_bins, sigma, min_occ, dt)
    if R is None:
        return None
    sh = split_half(E, pos, mask, n_bins, sigma, min_occ, dt)
    SI = spatial_info(R, occ, clip=clip)
    SI95 = shuffle_timeshift(E, pos, mask, n_bins, sigma, min_occ, dt, n=n_shuf, clip=clip, seed=seed)
    pk = peak_rate(R)
    cont = field_contiguity(R)
    run_s_c = mask.sum() * dt
    rate_c = np.array([(E[k] > 0).sum() for k in range(E.shape[0])], float) / max(run_s_c, 1e-6)
    eligible = rate_c >= 0.05
    c_sh = np.isfinite(sh) & (sh >= sh_thr)
    c_si = np.isfinite(SI) & (SI > SI95)
    c_pk = pk >= peak_thr
    c_ct = cont
    return dict(R=R, sbin=sbin, occ=occ, sh=sh, SI=SI, SI95=SI95, pk=pk, cont=cont,
                eligible=eligible,
                is_lax=eligible & c_sh,
                is_mod=eligible & c_sh & c_si,
                is_full=eligible & c_sh & c_si & c_pk & c_ct)


# ============================================================================
# 5. Cell registration
# ============================================================================
def register_cells(A1, A2, threshold=0.6):
    if A1 is None or A2 is None:
        raise ValueError('A matrices required for registration')
    if A1.shape[0] != A2.shape[0]:
        raise ValueError(f'A pixel mismatch {A1.shape[0]} vs {A2.shape[0]}')

    def _norm(A):
        norms = np.sqrt(np.array(A.power(2).sum(axis=0)).ravel())
        norms[norms < 1e-12] = 1.
        return A.multiply(1. / norms)
    SIM = (_norm(A1).T @ _norm(A2)).toarray().astype(float)
    row, col = linear_sum_assignment(-SIM)
    keep = SIM[row, col] >= threshold
    return row[keep].copy(), col[keep].copy(), SIM


def cross_trial_r(R1, R2):
    """Per-neuron Pearson r between two per-trial rate maps (remapping metric)."""
    return np.array([nan_r(R1[k], R2[k]) for k in range(R1.shape[0])])


# ============================================================================
# Self-test
# ============================================================================
if __name__ == '__main__':
    # geometry unit test
    g = poly_geom(np.array([[0, 0], [10, 0], [10, 10]], float))
    a, d = project_to_poly(5., 1., g)
    assert abs(a - 5.) < 1e-9 and abs(d - 1.) < 1e-9, 'project_to_poly'
    assert abs(px_to_cm(89., 89., 89.) - 89.) < 1e-9, 'px_to_cm'

    # spatial_info bits/spike sanity: with uniform occupancy and rate concentrated
    # equally in k of n_bins bins, Skaggs SI = log2(n_bins / k) bits/spike.
    occ = np.ones(10)
    R = np.zeros((1, 10)); R[0, 3] = 5.0; R[0, 4] = 5.0        # k=2 active bins
    si = spatial_info(R, occ)[0]
    exp = np.log2(10 / 2)
    assert abs(si - exp) < 1e-6, f'spatial_info bits/spike wrong: {si} vs {exp}'

    # split_half traversal split: a stable cell should give r~1, alternating epochs
    rng = np.random.RandomState(0)
    T = 2000
    pos = np.tile(np.linspace(0, 1, 100), T // 100)[:T]
    mask = np.ones(T, bool)
    # cell fires in bin ~0.5 every traversal
    E = np.zeros((1, T))
    E[0, (pos > 0.45) & (pos < 0.55)] = 1.0
    # insert gaps to define traversals
    for b in range(100, T, 200):
        mask[b:b+10] = False
    sh = split_half(E, pos, mask, 10, 1.0, 0.05, 0.05)[0]
    assert sh > 0.8, f'split_half stable cell should be ~1: {sh}'

    print('tmaze_methods self-test PASSED (geometry, spatial_info bits/spike, split_half).')
