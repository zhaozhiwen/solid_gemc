#!/usr/bin/env python3
"""Phase 2 layout feasibility: sPHENIX EMCal cut pieces arranged as the SoLID SIDIS forward-angle EC.

Usage:
  python3 -I layout_study.py module/sphenix_sector_blocks.csv layout/ validate
  python3 -I layout_study.py module/sphenix_sector_blocks.csv layout/ L1 L2 L3 L4 [--orient A|B] [--envelope cover|inside]

Unit placed = a rigid piece: 4 eta rows x 4 phi blocks of one sPHENIX half-sector, cut at the slide-p6 lines.
Piece k (1..6) = eta rows 4k-3..4k counted from the sector centre (eta = 0). Light guides (LG) stay glued.

Orientation (PLAN.md)
  A  LG + SiPM end faces the target. This is the native sPHENIX orientation (TDR 3.2: read out at the inner radius).
  B  LG + SiPM downstream (piece turned 180 deg about the vertical axis).

SoLID frame: z = beam, target centre at z = ZT; the layout's upstream-most point (LG or block) is at z = ZF.
sPHENIX -> SoLID piece frame (A): X = z_s, Y = x_s, Z = y_s. The z_s < 0 half-sector is the mirror image of
the z_s > 0 one; a 180 deg turn about the beam axis flips the sign of the 9 deg azimuthal tilt. Of these four
variants, each quadrant gets the one whose eta tilt opens outward in X and whose azimuthal tilt has the sign of
the track's Y angle.

Layouts: horizontal bars of pieces (slide p9). Pieces start at the inner edge of the annulus and go outward.
Every piece and bar is pushed toward its neighbour until a convex-solid clearance test (separating axes, block
and LG frustum) reports clearance = GAP, so wedge-shaped blocks may nest.
  L1  native tilt: no rotation (pieces of one half-sector in native order re-join as in sPHENIX).
  L2  re-aimed, all A: each piece turned so its mean block axis is DELTA deg off the track to its centre
      (DELTA avoids fiber channeling); the piece's long axis stays horizontal (no roll).
  L3  as L2, bars alternate A / B (half the SiPMs face away from the target).
  L4  as L2, checkerboard of A / B pieces (half the SiPMs face away from the target).
--envelope cover  : add pieces until the annulus R < RMAX is covered (overhang allowed).
--envelope inside : add a piece only if its projected centre lies inside RMAX.
--gap G           : clearance between pieces and between bars (cm, default 0.5; sPHENIX blocks: 0.038).

Metrics: straight rays from the target centre (no field, no target length), block absorber only, homogenized X0.
"""
import csv
import math
import os
import sys

import numpy as np

ZT = -350.0          # SIDIS target centre (cm)
ZF = 439.182         # old FA EC front surface (front of the Pb shield)
RMIN, RMAX = 95.0, 220.0
ZEND_OLD = 489.698   # old shower back face
X0 = 0.698           # homogenized W/epoxy + 18.6 % fiber (cm), module_spec.md
GAP = 0.5            # clearance between pieces / bars (cm)
DELTA = 3.0          # re-aimed layouts: angle between block axis and track (deg)
TOL = 6.0            # S1: a run may end at most TOL cm beyond the outer circle (old EC overshoot ~ 6 cm)
READOUT = 7.5 - 2.54  # orientation A: readout space (TDR 7.5 cm: LG + SiPM boards + cables) beyond the LG tips;
                      # the layout's LG tips sit at ZF + READOUT so the readout space starts at the old EC front (decision 10)
FAN = 6.0            # S2 'f': mean block axis of a bar this many deg off the track in Y (> 5.6 deg wedge half-angle)
NSTOCK = 32          # pieces of each (type, half-sector side) available: 32 phi sectors
L = ZF - ZT


# ----------------------------------------------------------------------------- geometry helpers

def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def unit(v):
    return v / np.linalg.norm(v)


M_A = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], dtype=float)   # (x_s, y_s, z_s) -> (X, Y, Z)
M_B = rot_y(math.pi) @ M_A
RZ180 = np.diag([-1.0, -1.0, 1.0])
EDGES = [(0, 1), (1, 3), (3, 2), (2, 0), (4, 5), (5, 7), (7, 6), (6, 4), (0, 4), (1, 5), (2, 6), (3, 7)]
FACES = [(0, 1, 2), (4, 6, 5), (0, 4, 1), (2, 3, 6), (0, 2, 4), (1, 5, 3)]
FACE_V = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 4, 5], [2, 3, 6, 7], [0, 2, 4, 6], [1, 3, 5, 7]]


def hull2d(p):
    p = sorted(map(tuple, p))
    if len(p) < 3:
        return np.array(p)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return np.array(lo[:-1] + up[:-1])


def separation(P, Q):
    """Separating-axis lower bound of the distance between convex 8-vertex solids P[i], Q[i] (N,8,3).
    > 0: separated by at least this; <= 0: overlapping (or touching)."""
    def normals(V):
        return np.stack([np.cross(V[:, b] - V[:, a], V[:, c] - V[:, a]) for a, b, c in FACES], 1)
    eP = np.stack([P[:, b] - P[:, a] for a, b in EDGES], 1)
    eQ = np.stack([Q[:, b] - Q[:, a] for a, b in EDGES], 1)
    cr = np.cross(eP[:, :, None, :], eQ[:, None, :, :]).reshape(len(P), -1, 3)
    ax = np.concatenate([normals(P), normals(Q), cr], 1)
    nrm = np.linalg.norm(ax, axis=2)
    ok = nrm > 1e-6
    ax = ax / np.where(ok, nrm, 1)[:, :, None]
    pp = np.einsum('nav,nkv->nak', ax, P)
    qq = np.einsum('nav,nkv->nak', ax, Q)
    gap = np.maximum(qq.min(2) - pp.max(2), pp.min(2) - qq.max(2))
    gap = np.where(ok, gap, -np.inf)
    return gap.max(1)


