

# ------------------------------------------------------------------ B: lunch line, driver's view, desk, 4 car lengths
def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def shot_lunch():
    K.world(sc, K.hexc("#F3E6D2"), 0.9)
    LEN = 130
    cut(rrect(15, 4.5, LEN, 9, 0), 2.8, "#F4E7CF", thick=0.2, jitter=0.0, tilt=0.0)
    box("floor", 15, -6.5, -0.1, LEN, 16, 0.2, "#D3A874")
    cut(rrect(15, 0.18, LEN, 0.36, 0), 2.7, "#B98A5C", thick=0.15, jitter=0.0, tilt=0.0)
    cols = ["#6BB5E8", "#F4B860", "#E86F6B", "#8FD3A4", "#C9A0E8"]
    for i in range(-20, 62):
        cut(rrect(i * 1.2, 1.4, 1.05, 2.5, 0.05), 2.5, cols[(i + 20) % 5], thick=0.08, jitter=0.0, tilt=0.0)
        cut(rrect(i * 1.2, 2.1, 0.7, 0.1, 0.02), 2.45, "#FFFFFF", thick=0.03, jitter=0.0, tilt=0.0)
    for x in range(-18, 60, 7):
        cut(rrect(x + 0.6, 3.1, 1.6, 1.3, 0.06), 2.4, "#9CD3F0", thick=0.06, jitter=0.0, tilt=0.0)
        cut(rrect(x + 0.6, 3.1, 0.06, 1.3, 0.0), 2.38, "#FFFFFF", thick=0.03, jitter=0.0, tilt=0.0)
    cut(circ(12.0, 3.6, 0.42), 2.4, "#FFFFFF", thick=0.06, jitter=0.0, tilt=0.0)
    # lunch tables far down the hall (right)
    for tx in (40.0, 44.5):
        cut(rrect(tx, 0.75, 3.6, 0.16, 0.05), 0.9, "#9A6A44", thick=0.1, jitter=0.0, tilt=0.0)
        cut(rrect(tx, 0.32, 3.2, 0.6, 0.0), 0.95, "#7E5534", thick=0.1, jitter=0.0, tilt=0.0)
        for k in range(3):
            cut(rrect(tx - 1.0 + k * 1.0, 0.86, 0.6, 0.05, 0.02), 0.85, "#E86F6B" if k % 2 else "#6BB5E8", thick=0.04, jitter=0.0, tilt=0.0)
    # the line: Mia in front, 7 paper kids behind her
    v, gap, n = 0.8, 0.8, 8
    tM = fb("lunch2", 0.18) / 15.0
    stop_len = [1.4] + [1.4 + 0.35 * i for i in range(1, n)]
    delay = [0.0] + [0.5 * i for i in range(1, n)]
    SK = ["#F6CFAE", "#D9A07A", "#A8714F", "#F3D9C0"]
    cl = [("#E86F6B", "#3A2519"), ("#6BB5E8", "#17151B"), ("#F4B860", "#5A3622"), ("#8FD3A4", "#2B1D17"), ("#C9A0E8", "#17151B"),
          ("#F4A6B7", "#3A2519"), ("#7FC8A9", "#5A3622")]
    mia = P.AnimeRig("mia", 0.0, 0.0, 1.0, {"walk": dict(mood="smile", arm_l=25, arm_r=25), "o": dict(mood="o", arm_l=25, arm_r=25),
                                            "grab": dict(mood="grin", arm_l=25, arm_r=95)})
    kids = []
    for i in range(1, n):
        c, hr = cl[i - 1]
        kids.append(P.PaperKid(f"k{i}", 0.95, c, SK[i % 4], hr, "bob" if i % 2 else "curly"))
    x0 = [-gap * i for i in range(n)]
    pencil = cut(rrect(0, 0.04, 0.3, 0.04, 0.01), -0.1, "#FFC233", thick=0.02, jitter=0.0, tilt=0.0)
    for f in range(1, N + 1):
        t = (f - 1) / 15.0
        for i in range(n):
            s0 = tM + delay[i]; d = stop_len[i]
            st = 0.0
            if t > s0:
                st = min(t - s0, d)
            xpos = x0[i] + v * (t - st)
            moving = not (s0 < t < s0 + d)
            z = 0.04 * abs(math.sin(t * 6.0 + i)) if moving else 0.0
            if i == 0:
                mia.move(f, xpos - mia.x, z)
            else:
                k = kids[i - 1]
                k.root.location = (xpos, 0.15, z); k.root.keyframe_insert("location", frame=f)
    a = int(tM * 15) + 1
    mia.show(1, "walk"); mia.show(a, "grab"); mia.show(a + int(stop_len[0] * 15), "walk"); mia.bake()
    px = x0[0] + v * tM
    pencil.location = (px + 0.4, 0.04, 0.05); pencil.keyframe_insert("location", frame=a)
    pencil.location = (px + 0.2, 0.04, 0.55); pencil.keyframe_insert("location", frame=a + 12)
    pencil.scale = (1, 1, 1); pencil.keyframe_insert("scale", frame=a + 12); pencil.scale = (0.001,) * 3; pencil.keyframe_insert("scale", frame=a + 18)
    K.area("Key", (-3, -9, 7), (0, 0, 1), 900, 8, K.hexc("#FFF0D8")); K.area("Fill", (8, -8, 3), (0, 0, 1), 300, 8, K.hexc("#D8E4FF"))
    cx = lambda f: v * (f - 1) / 15.0 - 3.0  # noqa: E731    camera rides along with the line
    cam_track(W.follow(1, N, lambda f: ((cx(f), -12.5, 1.5), (cx(f), 0, 1.2), 33), step=10))
    finish()


