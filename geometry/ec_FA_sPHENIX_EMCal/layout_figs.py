#!/usr/bin/env python3
"""Figures for layout_study.md, rebuilt from the piece tables written by layout_study.py (no re-packing).

Usage: python3 -I layout_figs.py   (run in this folder; writes layout/figs/*.png)
"""
import csv
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout_study as ls  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

OUT = 'layout/figs'
CMAP = plt.get_cmap('tab10')
MRPC_Z = (433.585, 436.415)       # FA MRPC in the lite gcard (z = 435 +- 1.415 cm)
READOUT = 7.5                      # TDR Fig. 3.12: light guides + electronics + cables, cm


def load_layout(rows, tag):
    pcs = {}
    placed = []
    for r in csv.DictReader(open(f'layout/{tag}_pieces.csv')):
        key = (int(r['type']), int(r['half']), bool(int(r['turn_az'])), r['orient'], r.get('etas', ''))
        if key not in pcs:
            etas = [int(e) for e in r['etas'].split()] if r.get('etas') else None
            pcs[key] = ls.Piece(rows, *key[:4], etas=etas, label=r.get('label', ''))
        R = np.array([float(r[f'R{i}{j}']) for i in range(3) for j in range(3)]).reshape(3, 3)
        placed.append(ls.Placed(pcs[key], R, (float(r['tx']), float(r['ty']), float(r['tz']))))
    return placed


def depth_image(placed, x0, x1, y0, y1, pix):
    xs = np.arange(x0 + pix / 2, x1, pix)
    ys = np.arange(y0 + pix / 2, y1, pix)
    X, Y = np.meshgrid(xs, ys)
    order = np.lexsort((np.floor(Y.ravel() / 5), np.floor(X.ravel() / 5)))
    D = np.stack([X.ravel(), Y.ravel(), np.full(X.size, ls.L)], 1)[order]
    D /= np.linalg.norm(D, axis=1)[:, None]
    p = np.empty(X.size)
    p[order] = ls.trace(np.concatenate([q.V for q in placed]), np.array([0, 0, ls.ZT]), D)
    img = (p / ls.X0).reshape(X.shape)
    R = np.hypot(X, Y)
    img[(R < ls.RMIN) | (R > ls.RMAX)] = np.nan
    return img


def fig_unit(rows):
    """One native half-sector, one phi column, side view: the cut pieces 1-6."""
    fig, ax = plt.subplots(figsize=(14, 4.6))
    for r in rows:
        if r['phi_bin'] != 1 or r['cz'] < 0:
            continue
        V = np.array([[r[f'v{i}{c}'] for c in 'xyz'] for i in range(8)])
        A = np.array([r['ax'], r['ay'], r['az']])
        F = ls.lg_frustum(V[None], A[None], np.array([r['LG']]), np.array([r['LG_taper']]))[0]
        k = (int(r['eta_row']) - 101) // 4 + 1
        ax.fill(*ls.hull2d(V[:, [2, 1]]).T, color=CMAP(k - 1), alpha=0.8, ec='k', lw=0.4)
        ax.fill(*ls.hull2d(F[:, [2, 1]]).T, color='0.6', ec='k', lw=0.4)
    for k, zc in enumerate([10.8, 32.5, 54.8, 78.2, 103.6, 131.4], 1):
        ax.text(zc, 116, f'piece {k}', ha='center', color=CMAP(k - 1), fontsize=11, weight='bold')
    ax.annotate('to the sPHENIX IP\n(r = 0)', xy=(5, 92), xytext=(5, 85), ha='center', fontsize=9,
                arrowprops=dict(arrowstyle='<-'))
    ax.set_xlabel('z along the sector (cm)   ->  in SoLID this becomes X (along a bar)')
    ax.set_ylabel('radius r (cm)  ->  in SoLID: z (beam)')
    ax.set_title('Unit of the layout: one sPHENIX half-sector (one of its 4 phi columns), cut every 4 blocks into pieces 1-6.\n'
                 'Grey = light guides on the narrow block face, facing the IP (in SoLID: facing the target, orientation A). '
                 'Block tilt grows 0 -> 46 deg.')
    ax.set_aspect('equal')
    ax.set_xlim(-3, 152)
    ax.set_ylim(84, 121)
    fig.tight_layout()
    fig.savefig(f'{OUT}/unit_half_sector.png', dpi=110)
    plt.close(fig)