def load_blocks(path):
    rows = list(csv.DictReader(open(path)))
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = float(v)
            except ValueError:
                pass
    return rows


def lg_frustum(V, A, lg, tap):
    """Convex 8-vertex solid enclosing a block's 4 LGs: the block LG face (0-3) and that face scaled by the
    taper, moved out by the LG height along -axis. Vertex order as a G4Trap (0-3 outer, 4-7 on the block)."""
    face = V[:, :4, :]
    fc = face.mean(1, keepdims=True)
    out = fc + (face - fc) * tap[:, None, None] - A[:, None, :] * lg[:, None, None]
    return np.concatenate([out, face], 1)


def eta_type(e):
    """piece type 1..6 of sPHENIX eta row e (101..124 for z > 0, 99..76 for z < 0)"""
    return (e - 101) // 4 + 1 if e >= 101 else (99 - e) // 4 + 1


def run_etas(m, side, a=1):
    """eta rows of pieces a..m of the z > 0 (side +1) or z < 0 (side -1) half-sector"""
    return [101 + i for i in range(4 * (a - 1), 4 * m)] if side > 0 else [99 - i for i in range(4 * (a - 1), 4 * m)]


class Piece:
    """Rigid unit in its own frame (origin at the centroid of all its points): one cut piece (k, half), or with
    `etas` any uncut run of a sector (pieces 1..m of one half, or of both halves)."""

    def __init__(self, rows, k, half, turn, orient, etas=None, label=''):
        if etas is None:
            etas = [101 + 4 * (k - 1) + i for i in range(4)] if half > 0 else [99 - 4 * (k - 1) - i for i in range(4)]
        bl = [r for r in rows if int(r['eta_row']) in etas]
        M = M_A if orient == 'A' else M_B
        if turn:
            M = RZ180 @ M
        V = np.array([[[b[f'v{i}{c}'] for c in 'xyz'] for i in range(8)] for b in bl]) @ M.T
        A = np.array([[b['ax'], b['ay'], b['az']] for b in bl]) @ M.T
        F = lg_frustum(V, A, np.array([b['LG'] for b in bl]), np.array([b['LG_taper'] for b in bl]))
        c = np.concatenate([V.reshape(-1, 3), F.reshape(-1, 3)]).mean(0)
        self.V, self.F, self.A = V - c, F - c, A
        self.Ad = A * np.sign(A[:, 2:3])            # block axis oriented downstream
        self.k, self.half, self.turn, self.orient = k, half, turn, orient
        self.etas, self.label = list(etas), label
        self.btype = np.array([eta_type(int(b['eta_row'])) for b in bl])   # piece type of each block


class Placed:
    def __init__(self, pc, R, t):
        self.pc, self.R, self.t = pc, R, np.asarray(t, float)
        self.V = pc.V @ R.T + self.t
        self.F = pc.F @ R.T + self.t
        self.A = pc.A @ R.T

    def moved(self, d):
        return Placed(self.pc, self.R, self.t + np.asarray(d, float))

    def solids(self):
        return np.concatenate([self.V, self.F])          # (32,8,3): blocks then LG frusta

    def pts(self):
        return self.solids().reshape(-1, 3)

    def proj(self, axis):
        """coordinate of all points centrally projected from the target onto z = ZF"""
        p = self.pts()
        return p[:, axis] * L / (p[:, 2] - ZT)


def clearance(new, others):
    """min separation between the solids of `new` and those of the Placed list `others` (+inf if far apart)."""
    if not others:
        return np.inf
    S = new.solids()
    O = np.concatenate([o.solids() for o in others])
    slo, shi = S.min(1) - 2 * GAP, S.max(1) + 2 * GAP
    olo, ohi = O.min(1), O.max(1)
    m = np.all((ohi[None] >= slo[:, None]) & (olo[None] <= shi[:, None]), axis=2)   # (s, o)
    pi, qi = np.nonzero(m)
    if len(pi) == 0:
        return np.inf
    return separation(S[pi], O[qi]).min()


def push(p, direction, others, max_travel=40.0):
    """Move p along -direction (toward its neighbours) as far as possible keeping clearance >= GAP."""
    d = unit(np.asarray(direction, float))
    for _ in range(40):                      # make sure the start is clear
        if clearance(p, others) >= GAP:
            break
        p = p.moved(d * 2.0)
    if clearance(p.moved(-d * max_travel), others) >= GAP:
        return p.moved(-d * max_travel)
    lo, hi = 0.0, max_travel
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if clearance(p.moved(-d * mid), others) >= GAP else (lo, mid)
    return p.moved(-d * lo)


def variants(rows, orient):
    """(xs, ys) quadrant -> (half, turn)."""
    out = {}
    for half in (+1, -1):
        for turn in (False, True):
            pc = Piece(rows, 4, half, turn, orient)
            ax = np.arctan2(pc.Ad[:, 0], pc.Ad[:, 2]).mean()
            ay = np.arctan2(pc.Ad[:, 1], pc.Ad[:, 2]).mean()
            out[(1 if ax > 0 else -1, 1 if ay > 0 else -1)] = (half, turn)
    assert len(out) == 4, out
    return out


def aim_rotation(pc, xs, X, Y, Z):
    """Frame-based rotation: mean block axis -> track to (X, Y, Z) opened by DELTA toward xs; the piece's
    long axis (X) stays as close to X as possible (no roll)."""
    t = unit(np.array([X, Y, Z - ZT]))
    e = unit(np.cross([0, 1, 0], t))
    d = unit(t + xs * math.tan(math.radians(DELTA)) * e)
    a0 = unit(pc.Ad.mean(0))
    u0 = unit(np.array([1.0, 0, 0]) - a0[0] * a0)
    w0 = np.cross(a0, u0)
    u1 = unit(np.array([1.0, 0, 0]) - d[0] * d)
    w1 = np.cross(d, u1)
    return np.stack([u1, w1, d], 1) @ np.stack([u0, w0, a0], 1).T


