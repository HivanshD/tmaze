"""
tmaze_geometry.py — session-agnostic T-maze geometry seeding from the DLC trajectory.

The maze is a triangle: 3 corners = apex (junction) + two base corners.
  T1 (familiar): stem = apex->one base corner; b1 = apex->other base corner; b2 = base edge.
  T2 (novelty) : stem = apex->base MIDPOINT; b1/b3 = apex->the two base corners;
                 b2/b4 = the two base-edge halves.

`fit_maze_geometry` proposes corners + polylines from the cloud; it is ALWAYS QC'd against
projection error and an overlay figure before use (auto-seed, human-verify). The stem is the
edge with the highest traversal density (the animal runs the start arm every trial), because
mislabeling the stem would corrupt the px/cm calibration.
"""
import numpy as np
from scipy.spatial import ConvexHull
from itertools import combinations


def main_cloud(x, y, bins=60, min_count=None):
    """Return valid trajectory points restricted to the LARGEST connected occupied region.

    Drops isolated off-maze detection blobs (stray keypoints far from the maze) that would
    otherwise pull the convex-hull corners outward. Uses 8-connectivity on the 2-D
    occupancy histogram and keeps only the component the maze lives in.
    """
    from scipy.ndimage import label
    ok = np.isfinite(x) & np.isfinite(y)
    px, py = x[ok], y[ok]
    H, xe, ye = np.histogram2d(px, py, bins=bins)
    if min_count is None:
        min_count = max(3, 0.0005 * len(px))          # occupied = bin visited enough to be maze
    occ = H >= min_count
    lab, n = label(occ, structure=np.ones((3, 3)))
    if n >= 1:
        sizes = [(lab == i).sum() for i in range(1, n + 1)]
        keep_lab = 1 + int(np.argmax(sizes))
        occ = lab == keep_lab
    xi = np.clip(np.digitize(px, xe) - 1, 0, H.shape[0] - 1)
    yi = np.clip(np.digitize(py, ye) - 1, 0, H.shape[1] - 1)
    keep = occ[xi, yi]
    return np.column_stack([px[keep], py[keep]])


def three_corners(pts):
    """3 corners = the hull-vertex triple with maximum triangle area."""
    h = ConvexHull(pts); V = pts[h.vertices]
    best, ba = None, -1
    for a, b, c in combinations(range(len(V)), 3):
        area = 0.5 * abs(np.cross(V[b] - V[a], V[c] - V[a]))
        if area > ba:
            ba = area; best = (V[a], V[b], V[c])
    return np.array(best)


def _density_along(pts, p0, p1, corridor=60.):
    """Fraction of points within `corridor` px of segment p0->p1 (traversal density proxy)."""
    d = p1 - p0; L2 = float(d @ d) + 1e-9
    t = np.clip(((pts - p0) @ d) / L2, 0, 1)
    foot = p0 + t[:, None] * d
    dist = np.linalg.norm(pts - foot, axis=1)
    return float(np.mean(dist < corridor))


def apex_by_density(pts, corners, radius=90.):
    """Junction = corner with the highest local point density (all paths pass the junction)."""
    dens = [np.mean(np.linalg.norm(pts - c, axis=1) < radius) for c in corners]
    return int(np.argmax(dens)), dens


def _densify(p0, p1, n=6):
    return np.column_stack([np.linspace(p0[0], p1[0], n), np.linspace(p0[1], p1[1], n)])


def fit_maze_geometry(x, y, kind):
    """Return (branch_dict, order, info). kind in {'T1','T2'}."""
    pts = main_cloud(x, y)
    corners = three_corners(pts)
    if kind == 'T1':
        # T1 junction = highest-density corner (all paths pass the stem/arm junction)
        ai, dens = apex_by_density(pts, corners)
    else:
        # T2 is a symmetric triangle + central stem; apex = corner opposite the longest
        # (base) edge. Density does not discriminate here (all 3 corners similar).
        edge_opp = [np.linalg.norm(corners[(i + 1) % 3] - corners[(i + 2) % 3]) for i in range(3)]
        ai = int(np.argmax(edge_opp)); dens = edge_opp
    apex = corners[ai]
    base = [corners[i] for i in range(3) if i != ai]  # two base corners

    if kind == 'T1':
        # stem = denser apex->base edge; b1 = the other; b2 = base edge
        d0 = _density_along(pts, apex, base[0])
        d1 = _density_along(pts, apex, base[1])
        stem_end, arm_end = (base[0], base[1]) if d0 >= d1 else (base[1], base[0])
        br = {'stem': _densify(apex, stem_end), 'b1': _densify(apex, arm_end),
              'b2': _densify(arm_end, stem_end)}
        order = ['stem', 'b1', 'b2']
        info = dict(apex=apex.tolist(), stem_end=stem_end.tolist(), arm_end=arm_end.tolist(),
                    dens_stem=max(d0, d1), dens_arm=min(d0, d1))
    else:  # T2: stem to base midpoint, two diagonals, two base halves
        mid = 0.5 * (base[0] + base[1])
        # label left/right base corner by cross product sign relative to apex->mid
        v = mid - apex
        s0 = np.cross(v, base[0] - apex)
        right, left = (base[0], base[1]) if s0 < 0 else (base[1], base[0])
        br = {'stem': _densify(apex, mid),
              'b1': _densify(apex, right), 'b2': _densify(mid, right),
              'b3': _densify(apex, left),  'b4': _densify(mid, left)}
        order = ['stem', 'b1', 'b2', 'b3', 'b4']
        info = dict(apex=apex.tolist(), base_mid=mid.tolist(),
                    right=right.tolist(), left=left.tolist())
    info['apex_density_rank'] = dens
    return br, order, info


def geometry_qc(x, y, branch, order, linearize_fn, poly_geom_fn):
    """Projection-error QC. Returns dict(median, p90, frac_gt50, counts, stem_px)."""
    stem_px = poly_geom_fn(branch['stem'])['total_len']
    df = linearize_fn(x, y, branch, order, stem_px)
    er = df['proj_err_px'].values.astype(float); fin = np.isfinite(er)
    return dict(median=float(np.nanmedian(er[fin])), p90=float(np.nanpercentile(er[fin], 90)),
                frac_gt50=float(np.mean(er[fin] > 50) * 100),
                counts={k: int(v) for k, v in df['branch_id'].value_counts().items()},
                stem_px=float(stem_px))