def fig_front(placed, tag, title):
    fig, ax = plt.subplots(1, 2, figsize=(17, 7.6))
    polys, cols, ec = [], [], []
    for p in placed:
        for b in range(len(p.V)):
            v = p.V[b]
            s = ls.L / (v[:, 2] - ls.ZT)
            polys.append(ls.hull2d(np.stack([v[:, 0] * s, v[:, 1] * s], 1)))
            cols.append(CMAP(p.pc.btype[b] - 1))
            ec.append('k' if p.pc.orient == 'A' else 'w')
    ax[0].add_collection(PolyCollection(polys, facecolors=cols, edgecolors=ec, linewidths=0.12))
    for k in range(1, 7):
        ax[0].plot([], [], 's', color=CMAP(k - 1), label=f'piece type {k}')
    ax[0].legend(loc='upper right', fontsize=8, framealpha=0.9)
    for p in placed:
        if p.pc.label:
            c = p.V.reshape(-1, 3).mean(0)
            s = ls.L / (c[2] - ls.ZT)
            ax[0].text(c[0] * s, c[1] * s, p.pc.label, ha='center', va='center', fontsize=6.5, color='w', weight='bold')
    ax[0].set_title('blocks as seen from the target (projected to the front plane)')
    img = depth_image(placed, 0, 225, -225, 225, 0.5)
    im = ax[1].imshow(img, origin='lower', extent=(0, 225, -225, 225), cmap='viridis', vmin=0, vmax=24,
                      interpolation='nearest')
    fig.colorbar(im, ax=ax[1], label='absorber along the straight track from the target (X0)')
    ax[1].set_title('absorber depth seen from the target (right half, 0.5 cm pixels)')
    for a in ax:
        for r in (ls.RMIN, ls.RMAX):
            a.add_patch(plt.Circle((0, 0), r, fill=False, color='r', lw=1.0))
        a.set_aspect('equal')
        a.set_xlabel('X (cm)')
        a.set_ylabel('Y (cm)')
    ax[0].set_xlim(-265, 265)
    ax[0].set_ylim(-265, 265)
    ax[1].set_xlim(0, 230)
    ax[1].set_ylim(-230, 230)
    fig.suptitle(title, fontsize=13)
    fig.tight_layout()
    fig.savefig(f'{OUT}/{tag}_front.png', dpi=100)
    plt.close(fig)


def fig_top(placed, tag, title, ybar=-141):
    """top view of one bar with the MRPC and the sPHENIX readout space drawn"""
    fig, ax = plt.subplots(figsize=(16, 5.2))
    ys = sorted({round(p.t[1], 1) for p in placed}, key=lambda y: abs(y - ybar))
    yb = ys[0]
    for p in placed:
        if abs(p.t[1] - yb) > 3:
            continue
        for b in range(1, len(p.V), 4):
            ax.fill(*ls.hull2d(p.V[b][:, [0, 2]]).T, color=CMAP(p.pc.btype[b] - 1), alpha=0.8, ec='k', lw=0.3)
            ax.fill(*ls.hull2d(p.F[b][:, [0, 2]]).T, color='0.55', ec='k', lw=0.3)
    ax.axhspan(*MRPC_Z, color='orange', alpha=0.5)
    if '_A_' in tag:
        ax.axhspan(ls.ZF, ls.ZF + ls.READOUT, facecolor='none', hatch='///', edgecolor='0.4', lw=0)
        ax.text(255, ls.ZF + 1.2, 'readout space (SiPM boards, cables)', fontsize=9, color='0.3', ha='right')
    ax.text(-255, MRPC_Z[1] + 0.3, 'FA MRPC (lite gcard)', fontsize=9, color='darkorange')
    ax.axhline(ls.ZF, color='b', lw=0.8)
    ax.text(-255, ls.ZF + 0.4, 'old EC front z = 439.2', fontsize=9, color='b')
    ax.axhline(ls.ZEND_OLD, color='b', lw=0.8, ls='--')
    ax.text(-255, ls.ZEND_OLD - 2.2, 'old EC back z = 489.7', fontsize=9, color='b')
    for u in np.linspace(-220, 220, 23):
        ax.plot([u * (425 - ls.ZT) / ls.L, u * (ls.ZEND_OLD + 3 - ls.ZT) / ls.L], [425, ls.ZEND_OLD + 3], 'r-', lw=0.35)
    ax.set_aspect('equal')
    ax.set_xlim(-260, 260)
    ax.set_ylim(425, ls.ZEND_OLD + 3)
    ax.set_xlabel('X (cm)')
    ax.set_ylabel('z (cm)')
    ax.set_title(f'{title}: top view of the bar at Y = {yb:.0f} cm (one phi column). Grey = light guides '
                 f'(+ SiPM side); red = straight tracks from the target')
    fig.tight_layout()
    fig.savefig(f'{OUT}/{tag}_top.png', dpi=100)
    plt.close(fig)