def x_segment(y0, y1):
    """|X| interval a bar spanning projected |Y| y0..y1 must cover; None if outside the annulus."""
    if y0 >= RMAX:
        return None
    return (0.0 if y1 >= RMIN else math.sqrt(RMIN ** 2 - y1 ** 2)), math.sqrt(RMAX ** 2 - y0 ** 2)


# ----------------------------------------------------------------------------- layouts

def build(rows, layout, orient, envelope):
    if layout == 'S1':
        return build_slide(rows, orient)
    if layout.startswith('S2'):
        return build_slide(rows, orient, layout[2:])
    other = 'B' if orient == 'A' else 'A'
    var = {o: variants(rows, o) for o in ('A', 'B')}
    pcs = {(k, h, t, o): Piece(rows, k, h, t, o) for k in range(1, 7) for h in (1, -1) for t in (False, True)
           for o in ('A', 'B')}
    used = {}
    aimed = layout != 'L1'

    def orient_of(irow, ipiece):
        if layout == 'L3':
            return orient if irow % 2 == 0 else other
        if layout == 'L4':
            return orient if (irow + ipiece) % 2 == 0 else other
        return orient

    def ptype(i, half):
        if layout == 'L1':
            return min(i + 1, 6)            # native order, then repeat the last type
        return max(range(1, 7), key=lambda k: (NSTOCK - used.get((k, half), 0), -k))

    def make(k, half, turn, o, xs, X, Y):
        pc = pcs[(k, half, turn, o)]
        R = aim_rotation(pc, xs, X, Y, ZF + 8) if aimed else np.eye(3)
        p = Placed(pc, R, (X, Y, 0))
        return p.moved((0, 0, ZF - p.pts()[:, 2].min()))

    def outer_x(p, xs):
        return p.proj(0).max() if xs > 0 else -p.proj(0).min()

    def inner_x(p, xs):
        return p.proj(0).min() if xs > 0 else -p.proj(0).max()

    placed = []
    wy = 21.0                                # nominal bar height for the coverage bookkeeping
    for ys in (1, -1):
        prev_row = []
        yedge = 0.0                          # projected |Y| of the previous row's outer edge
        irow = 0
        while True:
            y0 = yedge
            seg = x_segment(y0, y0 + wy)
            if seg is None or (envelope == 'inside' and y0 + wy / 2 > RMAX):
                break
            yc = ys * (y0 + wy / 2)
            row = []
            for xs in (1, -1):
                xe = seg[0]
                i = 0
                last = None
                while xe < seg[1]:
                    o = orient_of(irow, i)
                    half, turn = var[o][(xs, ys)]
                    k = ptype(i, half)
                    w = np.ptp(pcs[(k, half, turn, o)].V[:, :, 0])
                    if envelope == 'inside' and i > 0 and math.hypot(xe + w / 2, y0 + wy / 2) > RMAX:
                        break
                    p = make(k, half, turn, o, xs, xs * (xe + w / 2 + 2), yc)
                    if last is not None:
                        # start clear on the outer side, push inward against the previous piece
                        p = p.moved((xs * (xe - inner_x(p, xs) + 2.0) * (p.pts()[:, 2].mean() - ZT) / L, 0, 0))
                        p = push(p, (xs, 0, 0), [last])
                    elif seg[0] == 0.0:
                        # first piece next to the X = 0 plane: physical clearance GAP/2 from it
                        p = p.moved((xs * (GAP / 2 - (p.pts()[:, 0].min() if xs > 0 else -p.pts()[:, 0].max())), 0, 0))
                    else:
                        # first piece at the hole edge: projected inner edge at seg[0]
                        for _ in range(3):
                            p = p.moved((xs * (seg[0] - inner_x(p, xs)) * (p.pts()[:, 2].mean() - ZT) / L, 0, 0))
                    row.append(p)
                    last = p
                    used[(k, half)] = used.get((k, half), 0) + 1
                    xe = outer_x(p, xs)
                    i += 1
            if prev_row:
                # start the row clear of the previous one, then push it (as one body) toward it
                shift = max((ys * q.pts()[:, 1]).max() for q in prev_row) + 1.0 - min((ys * q.pts()[:, 1]).min() for q in row)
                row = [q.moved((0, ys * shift, 0)) for q in row]

                def clear(s):
                    return min(clearance(q.moved((0, -ys * s, 0)), prev_row) for q in row) >= GAP
                lo, hi = 0.0, 30.0
                for _ in range(14):
                    mid = 0.5 * (lo + hi)
                    lo, hi = (mid, hi) if clear(mid) else (lo, mid)
                row = [q.moved((0, -ys * lo, 0)) for q in row]
            else:
                shift = GAP / 2 - min((ys * q.pts()[:, 1]).min() for q in row)
                row = [q.moved((0, ys * shift, 0)) for q in row]
            placed += row
            prev_row = row
            yedge = max((ys * q.proj(1)).max() for q in row)
            irow += 1
    zmin = min(p.pts()[:, 2].min() for p in placed)
    placed = [p.moved((0, 0, ZF - zmin)) for p in placed]
    return placed, used


