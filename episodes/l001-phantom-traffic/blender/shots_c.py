

# ------------------------------------------------------------------ C: the model, the backward wave, the ring
def jam_center(case, t, thr=0.5):
    d = np.load(os.path.join(W.DATA, case + ".npz"))
    k = int(min(t / W.REC, d["V"].shape[0] - 1)); idx = np.where(d["V"][k] < thr * 18)[0]
    idx = idx[idx > 0]
    if len(idx) == 0:
        return X(case, 5, t)
    return float(d["X"][k][idx].mean())


def shot_model_a():
    case = BASE
    c0 = X(case, 0, 12.0)
    fl = line_world(case, [(c0 - 700, c0 + 300)], side=True, idx=range(0, 16), figures=range(0, 16), scen_density=0.6)
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "o": MIA_V["o"]}, s=1.35)
    fl.tmap = tmap_from([(1, 1.0), (N, 12.0)])
    mia.show(1, "smile"); mia.show(int(N * 0.55), "o"); mia.show(int(N * 0.7), "smile"); mia.bake()
    # a paper bracket + "1.5 s" between car 3 and car 4 (the following gap)
    br = box("bracket", 0, -2.6, 0.2, 10.0, 0.4, 0.2, "#FFC233", bevel=0.03)
    tx = text("1.5 s gap", (0, -2.6, 5.5), 6.0, "#FFFFFF", 0.8, rot=(90, 0, 0))
    def cb(f, t, x, v):
        xa, xb = x[4] - 2.5, x[3] - 2.5 - 5.0 + 0.0
        L = max(1.0, (x[3] - 2.25) - (x[4] + 2.25)); mid = (x[3] - 2.25 + x[4] + 2.25) / 2
        br.location = (mid, -2.6, 0.2); br.scale = (L / 10.0, 1, 1)
        tx.location = (mid, -2.6, 5.5)
    fl.extra.append(cb)
    cx = lambda f: X(case, 3, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((cx(f) + 70 - 40 * f / N, -75, 20), (cx(f) - 5, 0, 2), 34), step=8))
    finish()


def shot_model_b():
    case = BASE
    c0 = X(case, 0, 20.0)
    fl = line_world(case, [(c0 - 400, c0 + 100)], side=True, idx=range(0, 8), figures=range(0, 8), scen_density=0.7)
    fl.minlabels = True
    for i in range(0, 7):
        W.add_label(fl, i, size=6.5, dz=5.2, emit=1.2)
    fl.tmap = tmap_from([(1, 4.0), (N, 17.5)])
    stop = box("STOP", 0, -1.0, 9.5, 7.0, 0.3, 2.6, "#E8433F", bevel=0.1)
    stext = text("STOP", (0, -1.3, 9.5), 2.0, "#FFFFFF", 0.4, rot=(90, 0, 0))
    def cb(f, t, x, v):
        on = 1.0 if t > 15.75 else 0.001
        stop.scale = (on, on, on); stext.scale = (on, on, on)
        stop.location = (x[5], -1.0, 9.5); stext.location = (x[5], -1.3, 9.5)
    fl.extra.append(cb)
    def cam_f(f):
        p = (f - 1) / (N - 1)
        i = 0.3 + 4.8 * smooth(p)
        t = fl.tmap(f)
        k = int(t / W.REC)
        xs = fl.X[k]
        cx = float(np.interp(i, np.arange(len(xs)), -np.sort(-xs))) if False else float(np.interp(i, [0, 1, 2, 3, 4, 5, 6], [xs[0], xs[1], xs[2], xs[3], xs[4], xs[5], xs[6]]))
        return ((cx + 14, -58, 11), (cx - 4, 0, 3), 34)
    cam_track(W.follow(1, N, cam_f, step=6))
    finish()


def shot_model_c():
    case = BASE
    fl = line_world(case, [(-2200, 1200)], side=False, idx=range(0, 45), heat=True, halo=True, scen_density=0.4, mia=0)
    fl.tmap = tmap_from([(1, 13.0), (fb("model3", 1.0), 30.0), (N, 64.0)])
    def cf(f):
        t = fl.tmap(f)
        xc = X(case, 8, t) if f < fb("model4", 0.0) else X(case, 14, t)
        a = fb("model3", 1.0)
        # model3: close on the first stops; model4: pull back so Mia drives off the frame
        p = smooth((f - a) / max(1, N - a))
        h = 70 + 190 * p
        return ((xc - 10, -0.30 * h - 8, h), (xc - 10 + 0.0, 0, 0), 34)
    cam_track(W.follow(1, N, cf, step=6))
    finish()