def shot_foot_a():
    """Camera at the driver's eye in the car behind Mia: her tail lights light up."""
    case = BASE
    c0 = X(case, 1, 5.0)
    fl = line_world(case, [(c0 - 100, c0 + 200)], side=True, idx=range(0, 4), figures=(0, 2, 3), heat=False, scen_density=0.6)
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "o": MIA_V["o"]}, s=1.35); mia.show(1, "smile"); mia.show(int(N * 0.2), "o"); mia.bake()
    fl.tmap = tmap_from([(1, 4.2), (N, 8.4)])
    c1 = lambda f: X(case, 1, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c1(f) - 0.4, 0.0, 2.0), (c1(f) + 40, 0, 1.1), 46)))
    finish()


def shot_desk(variant="a"):
    K.world(sc, K.hexc("#C79C6A"), 0.9)
    cut(rrect(0, 0, 60, 40, 0), 2.0, "#CFA472", thick=0.2, jitter=0.0, tilt=0.0)                 # kraft table
    sh = cut(rrect(0.0, 0.2, 15.0, 8.4, 0.1), 0.4, "#FBF6EA", thick=0.12, jitter=0.0, tilt=0.0)   # paper sheet
    for i in range(-6, 7):
        cut(rrect(i * 1.15, 0.2, 0.02, 8.0, 0), 0.3, "#D8E4F2", thick=0.01, jitter=0.0, tilt=0.0)
    for j in range(-3, 4):
        cut(rrect(0, 0.2 + j * 1.15, 14.5, 0.02, 0), 0.3, "#D8E4F2", thick=0.01, jitter=0.0, tilt=0.0)
    rnd = random.Random(sum(map(ord, variant)))
    cols = ["#F4A6B7", "#8FD3F4", "#FFD36B", "#A8E0A5", "#C9B6F0", "#FFB38A", "#E8433F", "#3FA7E8"]
    for k in range(6):                       # little paper cars parked around the edges of the sheet
        x = rnd.choice([-1, 1]) * rnd.uniform(6.2, 8.2); z = rnd.uniform(-3.6, 3.8); c = cols[k % 8]
        cut(rrect(x, z, 1.1, 0.46, 0.14), 0.2, c, thick=0.07, jitter=0.0, tilt=0.0)
        cut(rrect(x - 0.05, z + 0.26, 0.6, 0.26, 0.1), 0.15, c, thick=0.07, jitter=0.0, tilt=0.0)
        for wx in (-0.34, 0.34):
            cut(circ(x + wx, z - 0.22, 0.12), 0.1, "#333844", thick=0.06, jitter=0.0, tilt=0.0)
    K.area("Key", (-4, -9, 9), (0, 0, 0), 1300, 10, K.hexc("#FFF0D8")); K.area("Fill", (8, -9, 3), (0, 0, 0), 300, 8, K.hexc("#D8E4FF"))
    cam_track([dict(f=1, loc=(-0.6, -13, 0.5), tgt=(-0.6, 0, 0.2), lens=36), dict(f=N, loc=(0.6, -12.6, 0.4), tgt=(0.6, 0, 0.2), lens=36)])
    finish()


for _v in "abcd":
    globals()["shot_desk_" + _v] = (lambda v=_v: shot_desk(v))