def build_slide(rows, orient, flags='', seed=None):
    """S1: the layout of slide p9 (HELIA_ECal_options_latest.pdf), cut as little as possible.
    Flat horizontal bars stacked outward from Y = 0. Units are rigid, uncut runs at native block spacing.
      - bar crossing the beam hole: on each side one half-sector, pieces m..1 with piece 1 at the hole edge
        (hole circle at the bar's inner |Y| edge, as drawn on the slide);
      - bar outside the hole: one native full sector m..1|1..m centred at X = 0.
    m = the longest run (<= 6) whose projected outer end stays within the outer circle (+ TOL) at the bar's outer
    |Y| edge: m = 6 means no cut; the outermost bars get cut (slide: blue 5..1|1..5, red 3 2 1 1 2 3).
    Outer corners not reached by a 6-piece run are left uncovered (no extensions), as on the slide.

    S2 = S1 + improvements with the same principle (uncut runs, few cuts, flat bars, SiPM facing the target),
    switched on by flag letters:
      c  one bar centred on Y = 0 (instead of two bars meeting at Y = 0): the stack edges then fall near the hole edge;
      h  only bars lying entirely inside the hole band (|Y| < RMIN) are split into two half-sector runs; a bar that
         reaches past the hole top becomes a full-sector bar (it may overlap the hole a little);
      e  split bars start on the hole circle at their OUTER |Y| edge (no uncovered slivers at the hole);
      x  a bar whose run ends more than 10 cm short of the outer circle gets an extension run 1..k (from an unused
         half-sector, one cut if k < 6) on that side, piece 1 next to the run end (its tilt restarts at 0 deg);
      f  each bar is fanned (turned about X, slide side-view option 2) so its mean axis is FAN deg further out than
         the track in Y, the same way for every bar;
      r  extensions first reuse cut-off leftover runs a..b (no new cut when used whole, one cut when shortened),
         and cut a fresh half-sector only when that is clearly better. A pre-pass seeds the pool with the leftovers
         that the bar cuts (outermost bars) will produce anyway.
    Orientation A: the layout is shifted so the LG tips are at ZF + READOUT (readout space starts at ZF).
    """
    if 'r' in flags and seed is None:
        pre = build_slide(rows, orient, flags.replace('r', ''), seed=[])
        return build_slide(rows, orient, flags, seed=pre[1].pop('_rowcut_leftovers'))
    var = variants(rows, orient)
    cache = {}

    def unit(m, half, turn, full, a=1):
        key = (m, half, turn, full, a)
        if key not in cache:
            etas = run_etas(m, 1) + run_etas(m, -1) if full else run_etas(m, half, a)
            lab = (''.join(str(k) for k in range(m, 0, -1)) + '|' + ''.join(str(k) for k in range(1, m + 1))) if full \
                else ''.join(str(k) for k in range(a, m + 1))
            cache[key] = Piece(rows, 1, half if not full else 0, turn, orient, etas=etas, label=lab)
        return cache[key]

    def at_front(p):
        return p.moved((0, 0, ZF - p.pts()[:, 2].min()))

    def chord(y):
        return math.sqrt(max(RMAX ** 2 - y ** 2, 0.0))

    def outer_x(p, xs):
        return p.proj(0).max() if xs > 0 else -p.proj(0).min()

    def inner_x(p, xs):
        return p.proj(0).min() if xs > 0 else -p.proj(0).max()

    st = dict(nhalf={1: 0, -1: 0}, cuts=0, unused=0, nrun=0, next=0, fan=[], reused=0, rowcut=[])
    pool = {1: [], -1: []}                      # leftover runs [a, b] per half-sector side
    if seed:
        for half, a, b in seed:
            pool[half].append([a, b])
            st['unused'] += 16 * (b - a + 1)

    def take(half, m, row_cut=True):
        st['nhalf'][half] += 1
        st['nrun'] += 1
        if m < 6:
            st['cuts'] += 1
            if row_cut:
                st['rowcut'].append((half, m + 1, 6))
            if not (row_cut and seed):             # seeded pool already holds the bar-cut leftovers
                st['unused'] += 16 * (6 - m)
                if 'r' in flags:
                    pool[half].append([m + 1, 6])

    def extend(row, last, xs, ys, yc, target):
        """append run 1..k after `last` on side xs so the bar reaches ~target (projected |X|)"""
        xe = outer_x(last, xs)
        if target - xe < 10:
            return
        half, turn = var[(xs, ys)]

        def place_run(a, b):
            q = at_front(Placed(unit(b, half, turn, False, a), np.eye(3), (0, yc, 0)))
            q = q.moved((xs * (xe + 2.0 - inner_x(q, xs)) * (q.pts()[:, 2].mean() - ZT) / L, 0, 0))
            return push(q, (xs, 0, 0), [last])
        cand = []                               # (score, kind, a, b, q)
        for k in range(1, 7):                   # fresh half-sector, pieces 1..k
            q = place_run(1, k)
            cuts = 1 if k < 6 else 0
            cand.append((abs(outer_x(q, xs) - target) + 20 * cuts + 5, 'fresh', 1, k, q))
        if 'r' in flags:
            for a, b in sorted({tuple(r) for r in pool[half]}):
                for c in range(a, b + 1):       # use a..c of leftover a..b (a cut if c < b)
                    q = place_run(a, c)
                    cuts = 1 if c < b else 0
                    cand.append((abs(outer_x(q, xs) - target) + 20 * cuts, 'pool', a, c, q, b))
        best_c = min(cand, key=lambda c_: c_[0])
        q = best_c[4]
        row.append(q)
        st['next'] += 1
        if best_c[1] == 'fresh':
            take(half, best_c[3], row_cut=False)
        else:
            a, c, b = best_c[2], best_c[3], best_c[5]
            pool[half].remove([a, b])
            st['reused'] += 1
            st['nrun'] += 1
            st['unused'] -= 16 * (c - a + 1)
            if c < b:
                st['cuts'] += 1
                pool[half].append([c + 1, b])

    def make_row(y0, y1, yc, ys):
        """y0, y1: projected |Y| range used for the hole / envelope decisions"""
        ylim = chord(min(y1, RMAX)) + TOL if y1 < RMAX else chord(0.5 * (y0 + RMAX)) + TOL
        target = chord(0.5 * (y0 + y1))
        row = []
        split = (y1 < RMIN) if 'h' in flags else (y0 < RMIN)
        if split:                                   # two half-sector runs from the hole edge
            ye = y1 if ('e' in flags and y1 < RMIN) else y0
            xin = math.sqrt(max(RMIN ** 2 - ye ** 2, 0.0))
            for xs in (1, -1):
                half, turn = var[(xs, ys)]
                best = None
                for m in range(6, 0, -1):
                    p = at_front(Placed(unit(m, half, turn, False), np.eye(3), (0, yc, 0)))
                    for _ in range(3):
                        p = p.moved((xs * (xin - inner_x(p, xs)) * (p.pts()[:, 2].mean() - ZT) / L, 0, 0))
                    best = p
                    if outer_x(p, xs) <= ylim:
                        break
                row.append(best)
                m = len(best.pc.etas) // 4
                take(half, m)
                if 'x' in flags and m == 6:
                    extend(row, best, xs, ys, yc, target)
        else:                                       # full sector m..1|1..m centred
            turn = var[(1, ys)][1]
            assert var[(-1, ys)][1] == turn
            best = None
            for m in range(6, 0, -1):
                p = at_front(Placed(unit(m, 0, turn, True), np.eye(3), (0, yc, 0)))
                best = p
                if max(outer_x(p, 1), outer_x(p, -1)) <= ylim:
                    break
            row.append(best)
            m = len(best.pc.etas) // 8
            take(1, m)
            take(-1, m)
            st['nrun'] -= 1
            if 'x' in flags and m == 6:
                for xs in (1, -1):
                    extend(row, best, xs, ys, yc, target)
        if 'f' in flags:
            allc = np.concatenate([q.pts() for q in row])
            c0 = allc.mean(0)
            ad = np.concatenate([q.A * np.sign(q.A[:, 2:3]) for q in row])
            a_m = math.degrees(math.atan2(ad[:, 1].mean(), ad[:, 2].mean()))
            th = math.degrees(math.atan2(c0[1], c0[2] - ZT))
            sgn = ys if abs(c0[1]) > 1 else 1
            tgt = th + sgn * FAN
            Rx = rot_x(-math.radians(tgt - a_m))
            row = [at_front(Placed(q.pc, Rx @ q.R, Rx @ (q.t - c0) + c0)) for q in row]
            st['fan'].append(tgt - a_m)
        return row

    def push_row(row, prev_row, ys):
        shift = max((ys * q.pts()[:, 1]).max() for q in prev_row) + 1.0 - min((ys * q.pts()[:, 1]).min() for q in row)
        row = [q.moved((0, ys * shift, 0)) for q in row]

        def clear(s_):
            return min(clearance(q.moved((0, -ys * s_, 0)), prev_row) for q in row) >= GAP
        lo, hi = 0.0, 30.0
        for _ in range(14):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if clear(mid) else (lo, mid)
        return [q.moved((0, -ys * lo, 0)) for q in row]

    placed = []
    wy = 21.0
    central = None
    if 'c' in flags:
        central = make_row(0.0, wy / 2, 0.0, 1)
        ym = 0.5 * (min(q.pts()[:, 1].min() for q in central) + max(q.pts()[:, 1].max() for q in central))
        central = [q.moved((0, -ym, 0)) for q in central]
        placed += central
    for ys in (1, -1):
        prev_row = central or []
        yedge = max((ys * q.proj(1)).max() for q in central) if central else 0.0
        while True:
            y0, y1 = yedge, yedge + wy
            if y0 + wy / 2 >= RMAX:                         # bar centre beyond the outer circle: stop
                break
            row = make_row(y0, y1, ys * (y0 + wy / 2), ys)
            if prev_row:
                row = push_row(row, prev_row, ys)
            else:
                shift = GAP / 2 - min((ys * q.pts()[:, 1]).min() for q in row)
                row = [q.moved((0, ys * shift, 0)) for q in row]
            placed += row
            prev_row = row
            yedge = max((ys * q.proj(1)).max() for q in row)
    zmin = min(p.pts()[:, 2].min() for p in placed)
    zfront = ZF + (READOUT if orient == 'A' else 0.0)
    placed = [p.moved((0, 0, zfront - zmin)) for p in placed]
    nh = st['nhalf']
    used = {('half-sectors', 'z>0 side'): nh[1], ('half-sectors', 'z<0 side'): nh[-1]}
    rowlabels = [f"{p.pc.label}@Y={p.t[1]:.0f}" for p in placed if p.t[1] > -1 and (p.t[0] >= 0 or '|' in p.pc.label)]
    used['_notes'] = [
        f"- slide-style rigid runs: {st['nrun']}; half-sectors used {nh[1] + nh[-1]} of 64 (per side {nh[1]} / {nh[-1]} of 32); "
        f"cuts {st['cuts']}; blocks cut off and left over {st['unused']}",
        f"- runs, upper half (label@Y, X > 0 side for split bars): {', '.join(rowlabels)}",
        f"- S2 options '{flags}': extension runs {st['next']} ({st['reused']} from leftovers); bar fan turns (deg): "
        f"{', '.join(f'{d:+.1f}' for d in st['fan']) if st['fan'] else 'none'}",
        f"- leftover runs still unused: {sorted(tuple(r) for r in pool[1])} (z>0 side), {sorted(tuple(r) for r in pool[-1])} (z<0 side)"
        + (f"; bar-cut leftovers seeded {len(seed)}, produced in this pass {len(st['rowcut'])}" if seed else ''),
        f"- front of the layout (LG tips / block faces) at z = {zfront:.2f} cm"
        + (f" (readout space {READOUT:.2f} cm in front starts at the old EC front {ZF})" if orient == 'A' else ''),
    ]
    used['_rowcut_leftovers'] = st['rowcut']
    return placed, used