def shot_back_a():
    case = BASE
    fl = line_world(case, [(-1100, 400)], side=False, idx=range(0, 100), heat=True, halo=True, scen_density=0.3)
    fl.tmap = tmap_from([(1, 55.0), (N, 125.0)])
    xc = jam_center(case, 90.0)
    arrows = [text("40 mph  >", (0, 0, 0.3), 14, "#FFFFFF", 0.6, rot=(0, 0, 0)), text("<  12 mph", (0, 0, 0.3), 14, "#FFFFFF", 0.6, rot=(0, 0, 0))]
    def cb(f, t, x, v):
        j = jam_center(case, t)
        arrows[0].location = (j + 120, -22, 0.4); arrows[1].location = (j - 35, 22, 0.4)
    fl.extra.append(cb)
    cam_track([dict(f=1, loc=(xc, -90, 300), tgt=(xc, 0, 0), lens=34), dict(f=N, loc=(xc - 20, -90, 300), tgt=(xc - 20, 0, 0), lens=34)])
    finish()


def stadium(xo):
    box("stand", xo, 7.0, 1.0, 40, 12, 2.0, "#B9814F")
    for r in range(3):
        box("step", xo, 3.0 + r * 3.2, 0.5 + r * 1.2, 40, 3.0, 1.0 + r * 2.4, ["#E7C99A", "#D9B77E", "#C9A468"][r])
    cut(rrect(xo, 12, 60, 14, 0), 20.0, "#BFE3F5", thick=0.3, jitter=0.0, tilt=0.0)
    ppl = []
    rnd = random.Random(3)
    cols = ["#E86F6B", "#6BB5E8", "#F4B860", "#8FD3A4", "#C9A0E8", "#F4A6B7", "#FFD36B"]
    for r in range(3):
        for k in range(17):
            x = xo - 16 + k * 2.0 + (r % 2); y = 1.6 + r * 3.2; z0 = 1.0 + r * 2.4
            root = K.empty(f"p{r}_{k}", (x, y, z0))
            c = rnd.choice(cols)
            box("b", 0, 0, 0.8, 0.9, 0.5, 1.3, c, bevel=0.1, parent=root)
            W.cyl("h", 0, 0, 1.85, 0.42, 0.8, rnd.choice(["#F6CFAE", "#D9A07A", "#A8714F"]), axis="z", parent=root)
            arms = []
            for sx in (-1, 1):
                piv_ = K.empty("arm", (sx * 0.55, 0, 1.3), parent=root)
                box("a", 0, 0, 0.5, 0.25, 0.25, 1.0, c, bevel=0.05, parent=piv_)
                arms.append(piv_)
            ppl.append((x, arms))
    return ppl


def shot_back_b():
    case = BASE
    fl = line_world(case, [(-1100, 400)], side=False, idx=range(30, 100), heat=True, halo=True, scen_density=0.3)
    xs = 8000.0
    ppl = stadium(xs)
    cut_f = fb("back2", 0.55)
    fl.tmap = tmap_from([(1, 96.0), (cut_f, 126.0), (N, 126.0)])
    wave_t0 = (cut_f + 8) / 15.0
    def cb(f, t, x, v):
        for (px, arms) in ppl:
            ph = (f / 15.0 - wave_t0) - (px - (xs - 17)) / 14.0
            up = max(0.0, math.sin(ph * 2 * math.pi / 1.6)) if 0 <= ph < 1.6 * 2 else 0.0
            for a, sgn in zip(arms, (-1, 1)):
                a.rotation_euler = (0, math.radians(sgn * (-165 * up)), 0)
    fl.extra.append(cb)
    def cf(f):
        j = jam_center(case, fl.tmap(f))
        return ((j, -22, 70), (j, 0, 0), 34)
    keys = W.follow(1, cut_f - 1, cf, step=6)
    keys += [dict(f=cut_f, loc=(xs, -26, 7), tgt=(xs, 0, 4.5), lens=34, cut=True), dict(f=N, loc=(xs, -24, 6), tgt=(xs, 0, 4.2), lens=34)]
    cam_track(keys)
    finish()