def fig_side(placed, tag, title):
    fig, ax = plt.subplots(figsize=(16, 4.8))
    for p in placed:
        for b in range(len(p.V)):
            cx = p.V[b].mean(0)[0]
            if not 25 < cx < 31:                     # blocks of one eta position near X = 28 cm
                continue
            ax.fill(*ls.hull2d(p.V[b][:, [1, 2]]).T, color=CMAP(p.pc.btype[b] - 1), alpha=0.8, ec='k', lw=0.3)
            ax.fill(*ls.hull2d(p.F[b][:, [1, 2]]).T, color='0.55', ec='k', lw=0.3)
    for u in np.linspace(-220, 220, 23):
        ax.plot([u * (430 - ls.ZT) / ls.L, u * (480 - ls.ZT) / ls.L], [430, 480], 'r-', lw=0.35)
    ax.axhline(ls.ZF, color='b', lw=0.8)
    ax.set_aspect('equal')
    ax.set_xlim(-245, 245)
    ax.set_ylim(430, 480)
    ax.set_xlabel('Y (cm)')
    ax.set_ylabel('z (cm)')
    ax.set_title(f'{title}: side view (YZ) of the blocks at X = 25-31 cm (one eta position); '
                 'each bar is a wedge (4 phi blocks fanned)')
    fig.tight_layout()
    fig.savefig(f'{OUT}/{tag}_side.png', dpi=100)
    plt.close(fig)


def fig_zoom(layouts):
    fig, ax = plt.subplots(1, len(layouts), figsize=(4.6 * len(layouts), 5))
    for a, (tag, title, placed) in zip(ax, layouts):
        img = depth_image(placed, 100, 160, -150, -90, 0.1)
        im = a.imshow(img, origin='lower', extent=(100, 160, -150, -90), cmap='viridis', vmin=0, vmax=24,
                      interpolation='nearest')
        a.set_title(title, fontsize=10)
        a.set_xlabel('X (cm)')
    ax[0].set_ylabel('Y (cm)')
    fig.colorbar(im, ax=ax, label='absorber along track (X0)', shrink=0.8)
    fig.suptitle('Zoom 60 x 60 cm (0.1 cm pixels): cracks seen from the target. Dark lines = tracks that miss absorber', fontsize=12)
    fig.savefig(f'{OUT}/zoom_cracks.png', dpi=100, bbox_inches='tight')
    plt.close(fig)


def fig_per_type():
    def parse(fn, which):
        txt = open(fn).read()
        secs = re.split(r'\n## ', txt)
        sec = [s for s in secs if s.startswith(which)][0]
        out = {}
        for m in re.finditer(r'type (\d): \d+ pieces, incidence median ([\d.]+), max [\d.]+ deg; rays mainly in this type: \d+, '
                             r'depth median ([\d.]+) X0, < 15 X0 ([\d.]+)', sec):
            out[int(m.group(1))] = tuple(float(m.group(i)) for i in (2, 3, 4))
        return out
    d1 = parse('layout/summary_A_cover_gap0.5_L1_L2_L3_L4.md', 'L1,')
    d2 = parse('layout/summary_A_cover_gap0.5_L1_L2_L3_L4.md', 'L2,')
    k = np.arange(1, 7)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.3))
    ax[0].plot(k, [d1[i][0] for i in k], 'o-', label='L1 native tilt')
    ax[0].plot(k, [d2[i][0] for i in k], 's-', label='L2 re-aimed')
    ax[0].set_ylabel('median track-vs-fiber angle (deg)')
    ax[0].set_title('incidence angle per piece type')
    ax[1].plot(k, [d1[i][1] for i in k], 'o-', label='L1 native tilt')
    ax[1].plot(k, [d2[i][1] for i in k], 's-', label='L2 re-aimed')
    ax[1].axhline(20.1, color='0.5', ls=':', label='sPHENIX design (TDR 20.1 X0)')
    ax[1].set_ylabel('median absorber depth along track (X0)')
    ax[1].set_title('depth seen by tracks, per piece type')
    for a in ax:
        a.set_xlabel('piece type (1 = sector centre, 6 = sector end)')
        a.legend()
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(f'{OUT}/per_type.png', dpi=100)
    plt.close(fig)