# ----------------------------------------------------------------------------- ray tracing

def block_planes(V):
    cen = V.mean(1)
    n = np.empty((V.shape[0], 6, 3))
    for f, (a, b, c) in enumerate(FACES):
        nn = np.cross(V[:, b] - V[:, a], V[:, c] - V[:, a])
        nn /= np.linalg.norm(nn, axis=1)[:, None]
        s = np.sign(np.einsum('ij,ij->i', nn, V[:, a] - cen))
        n[:, f] = nn * s[:, None]
    d = np.stack([np.einsum('ij,ij->i', n[:, f], V[:, FACE_V[f]].mean(1)) for f in range(6)], 1)
    return n, d


def trace(V, o, D, cone_deg=2.5, return_best=False):
    """absorber path length along rays o + t D (D unit, (N,3)) through convex blocks V (B,8,3)."""
    n, d = block_planes(V)
    cdir = V.mean(1) - o
    cdir /= np.linalg.norm(cdir, axis=1)[:, None]
    no_all = np.einsum('k,bfk->bf', o, n)
    path = np.zeros(len(D))
    best = np.full(len(D), -1)
    for i0 in range(0, len(D), 500):
        Dc = D[i0:i0 + 500]
        sel = (Dc @ cdir.T) > math.cos(math.radians(cone_deg))
        bi = np.unique(np.nonzero(sel)[1])
        if len(bi) == 0:
            continue
        nd = np.einsum('rk,bfk->rbf', Dc, n[bi])
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (d[bi] - no_all[bi])[None] / nd
        tin = np.where(nd < 0, t, -np.inf).max(2)
        tout = np.where(nd > 0, t, np.inf).min(2)
        Lb = np.clip(tout - tin, 0, None)
        path[i0:i0 + 500] = Lb.sum(1)
        best[i0:i0 + 500] = np.where(Lb.max(1) > 0, bi[Lb.argmax(1)], -1)
    return (path, best) if return_best else path


