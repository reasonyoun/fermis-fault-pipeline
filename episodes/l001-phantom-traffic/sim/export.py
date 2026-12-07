"""Export car trajectories (same toy model as sim2.py / absorber.py) for the Blender shots.
python3 export.py  -> data/<case>.npz with X[t,car] (m), V[t,car] (m/s) sampled every REC seconds."""
import numpy as np, os
L, A, B, S0, V0 = 4.5, 1.5, 2.0, 2.0, 33.0   # car length here is the drawn length (sim2 used 5.0 m incl. margin)
L = 5.0                                         # keep the model's own value so numbers match RESULTS.md
REC = 0.25


def traj(tau=1.0, T=1.5, N=150, vi=18.0, tap_dv=5.0, tap_dur=2.0, tmax=200, leo=None, vcmd=15.0, Tleo=3.0, dt=0.05):
    Tv = np.full(N, T)
    if leo is not None:
        Tv[leo] = Tleo
    s_eq = (S0 + vi * Tv) / np.sqrt(1 - (vi / V0) ** 4)
    x = -np.concatenate([[0], np.cumsum(s_eq[1:] + L)]); v = np.full(N, vi)
    d = max(1, int(round(tau / dt))); hx = [x.copy()] * d; hv = [v.copy()] * d
    X, V = [], []
    every = int(round(REC / dt))
    for k in range(int(tmax / dt)):
        t = k * dt
        xo, vo = (hx[0], hv[0]) if tau > 0 else (x, v)
        acc = np.zeros(N)
        if 5 < t < 5 + tap_dur: acc[0] = -tap_dv / tap_dur
        elif v[0] < vi: acc[0] = 0.7
        gap = xo[:-1] - xo[1:] - L; dv = vo[1:] - vo[:-1]
        sstar = S0 + np.maximum(0, vo[1:] * Tv[1:] + vo[1:] * dv / (2 * np.sqrt(A * B)))
        acc[1:] = A * (1 - (vo[1:] / V0) ** 4 - (sstar / np.maximum(gap, 0.1)) ** 2)
        g = x[:-1] - x[1:] - L
        if leo is not None and t > 5:
            target = min(vcmd, max(0, (g[leo - 1] - S0) / 1.2))
            acc[leo] = np.clip(0.8 * (target - v[leo]), -3, 1.0)
        acc[1:] = np.where(g < S0 + 0.3 * v[1:], -8.0, acc[1:])
        acc = np.clip(acc, -8.0, A)
        v = np.maximum(v + acc * dt, 0); x = x + v * dt
        if tau > 0: hx = hx[1:] + [x.copy()]; hv = hv[1:] + [v.copy()]
        if k % every == 0: X.append(x.copy()); V.append(v.copy())
    return np.array(X, np.float32), np.array(V, np.float32)


def ring(N=22, circ=230.0, tau=0.5, T=0.9, vi=8.3, tmax=150, seed=3, dt=0.05, ctrl=None, vcmd=4.8):
    """Ring road with the same driver rule (IDM + delay). Illustration of the 2008 setup, not a calibrated model."""
    rng = np.random.default_rng(seed)
    x = np.arange(N) * (circ / N); v = np.full(N, vi); x = x + rng.normal(0, 0.15, N)
    d = max(1, int(round(tau / dt))); hx = [x.copy()] * d; hv = [v.copy()] * d
    X, V = [], []; every = int(round(REC / dt))
    for k in range(int(tmax / dt)):
        xo, vo = hx[0], hv[0]
        lead = lambda a: np.roll(a, -1)  # noqa: E731  (car i follows car i+1, wrapping)
        gap = (lead(xo) - xo - L + circ / 2) % circ - circ / 2
        dv = vo - lead(vo)
        sstar = S0 + np.maximum(0, vo * T + vo * dv / (2 * np.sqrt(A * B)))
        acc = A * (1 - (vo / V0) ** 4 - (sstar / np.maximum(gap, 0.1)) ** 2)
        gn = (lead(x) - x - L + circ / 2) % circ - circ / 2
        if ctrl is not None:   # one smooth 'absorber' car: sees live, steady speed, only slows if the gap gets short
            acc_c = np.clip(0.8 * (min(vcmd, max(0, (gn[ctrl] - S0) / 1.0)) - v[ctrl]), -2.5, 1.0)
        acc = np.clip(np.where(gn < S0 + 0.3 * v, -8.0, acc), -8.0, A)
        if ctrl is not None: acc[ctrl] = acc_c
        v = np.maximum(v + acc * dt, 0); x = (x + v * dt)
        hx = hx[1:] + [x.copy()]; hv = hv[1:] + [v.copy()]
        if k % every == 0: X.append(x.copy()); V.append(v.copy())
    return np.array(X, np.float32), np.array(V, np.float32)


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    cases = {"base": dict(), "react07": dict(tau=0.7), "react125": dict(tau=1.25), "gap3": dict(T=3.0),
             "absorb": dict(leo=10, vcmd=15.0, Tleo=3.0)}
    for k, kw in cases.items():
        X, V = traj(**kw)
        np.savez_compressed(f"data/{k}.npz", X=X, V=V)
        st = (V < 0.5).any(0)
        print(k, X.shape, "cars that stop:", int(st[1:].sum()), "min v car5/100 (mph):", round(V[:, 5].min() * 2.237), round(V[:, 100].min() * 2.237))

    # ring track illustrations (22 cars, 230 m): same driver rule; ring-specific car length / min gap
    L, S0 = 4.0, 1.0
    for k, kw in {"ring": dict(), "ring_absorb": dict(ctrl=0, vcmd=5.2)}.items():
        X, V = ring(tau=0.5, T=0.8, vi=7.0, tmax=150, **kw)
        np.savez_compressed(f"data/{k}.npz", X=X, V=V)
        print(k, X.shape, "fraction of time cars are stopped (t>50 s):", round(float((V[200:] < 1).mean()), 3))
