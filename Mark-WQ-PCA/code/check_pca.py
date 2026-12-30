"""Reproduce the PCA scatterplots from the included synthetic wafers, offline.

Usage: python -B code/check_pca.py [new_output_directory]
Uses the original channel order, wafer centering and sign convention from ph.py.
"""
from pathlib import Path
import json
import sys
import numpy as np
from ph import fields, read, sample, save

ROOT = Path(__file__).resolve().parents[1]


def center(x, wafer):
    z = x.copy()
    for w in np.unique(wafer):
        mask = wafer == w
        z[mask] -= z[mask].mean(axis=0)
    return z


def check(out=None):
    # Use only the training WQ observations to estimate the basis.
    train, train_w, _, z = sample(ROOT / 'data/train.csv')
    test, test_w, _, zv = sample(ROOT / 'data/test.csv')
    if set(train_w) & set(test_w):
        raise ValueError('Overlapping wafers')
    _, s, vt = np.linalg.svd(z, full_matrices=False)
    v = vt[:2].copy()
    ref = np.array([[float(r[c]) for c in fields]
                    for r in read(ROOT / 'results/pca.csv')[:2]])
    # Eigenvector signs are arbitrary. Fix only the sign for direct comparison.
    v[(v * ref).sum(axis=1) < 0] *= -1
    np.testing.assert_allclose(v, ref, atol=1e-10, rtol=0)
    pct = 100 * np.sum(s[:2] ** 2) / np.sum(s ** 2)
    scores = zv @ v.T
    share = 100 * np.sum(scores ** 2, axis=0) / np.sum(zv ** 2)
    print(f'Train {len(train_w)} wafers / {len(train)} sites, PC1+2 {pct:.6f}%')
    print(f'Test  {len(test_w)} wafers / {len(test)} sites, PC1+2 {share.sum():.6f}%')

    # Ground truth is used exclusively for validation after projection.
    truth = {(r['wafer'], r['field']): [float(r[c]) for c in ('dh_nm', 'dd_nm')]
             for r in read(ROOT / 'data/latent.csv')}
    ids = [(r['wafer'], r['site']) for r in test]
    w = np.array([a for a, _ in ids])
    hd = np.array([truth[key] for key in ids])
    target = center(hd, w)
    x = np.array([[float(r[c]) for c in fields] for r in test])
    # Match every point and both loading vectors to the original interactive plot.
    source = (ROOT / 'interactive/pca-wq-sources.html').read_text(encoding='utf-8')
    def embedded(name):
        line = next(a.strip() for a in source.splitlines()
                    if a.strip().startswith('const ' + name + '='))
        return np.asarray(json.loads(line.split('=', 1)[1].rstrip(';')))
    np.testing.assert_array_equal(embedded('vec'), ref)
    numbers = [int(a[1:]) for a in w]
    np.testing.assert_array_equal(embedded('rows'), np.column_stack((numbers, hd, x)))

    summary = []
    for gain in (1, 2):
        y = x.copy()
        y[:, 1::3] *= gain
        u = center(np.log(y), w) @ v.T
        np.testing.assert_allclose(u, scores, atol=1e-12, rtol=0)
        for j in range(2):
            corr = np.corrcoef(np.column_stack((u[:, j], target)).T)[0, 1:]
            diff = np.max(np.abs(u[:, j] - scores[:, j]))
            print(f'C3 x{gain}, PC{j+1}, r(h) {corr[0]:+.6f}, r(d) {corr[1]:+.6f}, max change {diff:.3g}')
            summary.append([gain, j+1, len(u), share[j], *corr, y[:, 1].mean(), diff])
    if out is not None:
        out.mkdir(parents=True, exist_ok=False)
        save(out / 'pca_validation.csv',
             ['C3_gain', 'PC', 'n', 'test_energy_pct', 'r_h', 'r_d', 'S3_mean', 'max_score_delta'],
             summary)
        save(out / 'pc_scores_test.csv',
             ['wafer', 'site', 'x', 'y', 'dh_centered_nm', 'dd_centered_nm', 'PC1', 'PC2'],
             [[*key, r['x'], r['y'], *a, *b] for key, r, a, b in zip(ids, test, target, scores)])


if __name__ == '__main__':
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