NRAYS = 200000


def trace_annulus(placed):
    """Uniformly random rays (fixed seed) over the annulus at z = ZF: no aliasing with straight cracks.
    Returns X, Y, absorber path (cm), piece type of the block with the longest path (0 if none)."""
    rng = np.random.default_rng(12345)
    r = np.sqrt(rng.uniform(RMIN ** 2, RMAX ** 2, NRAYS))
    ph = rng.uniform(0, 2 * math.pi, NRAYS)
    # sort spatially (coarse cells) so each 500-ray chunk of the tracer only meets nearby blocks
    order = np.lexsort((np.floor(r * np.sin(ph) / 5), np.floor(r * np.cos(ph) / 5)))
    r, ph = r[order], ph[order]
    X, Y = r * np.cos(ph), r * np.sin(ph)
    D = np.stack([X, Y, np.full_like(X, L)], 1)
    D /= np.linalg.norm(D, axis=1)[:, None]
    path, best = trace(np.concatenate([p.V for p in placed]), np.array([0, 0, ZT]), D, return_best=True)
    btype = np.concatenate([p.pc.btype for p in placed])
    return X, Y, path, np.where(best >= 0, btype[np.clip(best, 0, None)], 0)


def incidence(placed):
    out = []
    for p in placed:
        c = p.V.mean(1)
        tr = c - np.array([0, 0, ZT])
        tr /= np.linalg.norm(tr, axis=1)[:, None]
        ang = np.degrees(np.arccos(np.clip(np.abs(np.einsum('ij,ij->i', tr, p.A)), 0, 1)))
        for b in range(len(c)):
            out.append((c[b, 0], c[b, 1], ang[b], p.pc.btype[b]))
    return np.array(out)


# ----------------------------------------------------------------------------- validation

def validate(rows, outdir):
    """Check the port on one native sPHENIX sector (both halves): clearance between neighbouring blocks and
    LG frusta, and the ray trace from the sPHENIX IP (expect ~uniform depth with thin cracks)."""
    V = np.array([[[r[f'v{i}{c}'] for c in 'xyz'] for i in range(8)] for r in rows])
    A = np.array([[r['ax'], r['ay'], r['az']] for r in rows])
    F = lg_frustum(V, A, np.array([r['LG'] for r in rows]), np.array([r['LG_taper'] for r in rows]))
    cen = V.mean(1)
    pi, qi = [], []
    for i in range(len(V)):
        for j in range(i + 1, len(V)):
            if np.linalg.norm(cen[i] - cen[j]) < 8.0:
                pi.append(i)
                qi.append(j)
    sep = separation(V[pi], V[qi])
    sepf = np.minimum(separation(F[pi], V[qi]), separation(F[qi], V[pi]))
    sepff = separation(F[pi], F[qi])
    lines = ["# Validation on one native sPHENIX sector (192 blocks, both halves)", "",
             f"- neighbour block pairs (centres < 8 cm): {len(sep)}; SAT separation min {sep.min():.4f} cm, "
             f"median {np.median(sep):.4f} cm; pairs overlapping by > 0.001 cm: {(sep < -0.001).sum()} "
             f"(sPHENIX assembly_spacing 0.019 cm)",
             f"- LG frustum vs neighbour block: min {sepf.min():.4f} cm; LG frustum vs neighbour LG frustum: min {sepff.min():.4f} cm"]
    r0 = 97.0
    phis = np.radians(np.linspace(-15.0, 3.0, 181))
    zs = np.linspace(-150, 150, 601)
    PH, ZZ = np.meshgrid(phis, zs)
    D = np.stack([np.tan(PH.ravel()) * r0, np.full(PH.size, r0), ZZ.ravel()], 1)
    D /= np.linalg.norm(D, axis=1)[:, None]
    path = trace(V, np.zeros(3), D, cone_deg=5.0) / X0
    xa = D[:, 0] / D[:, 1] * r0
    za = D[:, 2] / D[:, 1] * r0
    # sector interior as seen from the IP: between the outermost block LG-face corners, minus 1 cm
    fx = V[:, :4, 0] / V[:, :4, 1] * r0
    inner = (xa > fx.min() + 1) & (xa < fx.max() - 1) & (np.abs(za) < 130) & (np.abs(za) > 2)
    p = path[inner]
    lines.append(f"- rays from the sPHENIX IP inside the sector (|z| 2..130 cm at r = 97): {inner.sum()}; absorber median "
                 f"{np.median(p):.1f} X0, 1 % quantile {np.percentile(p, 1):.1f} X0, fraction < 10 X0 {(p < 10).mean():.4f}, "
                 f"no absorber {(p == 0).mean():.4f}")
    lines.append("")
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(13, 4.5))
    sc = ax.scatter(za, xa, c=np.clip(path, 0, 30), s=1.5, marker='s', vmin=0, vmax=30)
    fig.colorbar(sc, label='absorber along ray (X0)')
    ax.set_xlabel('z at r = 97 cm (cm)')
    ax.set_ylabel('azimuthal x at r = 97 cm (cm)')
    ax.set_title('native sPHENIX sector seen from its IP (check of the port and the tracer)')
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, 'validate_native_sector.png'), dpi=110)
    plt.close(fig)
    return lines


