

# ------------------------------------------------------------------ D: react, gap, absorb, ending
def goggles_down(rig, s, f_on):
    """Leo pulls his goggles down over his eyes at frame f_on (paper lenses + strap, in front of the face layers)."""
    d = 0.014 * s
    R = 0.29 * s; hz = 0.6 * s + R * 0.98; ey = hz - R * 0.12
    objs = []
    for x in (-0.38, 0.38):
        for rr, col, k in ((R * 0.27, "#D9A93A", 7.0), (R * 0.2, "#BFE6F5", 7.4)):
            o = cut(circ(x * R, ey, rr, n=24), -k * d, col, thick=0.004, jitter=0.0, tilt=0.0); objs.append(o)
    objs.append(cut(rrect(0, ey, R * 2.15, R * 0.09, 0.0), -6.6 * d, "#3A3F4C", thick=0.004, jitter=0.0, tilt=0.0))
    for o in objs:
        o.parent = rig.rig; o.matrix_parent_inverse.identity()
        o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=1); o.keyframe_insert("scale", frame=f_on - 1)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f_on)
    return objs


def leo_highway(case, t0, t1, cam_off, lens=44, who_vars=None, goggles_at=None, beats=(), idx=None, seat_leo=100, lookz=1.5):
    fl = line_world(case, [(X(case, seat_leo, t0) - 300, X(case, seat_leo, t1) + 300)], side=True,
                    idx=idx or range(max(0, seat_leo - 6), seat_leo + 4), figures=range(0, 200), leo=seat_leo, mia=None)
    leo = fl.kid(seat_leo, "leo", who_vars, s=1.35)
    fl.tmap = tmap_from([(1, t0), (N, t1)])
    return fl, leo


def shot_leo_goggles():
    case = BASE
    fl, leo = leo_highway(case, 159.0, 160.0, None, who_vars={"grin": LEO_V["grin"], "smile": LEO_V["smile"]})
    leo.show(1, "grin"); leo.bake()
    goggles_down(leo, 1.35, int(N * 0.45))
    c = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) + 3.0 - 0.8 * f / N, -5.2, 2.15), (c(f) - 0.1, 0, 1.75), 46), step=4))
    finish()


def shot_leo_close():
    case = BASE
    fl, leo = leo_highway(case, 168.0, 176.0, None, who_vars={"grin": LEO_V["grin"], "o": LEO_V["o"], "smile": LEO_V["smile"], "happy": LEO_V["happy"]})
    leo.show(1, "o"); talk(leo, fb("react4", 0.1), fb("react4", 0.9), "o", "smile", 4); leo.show(fb("react5", 0.0), "smile"); leo.show(fb("react5", 0.6), "happy"); leo.bake()
    goggles_down(leo, 1.35, 1)
    c = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) + 5.0, -8.0, 2.4), (c(f) - 0.1, 0, 1.6), 42), step=5))
    finish()


def shot_gap_a():
    case = "gap3"
    c0 = X(case, 10, 14.0)
    fl = line_world(case, [(c0 - 300, c0 + 400)], side=True, idx=range(6, 14), figures=range(6, 14), leo=10, mia=None)
    leo = fl.kid(10, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"], "grin": LEO_V["grin"]}, s=1.35)
    leo.show(1, "smile"); leo.show(fb("gap1", 0.5), "o"); leo.show(fb("gap1", 0.75), "grin"); leo.bake()
    fl.tmap = tmap_from([(1, 2.0), (N, 14.0)])
    c = lambda f: X(case, 10, fl.tmap(f))  # noqa: E731
    # camera behind-left of Leo, looking ahead down the empty road between him and the next car
    cam_track(W.follow(1, N, lambda f: ((c(f) - 11, -9.0, 2.7), (c(f) + 45, 0, 1.2), 34), step=8))
    finish()


def shot_gap_b():
    case = "gap3"
    fl = line_world(case, [(-1200, 800)], side=False, idx=range(0, 20), heat=True, halo=True, scen_density=0.4, mia=0)
    fl.heat_thr = 0.965
    fl.tmap = tmap_from([(1, 3.0), (N, 38.0)])
    def cf(f):
        t = fl.tmap(f)
        xc = X(case, 4, t) - 25.0
        return ((xc, -55, 150), (xc, 0, 0), 34)
    cam_track(W.follow(1, N, cf, step=8))
    finish()


def shot_absorb_a():
    case = "absorb"
    c0 = X(case, 10, 16.0)
    fl = line_world(case, [(c0 - 300, c0 + 400)], side=True, idx=range(7, 14), figures=range(7, 14), leo=10, mia=None)
    leo = fl.kid(10, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"], "happy": LEO_V["happy"]}, s=1.35)
    leo.show(1, "smile"); leo.show(fb("absorb1", 0.6), "happy"); leo.bake()
    fl.tmap = tmap_from([(1, 3.0), (N, 40.0)])
    c = lambda f: X(case, 10, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) - 18, -20, 6.5), (c(f) + 25, 0, 1.4), 34), step=8))
    finish()