def shot_back_c():
    case = BASE
    fl = line_world(case, [(-1400, -300)], side=True, idx=range(86, 108), figures=range(86, 108), heat=True, leo=100, scen_density=0.8)
    leo = fl.kid(100, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"], "grin": LEO_V["grin"]}, s=1.35)
    leo.show(1, "smile"); leo.show(fb("back3", 0.6), "o"); leo.bake()
    fl.tmap = tmap_from([(1, 128.0), (N, 166.0)])
    c = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    def cf(f):
        p = (f - 1) / (N - 1)
        return ((c(f) - 20 + 14 * p, -26 + 10 * p, 9 - 5 * p), (c(f) + 10, 0, 1.5), 36)
    cam_track(W.follow(1, N, cf, step=6))
    finish()


def shot_back_d():
    case = BASE
    c0 = X(case, 100, 159.0)
    fl = line_world(case, [(c0 - 300, c0 + 200)], side=True, idx=range(92, 106), figures=range(92, 106), heat=True, leo=100)
    fl.tmap = lambda f: 159.0
    leo = fl.kid(100, "leo", {"a": dict(mood="o", arm_l=60, arm_r=60), "b": dict(mood="o", arm_l=60, arm_r=100),
                              "c": dict(mood="o", arm_l=100, arm_r=60), "d": dict(mood="smile", arm_l=20, arm_r=20)}, s=1.35)
    f = 1; seq = ["a", "b", "a", "c"]; k = 0
    while f < fb("back6", 0.0):
        leo.show(f, seq[k % 4]); k += 1; f += 5
    leo.show(fb("back6", 0.0), "d"); leo.bake()
    cam_track([dict(f=1, loc=(c0 + 6.0, -7.5, 2.2), tgt=(c0 - 0.2, 0, 1.55), lens=46), dict(f=N, loc=(c0 + 4.6, -6.5, 2.1), tgt=(c0 - 0.2, 0, 1.55), lens=46)])
    finish()


def shot_ring():
    W.setup_world(sc)
    R = 230.0 / (2 * math.pi)
    W.ring_track(R)
    for k in range(40):   # paper trees outside the track
        a = k * 2 * math.pi / 40; rr = R + 16 + 8 * (k % 3)
        W.cone("t", rr * math.cos(a), rr * math.sin(a), 0, 3.2, 8.0, "#4FA66A", n=7)
    fl = Fleet("ring", range(22), mia=None, leo=None, heat=True, halo=True)
    fl.ring_R = R
    fl.heat_thr = 0.75
    for i in range(22):  # heat reference speed for ring cars = 7 m/s start
        pass
    # flag "JAPAN 2008" at the edge
    box("pole", R + 14, -6, 4.0, 0.2, 0.2, 8.0, "#FFFFFF"); box("flag", R + 14, -9.4, 7.0, 0.1, 6.6, 2.4, "#F2F2F2")
    cut(circ(R + 14, 7.0, 0.8), -9.5, "#E8433F", thick=0.1, jitter=0.0, tilt=0.0).rotation_euler = (0, 0, 0)
    f2, f3, f4, f5 = fb("ring2", 0.0), fb("ring3", 0.0), fb("ring4", 0.0), fb("ring5", 0.0)
    fl.tmap = tmap_from([(1, 0.0), (f2, 2.0), (f3, 26.0), (f4, 48.0), (f5, 100.0), (N, 140.0)])
    marker = box("jam", 0, 0, 3.0, 1.0, 1.0, 6.0, "#E8433F", bevel=0.1)
    def cb(f, t, x, v):
        on = f >= f4 - 20
        k = int(min(t / W.REC, fl.V.shape[0] - 1)); idx = np.where(fl.V[k] < 2.0)[0]
        if on and len(idx):
            ang = np.angle(np.exp(2j * np.pi * (fl.X[k][idx] % 230.0) / 230.0).mean())
            marker.location = ((R + 9) * math.cos(ang), (R + 9) * math.sin(ang), 3.0); marker.scale = (1, 1, 1)
        else:
            marker.scale = (0.001,) * 3
    fl.extra.append(cb)
    cam_track([dict(f=1, loc=(R + 40, -70, 24), tgt=(R * 0.4, 0, 0), lens=36),
               dict(f=f2, loc=(0, -60, 110), tgt=(0, 0, 0), lens=34),
               dict(f=N, loc=(0, -35, 130), tgt=(0, 0, 0), lens=34)])
    finish()


def shot_ring_absorb():
    W.setup_world(sc)
    R = 230.0 / (2 * math.pi)
    W.ring_track(R)
    for k in range(40):
        a = k * 2 * math.pi / 40; rr = R + 16 + 8 * (k % 3)
        W.cone("t", rr * math.cos(a), rr * math.sin(a), 0, 3.2, 8.0, "#4FA66A", n=7)
    fl = Fleet("ring_absorb", range(22), mia=None, leo=0, heat=True, halo=True)
    fl.ring_R = R; fl.heat_thr = 0.75
    fl.tmap = tmap_from([(1, 40.0), (N, 120.0)])
    flag = text("1 smooth car", (0, -R - 14, 0.3), 9.0, "#FFFFFF", 0.7, rot=(0, 0, 0))
    cam_track([dict(f=1, loc=(0, -35, 130), tgt=(0, 0, 0), lens=34), dict(f=N, loc=(0, -30, 120), tgt=(0, 0, 0), lens=34)])
    finish()