# ----------------------------------------------------------------------------- report

def report(name, orient, envelope, placed, used, X, Y, path, rtype, inc, outdir):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    R = np.hypot(X, Y)
    inann = (R > RMIN) & (R < RMAX)
    lx0 = path / X0
    allp = np.concatenate([p.pts() for p in placed])
    cen = np.concatenate([p.V.mean(1) for p in placed])
    rc = np.hypot(cen[:, 0], cen[:, 1]) * L / (cen[:, 2] - ZT)
    vv = np.concatenate([p.V.reshape(-1, 3) for p in placed])
    rv = np.hypot(vv[:, 0], vv[:, 1]) * L / (vv[:, 2] - ZT)
    notes = used.pop('_notes', [])
    used.pop('_rowcut_leftovers', None)
    btypes = np.concatenate([p.pc.btype for p in placed])
    by_type = [int((btypes == kk).sum()) // 16 for kk in range(1, 7)]
    over = {s: v for s, v in used.items() if v > NSTOCK}
    nblk = len(btypes)
    nA = sum(len(p.pc.btype) // 16 for p in placed if p.pc.orient == 'A')
    tag = f'{name}_{orient}_{envelope}' + ('' if GAP == 0.5 else f'_gap{GAP:g}')
    a = lx0[inann]
    b = lx0[(R > RMIN + 10) & (R < RMAX - 10)]
    lines = [
        f"## {name}, orientation {orient}, envelope {envelope}, gap {GAP:g} cm",
        "",
        f"- pieces (4-block groups) {nblk // 16} ({nA} with the SiPM end facing the target), blocks {nblk}, readout channels {4 * nblk}",
        *notes,
        f"- pieces per type 1..6: {by_type}; (type, side) over the stock of {NSTOCK}: {over if over else 'none'}",
        f"- z used: {allp[:, 2].min():.1f} .. {allp[:, 2].max():.1f} cm (old EC {ZF:.1f} .. {ZEND_OLD:.1f})",
        f"- block corners projected to z = ZF: R {rv.min():.1f} .. {rv.max():.1f} cm (annulus {RMIN:.0f} .. {RMAX:.0f}); "
        f"blocks with projected centre R < {RMIN:.0f}: {(rc < RMIN).sum()}, R > {RMAX:.0f}: {(rc > RMAX).sum()}",
        f"- {inann.sum()} uniformly random rays from the target over the annulus: absorber median {np.median(a):.1f} X0; "
        f"no absorber {(a == 0).mean():.3f}; < 5 X0 {(a < 5).mean():.3f}; < 10 X0 {(a < 10).mean():.3f}; "
        f"< 15 X0 {(a < 15).mean():.3f}",
        f"- interior band R {RMIN + 10:.0f}..{RMAX - 10:.0f} cm (edges excluded): no absorber {(b == 0).mean():.3f}; "
        f"< 5 X0 {(b < 5).mean():.3f}; < 10 X0 {(b < 10).mean():.3f}",
        f"- incidence (track vs fiber axis) per block: median {np.median(inc[:, 2]):.1f} deg, "
        f"10-90 % {np.percentile(inc[:, 2], 10):.1f}-{np.percentile(inc[:, 2], 90):.1f} deg, max {inc[:, 2].max():.1f} deg; "
        f"blocks < 1 deg: {(inc[:, 2] < 1).mean():.3f}",
    ]
    lines.append(f"- blocks used: {nblk} of the 6144 sPHENIX blocks ({nblk / 6144:.0%})")
    for k in range(1, 7):
        s = inc[inc[:, 3] == k]
        dk = lx0[inann & (rtype == k)]
        if len(s):
            lines.append(f"  - type {k}: {len(s) // 16} pieces, incidence median {np.median(s[:, 2]):.1f}, max {s[:, 2].max():.1f} deg; "
                         f"rays mainly in this type: {len(dk)}, depth median {np.median(dk):.1f} X0, < 15 X0 {(dk < 15).mean():.3f}, "
                         f"< 10 X0 {(dk < 10).mean():.3f}")
    lines.append("")

    cmap = plt.get_cmap('tab10')
    fig, ax = plt.subplots(1, 3, figsize=(22, 7.2))
    polys, cols, ec = [], [], []
    for p in placed:
        for b in range(len(p.V)):
            v = p.V[b]
            s = L / (v[:, 2] - ZT)
            polys.append(hull2d(np.stack([v[:, 0] * s, v[:, 1] * s], 1)))
            cols.append(cmap(p.pc.btype[b] - 1))
            ec.append('k' if p.pc.orient == 'A' else 'w')
    ax[0].add_collection(PolyCollection(polys, facecolors=cols, edgecolors=ec, linewidths=0.15))
    ax[0].set_title(f'{tag}: blocks seen from the target (colour = piece type 1..6;\n'
                    'black edges = SiPM facing target, white = SiPM downstream)')
    sc = ax[1].scatter(X, Y, c=np.clip(lx0, 0, 30), s=0.4, marker='.', cmap='viridis', vmin=0, vmax=30, linewidths=0)
    fig.colorbar(sc, ax=ax[1], label='absorber along the track from the target (X0, clipped at 30)')
    ax[1].set_title('absorber path length')
    sc = ax[2].scatter(inc[:, 0], inc[:, 1], c=inc[:, 2], s=5, cmap='plasma', vmin=0, vmax=40)
    fig.colorbar(sc, ax=ax[2], label='track vs fiber axis (deg)')
    ax[2].set_title('incidence angle per block (at block centre)')
    for a_ in ax:
        for r in (RMIN, RMAX):
            a_.add_patch(plt.Circle((0, 0), r, fill=False, color='r', lw=1.0))
        a_.set_aspect('equal')
        a_.set_xlim(-RMAX - 45, RMAX + 45)
        a_.set_ylim(-RMAX - 45, RMAX + 45)
        a_.set_xlabel('X (cm)')
        a_.set_ylabel('Y (cm)')
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, f'{tag}_front.png'), dpi=110)
    plt.close(fig)

    fig, ax = plt.subplots(2, 1, figsize=(17, 11))
    ycs = sorted({round(p.t[1], 1) for p in placed if p.t[1] < 0}, key=lambda y: abs(y + RMIN + 40))
    yb = ycs[0]
    for p in [p for p in placed if abs(p.t[1] - yb) < 3]:
        for b in range(0, len(p.V), 4):
            ax[0].fill(*hull2d(p.V[b][:, [0, 2]]).T, color=cmap(p.pc.btype[b] - 1), alpha=0.75, ec='k', lw=0.3)
            ax[0].fill(*hull2d(p.F[b][:, [0, 2]]).T, color='0.6', ec='k', lw=0.3)
    for p in [p for p in placed if p.proj(0).min() < 30 and p.proj(0).max() > 10]:
        for b in range(4):
            ax[1].fill(*hull2d(p.V[b][:, [1, 2]]).T, color=cmap(p.pc.btype[b] - 1), alpha=0.75, ec='k', lw=0.3)
            ax[1].fill(*hull2d(p.F[b][:, [1, 2]]).T, color='0.6', ec='k', lw=0.3)
    for a_, lab in zip(ax, ('X', 'Y')):
        for u in np.linspace(-RMAX, RMAX, 23):
            a_.plot([u * (ZF - 25 - ZT) / L, u * (ZEND_OLD + 5 - ZT) / L], [ZF - 25, ZEND_OLD + 5], 'r-', lw=0.4)
        a_.axhline(ZF, color='b', lw=0.6)
        a_.axhline(ZEND_OLD, color='b', lw=0.6, ls='--')
        a_.set_aspect('equal')
        a_.set_xlim(-RMAX - 45, RMAX + 45)
        a_.set_ylim(ZF - 25, ZEND_OLD + 5)
        a_.set_xlabel(f'{lab} (cm)')
        a_.set_ylabel('z (cm)')
    ax[0].set_title(f'{tag} top view (XZ), bar near Y = {yb:.0f} cm, one phi column; grey = light guides + SiPM; '
                    'red = tracks; blue = old EC z range')
    ax[1].set_title(f'{tag} side view (YZ), pieces at projected X 10..30 cm, first eta row of each')
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, f'{tag}_views.png'), dpi=110)
    plt.close(fig)

    with open(os.path.join(outdir, f'{tag}_pieces.csv'), 'w', newline='') as fo:
        w = csv.writer(fo)
        w.writerow(['type', 'half', 'turn_az', 'orient', 'tx', 'ty', 'tz'] + [f'R{i}{j}' for i in range(3) for j in range(3)]
                   + ['etas', 'label'])
        for p in placed:
            w.writerow([p.pc.k, p.pc.half, int(p.pc.turn), p.pc.orient] + [f'{v:.4f}' for v in p.t]
                       + [f'{v:.6f}' for v in p.R.ravel()] + [' '.join(map(str, p.pc.etas)), p.pc.label])
    return lines