def shot_absorb_c():
    case = "absorb"
    fl = line_world(case, [(-1400, 500)], side=False, idx=range(0, 60), heat=True, halo=True, leo=10, mia=None, scen_density=0.4)
    fl.heat_thr = 0.62
    fl.tmap = tmap_from([(1, 20.0), (N, 120.0)])
    def cf(f):
        t = fl.tmap(f)
        xc = X(case, 10, t) - 120
        return ((xc, -105, 230), (xc, 0, 0), 34)
    cam_track(W.follow(1, N, cf, step=8))
    finish()


def street_lamp(x, y):
    box("lamp_pole", x, y, 3.0, 0.2, 0.2, 6.0, "#4A4F5C")
    box("lamp_head", x, y, 6.2, 1.0, 0.7, 0.35, "#FFE2A0", emit=8.0)


def shot_end():
    case = "gap3"
    W.setup_world(sc, sky="#F7B27A", strength=0.75, sun_strength=3.4, sun_rot=(72, 0, 75), sun_color="#FFC890")
    lo, hi = X(case, 0, 14.0) - 400, X(case, 0, 30.0) + 300
    rw = W.ground_and_road(lo, hi, lanes=2, grass="#93BE7C")
    for xx in range(int(lo), int(hi), 45):
        street_lamp(xx, -rw / 2 - 1.0)
    W.scenery(lo, hi, side_view=True, density=0.5, rw=rw, seed=9)
    fl = Fleet(case, range(0, 9), lane_y={i: 2.2 for i in range(9)}, mia=0, leo=1, figures=range(0, 9))
    fl.lane_y[1] = -2.2
    fl.xshift[1] = X(case, 0, 0.0) - X(case, 1, 0.0)   # put Leo exactly beside Mia in the other lane
    fl.tmap = tmap_from([(1, 14.0), (N, 30.0)])
    fl.xshift[1] = 0.0
    fl.xshift = {1: 0.0}
    # constant offset so Leo sits beside Mia
    off = float(X(case, 0, 14.0) - X(case, 1, 14.0)); fl.xshift[1] = off
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "wave": MIA_V["wave"], "grin": MIA_V["grin"]}, s=1.35)
    for k, f in enumerate(range(fb("end1", 0.45), N, 9)):
        mia.show(f, "wave" if k % 2 == 0 else "grin")
    mia.show(1, "smile"); mia.bake()
    leo = fl.kid(1, "leo", {"smile": LEO_V["smile"], "happy": LEO_V["happy"]}, s=1.35, seat=(0.25, 0.0, 0.62))
    leo.show(1, "smile"); leo.show(fb("end1", 0.5), "happy"); leo.bake()
    c = lambda f: X(case, 0, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) + 2.5 - 14 * f / N, -13.5 + 2.5 * f / N, 2.4 + 1.2 * f / N), (c(f) - 1.0, 0, 1.4), 38), step=6))
    finish()


def shot_close():
    case = "gap3"
    W.setup_world(sc)
    c0 = X(case, 3, 6.0)
    lo, hi = c0 - 300, c0 + 500
    rw = W.ground_and_road(lo, hi, lanes=1)
    W.scenery(lo, hi, side_view=True, density=0.6, rw=rw, seed=4)
    fl = Fleet(case, range(2, 6), mia=3, leo=None, figures=(2, 3, 4, 5))
    fl.tmap = tmap_from([(1, 2.0), (N, 14.0)])
    one = dict(mood="smile", arm_l=40, arm_r=100); two = dict(mood="grin", arm_l=40, arm_r=120); three = dict(mood="happy", arm_l=40, arm_r=140)
    mia = fl.kid(3, "mia", {"idle": dict(mood="smile", arm_l=40, arm_r=40), "one": one, "two": two, "three": three}, s=1.35, seat=(-0.95, 0.0, 0.62))
    t0 = fb("close1", 0.55); st = (fb("close1", 0.95) - t0) // 3
    mia.show(1, "idle"); mia.show(t0, "one"); mia.show(t0 + st, "two"); mia.show(t0 + 2 * st, "three"); mia.show(fb("close1", 0.98), "idle"); mia.bake()
    c = lambda f: X(case, 3, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((c(f) + 3.5, -8.8 + 1.0 * f / N, 2.35), (c(f) - 0.6, 0, 1.55), 42), step=8))
    finish()