def shot_foot_c():
    """1 second at 40 mph = 18 m = four 4.5 m cars in a row (slow motion)."""
    W.setup_world(sc)
    rw = W.ground_and_road(-60, 80, lanes=1)
    W.scenery(-60, 80, side_view=True, density=0.5, rw=rw, seed=3)
    fl = Fleet(None, [0], mia=None, leo=0)
    car = fl.cars[0]
    leo = fl.kid(0, "leo", {"o": LEO_V["o"], "grin": LEO_V["grin"]}, s=1.35); leo.show(1, "grin"); leo.bake()
    start = fb("foot3", 0.18); end = fb("foot3", 0.5)
    def pos(f):
        return 18.0 * smooth((f - start) / max(1, end - start))
    fl.extra.append(lambda f, t, x, v: setattr(car["root"], "location", (pos(f), 0.0, 0.0)))
    # start / finish paper flags + 4 ghost cars
    for xx, col in ((0.0, "#3FA7E8"), (18.0 + 2.5, "#E8433F")):
        box("pole", xx - 2.4 if xx == 0 else xx - 2.4, -2.8, 1.6, 0.12, 0.12, 3.2, "#FFFFFF"); box("flag", xx - 2.4 + 0.7, -2.8, 2.7, 1.4, 0.08, 0.9, col)
    for k in range(4):
        ghost = None
        g = Fleet.__new__(Fleet)
    ghosts = []
    for k in range(4):
        root = W.K.empty(f"ghost{k}", (0, 0, 0))
        col = ["#F4A6B7", "#FFD36B", "#A8E0A5", "#C9B6F0"][k]
        box("g", 0, 0, 0.62, 4.5, 1.9, 0.65, col, bevel=0.07, parent=root)
        for sx in (-1.4, 1.4):
            for sy in (-1.0, 1.0):
                W.cyl("wh", sx, sy, 0.4, 0.42, 0.28, "#4A5DA0", parent=root)
        root.location = (-2.25 + 4.5 * k + 0.0, -4.2, 0.0)
        root.location.x = -2.25 + 4.5 * k + 0.0
        ghosts.append(root)
        f0 = fb("foot3", 0.62 + 0.07 * k)
        W_pop(root, f0)
    cam_track([dict(f=1, loc=(-3, -20, 3.5), tgt=(8, 0, 1.2), lens=34), dict(f=end, loc=(9, -30, 6), tgt=(9, 0, 1.0), lens=30), dict(f=N, loc=(9, -34, 7), tgt=(9, 0, 1.0), lens=30)])
    finish()


def shot_foot_d():
    """The gap shrinks: lead car brakes, follower reacts 1 s late and has to brake harder."""
    W.setup_world(sc)
    rw = W.ground_and_road(-80, 120, lanes=1)
    W.scenery(-80, 120, side_view=True, density=0.5, rw=rw, seed=8)
    fl = Fleet(None, [0, 1], mia=0, leo=1)
    lead, foll = fl.cars[0], fl.cars[1]
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "o": MIA_V["o"]}, s=1.35); mia.show(1, "smile"); mia.bake()
    leo = fl.kid(1, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"]}, s=1.35)
    t_brake, t_react = 0.22, 0.52
    leo.show(1, "smile"); leo.show(fb("foot4", t_react), "o"); leo.bake()
    # simple kinematics on a slowed clock (1 s of story = 0.08 of the shot)
    dur = N / 15.0
    def pos(f):
        tt = (f - 1) / 15.0 / dur * 8.0 - 1.5          # story seconds; brake at 2.0 s
        xl, vl = 0.0, 18.0
        x1, v1 = -30.0, 18.0
        dt = 0.05; tcur = -1.5
        a_l = -6.0
        while tcur < tt:
            al = a_l if (tcur >= 2.0 and vl > 0) else 0.0
            vl = max(0, vl + al * dt)
            a1 = 0.0
            if tcur >= 3.0 and v1 > 0:   # reacts 1 s later, brakes harder
                a1 = -9.0
            v1 = max(0, v1 + a1 * dt)
            xl += vl * dt; x1 += v1 * dt; tcur += dt
        return xl, x1, tcur
    def cb(f, t, x, v):
        xl, x1, tc = pos(f)
        lead["root"].location = (xl, 0, 0); foll["root"].location = (x1, 0, 0)
        for L in lead["lights"]:
            s_ = 1.0 if tc >= 2.0 else 0.001; L.scale = (s_, s_, s_)
        for L in foll["lights"]:
            s_ = 1.0 if tc >= 3.0 else 0.001; L.scale = (s_, s_, s_)
        gp = bar
        gap = xl - 2.25 - (x1 + 2.25)
        gp.location = (x1 + 2.25 + gap / 2, -3.2, 0.12); gp.scale = (max(gap, 0.01) / 10.0, 1, 1)
    bar = box("gapbar", 0, -3.2, 0.12, 10.0, 0.5, 0.12, "#FFC233", bevel=0.02)
    fl.extra.append(cb)
    def mid(f):
        xl, x1, tc = pos(f)
        c = (xl + x1) / 2
        return ((c + 4, -42, 7.0), (c, 0, 1.2), 34)
    cam_track(W.follow(1, N, mid, step=5))
    finish()