def main(argv):
    csvpath, outdir = argv[0], argv[1]
    rest = argv[2:]
    global GAP
    global TOL, FAN
    opts = {'--orient': 'A', '--envelope': 'cover', '--gap': str(GAP), '--tol': str(TOL), '--fan': str(FAN)}
    for o in list(opts):
        if o in rest:
            i = rest.index(o)
            opts[o] = rest[i + 1]
            rest = rest[:i] + rest[i + 2:]
    GAP = float(opts['--gap'])
    TOL = float(opts['--tol'])
    FAN = float(opts['--fan'])
    rows = load_blocks(csvpath)
    os.makedirs(outdir, exist_ok=True)
    if rest == ['validate']:
        out = validate(rows, outdir)
        fn = os.path.join(outdir, 'validate.md')
        open(fn, 'w').write('\n'.join(out) + '\n')
        print('\n'.join(out))
        return
    out = []
    for lay in rest or ['L1', 'L2']:
        env = f'tol{TOL:g}' if lay.startswith('S') else opts['--envelope']
        placed, used = build(rows, lay, opts['--orient'], opts['--envelope'])
        X, Y, path, rtype = trace_annulus(placed)
        new = report(lay, opts['--orient'], env, placed, used, X, Y, path, rtype, incidence(placed), outdir)
        print('\n'.join(new), flush=True)
        out += new
    envs = f"tol{TOL:g}" if all(r.startswith('S') for r in rest) else opts['--envelope']
    fn = os.path.join(outdir, f"summary_{opts['--orient']}_{envs}_gap{GAP:g}_{'_'.join(rest)}.md")
    hdr = [f"# Layout study (generated by layout_study.py {' '.join(argv[2:])})", "",
           f"SIDIS FA: target z = {ZT}, front z = {ZF}, annulus R {RMIN:.0f}-{RMAX:.0f} cm, X0 = {X0} cm, "
           f"gap {GAP} cm, aim offset {DELTA} deg.", ""]
    open(fn, 'w').write('\n'.join(hdr + out) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