def fig_empty(rows, items):
    """where tracks see no absorber: S1 vs S2 (random rays, as in the summary numbers)"""
    fig, ax = plt.subplots(1, len(items), figsize=(7.5 * len(items), 7.5))
    for a, (tag, title, gap) in zip(ax, items):
        ls.GAP = gap
        placed = load_layout(rows, tag)
        X, Y, p, t = ls.trace_annulus(placed)
        z = p == 0
        a.scatter(X[z], Y[z], s=0.4, color='crimson')
        for r in (ls.RMIN, ls.RMAX):
            a.add_patch(plt.Circle((0, 0), r, fill=False, color='k', lw=0.8))
        a.set_aspect('equal')
        a.set_xlim(-235, 235)
        a.set_ylim(-235, 235)
        a.set_xlabel('X (cm)')
        a.set_ylabel('Y (cm)')
        a.set_title(f'{title}\nred = tracks with no absorber: {z.mean() * 100:.1f} % of the annulus', fontsize=11)
    fig.tight_layout()
    fig.savefig(f'{OUT}/empty_S1_vs_S2.png', dpi=90)
    plt.close(fig)


def main_s1():
    rows = ls.load_blocks('module/sphenix_sector_blocks.csv')
    ls.GAP = 0.5
    for tag, title, figs in (('S1_A_tol6', 'S1 (slide p9 style), runs end within R 220 + 6 cm', 'fts'),
                             ('S1_A_tol30', 'S1 (slide p9 style), runs may overhang R 220 by up to 30 cm (fewest cuts)', 'ft'),
                             ('S1_B_tol6', 'S1 with SiPM downstream (orientation B)', 't'),
                             ('S2chex_A_tol30', 'S2 = S1 improved: corner extensions, centred bar, hole-edge start', 'fts'),
                             ('S2chexr_A_tol30', 'S2r = S2 with corner extensions from cut-off leftovers (16 cuts)', 'ft')):
        placed = load_layout(rows, tag)
        if 'f' in figs:
            fig_front(placed, tag, title)
        if 't' in figs:
            fig_top(placed, tag, title, ybar=-130)
        if 's' in figs:
            fig_side(placed, tag, title)
        print('done', tag, flush=True)
    fig_empty(rows, [('S1_A_tol30', 'S1 (slide p9 pattern, 8 cuts)', 0.5),
                     ('S2chex_A_tol30', 'S2 (fresh extensions, 24 cuts)', 0.5),
                     ('S2chexr_A_tol30', 'S2r (extensions from leftovers, 16 cuts)', 0.5)])


def main():
    if sys.argv[1:] == ['S1']:
        return main_s1()
    os.makedirs(OUT, exist_ok=True)
    rows = ls.load_blocks('module/sphenix_sector_blocks.csv')
    fig_unit(rows)
    fig_per_type()
    lays = {}
    for tag, title in (('L1_A_cover', 'L1: native tilt, flat bars, SiPM facing target'),
                       ('L1_A_cover_gap0.1', 'L1 with 1 mm clearance'),
                       ('L1_A_inside', 'L1, kept inside R = 220 cm'),
                       ('L1_B_cover', 'L1 with SiPM downstream (orientation B)'),
                       ('L2_A_cover', 'L2: pieces re-aimed at the target'),
                       ('L3_A_cover', 'L3: re-aimed, rows alternate SiPM up/down')):
        ls.GAP = 0.1 if 'gap0.1' in tag else 0.5
        placed = load_layout(rows, tag)
        lays[tag] = (title, placed)
        if tag in ('L1_A_cover', 'L1_A_inside', 'L2_A_cover', 'L3_A_cover'):
            fig_front(placed, tag, title)
        if tag in ('L1_A_cover', 'L1_B_cover', 'L2_A_cover'):
            fig_top(placed, tag, title)
        if tag in ('L1_A_cover', 'L3_A_cover'):
            fig_side(placed, tag, title)
        print('done', tag, flush=True)
    fig_zoom([(t, lays[t][0], lays[t][1]) for t in ('L1_A_cover', 'L1_A_cover_gap0.1', 'L2_A_cover', 'L3_A_cover')])


if __name__ == '__main__':
    main()
