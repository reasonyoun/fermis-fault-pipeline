# ===================================================================================== shots
BASE = "base"


def line_world(case, ranges, side=True, lanes=1, idx=None, figures=(), heat=False, mia=0, leo=None, scen_density=0.8, halo=False, **kw):
    W.setup_world(sc, **kw)
    lo = min(r[0] for r in ranges); hi = max(r[1] for r in ranges)
    rw = W.ground_and_road(lo, hi, lanes=lanes)
    for (a, b) in ranges:
        W.scenery(a, b, side_view=side, density=scen_density, rw=rw, seed=int(a) % 97)
    return Fleet(case, idx if idx is not None else [], mia=mia, leo=leo, heat=heat, figures=figures, halo=halo)


def wave_front(case, t, thr=12.0):
    """x of the farthest car back that has already slowed below thr (m/s) by sim time t."""
    d = np.load(os.path.join(W.DATA, case + ".npz"))
    k = int(t / W.REC); mv = d["V"][:k + 1].min(0)
    i = int(np.max(np.where(mv < thr)[0])) if (mv < thr).any() else 0
    return X(case, i, t), i


def shot_hook():
    """Cold open: Mia taps her brakes; the red lights chain backwards along the line, then we land far behind, stopped."""
    case = BASE
    c100 = X(case, 100, 159.0)
    fl = line_world(case, [(-300, 600), (c100 - 250, c100 + 250)], side=False, idx=range(0, 110), figures=range(0, 8), leo=100, mia=0)
    mia = fl.kid(0, "mia", {"smile": MIA_V["smile"], "o": MIA_V["o"]}, s=1.35)
    leo = fl.kid(100, "leo", {"o": LEO_V["o"]}, s=1.35); leo.show(1, "o"); leo.bake()
    f_tap, f_a, f_cut = 22, 70, int(N * 0.62)
    mia.show(1, "smile"); mia.show(f_tap, "o"); mia.show(f_tap + 16, "smile"); mia.bake()
    fl.tmap = tmap_from([(1, 3.5), (f_tap, 5.0), (f_tap + 12, 7.0), (f_cut - 1, 62.0), (f_cut, 157.5), (N, 160.0)])
    m = lambda f: X(case, 0, fl.tmap(f))  # noqa: E731
    fr = lambda f: wave_front(case, fl.tmap(f))[0]  # noqa: E731
    keys = [dict(f=1, loc=(m(1) - 9, -7.5, 2.4), tgt=(m(1) - 0.5, 0, 1.3), lens=38),
            dict(f=f_tap + 6, loc=(m(f_tap + 6) - 8, -7.0, 2.3), tgt=(m(f_tap + 6) - 2.0, 0, 1.0), lens=38),
            dict(f=f_tap + 22, loc=(fr(f_tap + 22) + 18, -26, 9), tgt=(fr(f_tap + 22) - 40, 0, 1), lens=34),
            dict(f=f_cut - 1, loc=(fr(f_cut - 1) + 30, -45, 14), tgt=(fr(f_cut - 1) - 90, 0, 1), lens=32),
            dict(f=f_cut, loc=(c100 + 85, -70, 38), tgt=(c100 - 40, 0, 0), lens=34, cut=True),
            dict(f=N, loc=(c100 + 15, -17, 4.4), tgt=(c100 - 1.0, 0, 1.5), lens=38)]
    cam_track(keys)
    fl.heat = True
    finish()


def shot_turn():
    case = BASE
    c100 = X(case, 100, 159.0)
    fl = line_world(case, [(100, 500), (c100 - 300, c100 + 200), (-900, 100)], side=True, idx=range(0, 110), figures=range(0, 10), leo=100)
    mia = fl.kid(0, "mia", {"grin": MIA_V["grin"], "wave": MIA_V["wave"]}, s=1.35)
    leo = fl.kid(100, "leo", {"smile": LEO_V["smile"], "o": LEO_V["o"]}, s=1.35)
    a1, cut1, cut2 = fb("turn1", 0.0), fb("turn1", 0.42), fb("turn2", 0.0)
    for k, f in enumerate(range(a1, cut1, 8)):
        mia.show(f, "wave" if k % 2 == 0 else "grin")
    mia.show(cut1, "grin"); mia.bake()
    leo.show(1, "o"); leo.bake()
    fl.tmap = tmap_from([(1, 9.0), (cut1 - 1, 17.0), (cut1, 157.0), (cut2 - 1, 163.0), (cut2, 62.0), (N, 70.0)])
    m = lambda f: X(case, 0, fl.tmap(f))  # noqa: E731
    keys = W.follow(1, cut1 - 1, lambda f: ((m(f) + 3, -9.5, 2.0), (m(f) + 0.5, 0, 1.3), 36))
    keys += [dict(f=cut1, loc=(c100 + 60, -62, 30), tgt=(c100 - 50, 0, 0), lens=34, cut=True),
             dict(f=cut2 - 1, loc=(c100 + 40, -48, 20), tgt=(c100 - 50, 0, 0), lens=34),
             dict(f=cut2, loc=(X(case, 20, 62) + 90, -100, 55), tgt=(X(case, 20, 62) - 70, 0, 0), lens=34, cut=True),
             dict(f=N, loc=(X(case, 20, 70) + 70, -95, 50), tgt=(X(case, 20, 70) - 70, 0, 0), lens=34)]
    cam_track(keys)
    fl.heat = False
    # heat only in the far-back shot (so the line of red roofs reads)
    fl.extra.append(lambda f, t, x, v: setattr(fl, "heat", cut1 <= f < cut2))
    finish()


def shot_leo_stuck():
    case = BASE
    c100 = X(case, 100, 159.0)
    fl = line_world(case, [(c100 - 300, c100 + 200)], side=True, idx=range(92, 108), figures=range(92, 108), leo=100, heat=False)
    leo = fl.kid(100, "leo", {"grin": LEO_V["grin"], "o": LEO_V["o"], "point": LEO_V["point"]}, s=1.35)
    leo.show(1, "o"); talk(leo, 6, N - 3, "grin", "o", 4); leo.show(N, "point"); leo.bake()
    fl.tmap = tmap_from([(1, 157.0), (N, 161.5)])
    cx = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((cx(f) + 5 - 1.5 * f / N, -9.5 + f / N, 2.4), (cx(f) - 0.5, 0, 1.4), 40)))
    finish()


def cork_board(xo):
    """Suspect board at world x offset xo (looking along +y)."""
    cut(rrect(xo, 0, 9.0, 5.6, 0.1), 0.0, "#6B4A2E", thick=0.15, jitter=0.0, tilt=0.0)      # frame
    cut(rrect(xo, 0, 8.5, 5.1, 0.1), -0.1, "#D9A86C", thick=0.1, jitter=0.0, tilt=0.0)       # cork
    rnd = random.Random(4)
    for _ in range(90):
        cut(circ(xo + rnd.uniform(-4.1, 4.1), rnd.uniform(-2.4, 2.4), rnd.uniform(0.04, 0.12), n=6), -0.16, rnd.choice(["#C48B52", "#B87A45", "#E2B77F"]),
            thick=0.02, jitter=0.0, tilt=0.0)


def suspect_cards(xo, appear):
    """3 paper cards: crashed car, cone, slow truck. appear = frames at which each pops in. Returns (cards, pins)."""
    cards = []
    spec = [(-2.6, 0.35, -6, "#FFF6E0"), (0.1, 0.1, 4, "#FFF6E0"), (2.7, 0.3, -3, "#FFF6E0")]
    for k, (x, z, rot, col) in enumerate(spec):
        root = P.piv(f"card{k}", (xo + x, 0, z)); root.rotation_euler = (0, math.radians(rot), 0)
        P.attach(cut(rrect(xo + x, z, 2.2, 2.6, 0.06), -0.3, col, thick=0.05, jitter=0.0, tilt=0.0), root)
        if k == 0:    # crashed car: tilted paper car, crumpled, with a cloud of smoke
            c = cut(rrect(xo + x, z - 0.2, 1.6, 0.7, 0.18), -0.35, "#E8433F", thick=0.04, jitter=0.0, tilt=0.0, pivot=(xo + x, z - 0.2), rot=14)
            P.attach(c, root)
            P.attach(cut(rrect(xo + x + 0.1, z + 0.1, 0.8, 0.4, 0.1), -0.36, "#FFD3D0", thick=0.03, jitter=0.0, tilt=0.0), root)
            for dx, dz in ((-0.6, 0.55), (-0.3, 0.8), (-0.8, 0.9)):
                P.attach(cut(circ(xo + x + dx, z + dz, 0.2), -0.36, "#B9BCC6", thick=0.03, jitter=0.0, tilt=0.0), root)
        if k == 1:    # traffic cone
            P.attach(cut([(xo + x - 0.35, z - 0.75), (xo + x + 0.35, z - 0.75), (xo + x, z + 0.7)], -0.35, "#FF8A2A", thick=0.04, jitter=0.0, tilt=0.0), root)
            P.attach(cut(rrect(xo + x, z - 0.05, 0.42, 0.14, 0.0), -0.37, "#FFFFFF", thick=0.03, jitter=0.0, tilt=0.0), root)
            P.attach(cut(rrect(xo + x, z - 0.8, 0.9, 0.12, 0.03), -0.35, "#E56A17", thick=0.04, jitter=0.0, tilt=0.0), root)
        if k == 2:    # slow truck
            P.attach(cut(rrect(xo + x - 0.1, z - 0.2, 1.4, 0.85, 0.06), -0.35, "#5B7FD6", thick=0.04, jitter=0.0, tilt=0.0), root)
            P.attach(cut(rrect(xo + x + 0.85, z - 0.35, 0.55, 0.55, 0.06), -0.35, "#F4B860", thick=0.04, jitter=0.0, tilt=0.0), root)
            for wx in (-0.55, 0.0, 0.85):
                P.attach(cut(circ(xo + x + wx, z - 0.7, 0.18), -0.37, "#333844", thick=0.04, jitter=0.0, tilt=0.0), root)
        pin = cut(circ(xo + x, z + 1.2, 0.1), -0.45, "#E8433F", thick=0.05, jitter=0.0, tilt=0.0); P.attach(pin, root)
        cards.append((root, pin))
        W_pop(root, appear[k])
    return cards


def W_pop(o, f, s=1.0, dur=4):
    for ff, k in ((f - 1, 0.001), (f, 0.001), (f + dur // 2, 1.15 * s), (f + dur, s)):
        o.scale = (k, k, k); o.keyframe_insert("scale", frame=ff)


def W_gone(o, f, dur=5):
    for ff, k in ((f - 1, 1.0), (f, 1.0), (f + dur, 0.001)):
        o.scale = (k, k, k); o.keyframe_insert("scale", frame=ff)


def yarn(a, b, z0=0.0, color="#D5322D"):
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    o = cut(rrect((ax + bx) / 2, (az + bz) / 2, L, 0.06, 0.0), -0.5, color, thick=0.03, jitter=0.0, tilt=0.0)
    o.rotation_euler = (0, math.radians(-math.degrees(math.atan2(bz - az, bx - ax))), 0)
    return o


def board_cam(xo, f_end=None):
    cam_track([dict(f=1, loc=(xo, -13.5, 0.3), tgt=(xo, 0, 0.2), lens=36), dict(f=N, loc=(xo + 0.3, -12.0, 0.2), tgt=(xo, 0, 0.2), lens=36)])


def shot_board():
    xo = 5000.0
    K.world(sc, K.hexc("#3A2F2A"), 0.4)
    cut(rrect(xo, 3, 40, 24, 0.0), 1.0, "#E9D6C0", thick=0.2, jitter=0.0, tilt=0.0)
    cork_board(xo)
    a = [fb("wrong2", 0.28), fb("wrong2", 0.46), fb("wrong2", 0.64)]
    cards = suspect_cards(xo, a)
    lines = [yarn((xo - 2.6, 1.55), (xo + 0.1, 1.3)), yarn((xo + 0.1, 1.3), (xo + 2.7, 1.5))]
    for l_, f in zip(lines, (a[1] + 3, a[2] + 3)):
        W_pop(l_, f)
    K.area("Key", (xo - 3, -9, 6), (xo, 0, 0), 900, 6, K.hexc("#FFE8C8")); K.area("Fill", (xo + 5, -8, 1), (xo, 0, 0), 250, 8, K.hexc("#C8D8FF"))
    board_cam(xo)
    finish()


def shot_board2():
    xo = 5000.0
    K.world(sc, K.hexc("#3A2F2A"), 0.4)
    cut(rrect(xo, 3, 40, 24, 0.0), 1.0, "#E9D6C0", thick=0.2, jitter=0.0, tilt=0.0)
    cork_board(xo)
    cards = suspect_cards(xo, [1, 1, 1])
    lines = [yarn((xo - 2.6, 1.55), (xo + 0.1, 1.3)), yarn((xo + 0.1, 1.3), (xo + 2.7, 1.5))]
    f0 = fb("wrong4", 0.0) + 6
    for k, (root, pin) in enumerate(cards):
        W_gone(root, f0 + 8 * k)
    for l_ in lines:
        W_gone(l_, f0)
    # "who did it?": a big paper question mark, then a whole row of small paper cars joined by yarn (everybody)
    q = text("?", (xo, -0.6, 0.0), 3.2, "#FFC233", 0.3, rot=(90, 0, 0)); W_pop(q, fb("wrong4", 0.5), dur=6); W_gone(q, fb("wrong5", 0.45))
    cols = ["#F4A6B7", "#8FD3F4", "#FFD36B", "#A8E0A5", "#C9B6F0", "#FFB38A", "#E8433F", "#3FA7E8"]
    pts = []
    for k, c in enumerate(cols):
        x = xo - 3.5 + k * 1.0; z = -0.2 + 0.25 * math.sin(k * 1.3)
        car = P.piv(f"mini{k}", (x, 0, z))
        P.attach(cut(rrect(x, z, 0.8, 0.34, 0.1), -0.4, c, thick=0.04, jitter=0.0, tilt=0.0), car)
        P.attach(cut(rrect(x - 0.05, z + 0.2, 0.42, 0.2, 0.08), -0.42, c, thick=0.04, jitter=0.0, tilt=0.0), car)
        for wx in (-0.25, 0.25):
            P.attach(cut(circ(x + wx, z - 0.17, 0.09), -0.43, "#333844", thick=0.04, jitter=0.0, tilt=0.0), car)
        f = fb("wrong5", 0.5) + k * 3
        W_pop(car, f)
        pts.append((x, z + 0.3))
    for k in range(len(pts) - 1):
        W_pop(yarn(pts[k], pts[k + 1]), fb("wrong5", 0.5) + 3 * k + 4)
    K.area("Key", (xo - 3, -9, 6), (xo, 0, 0), 900, 6, K.hexc("#FFE8C8")); K.area("Fill", (xo + 5, -8, 1), (xo, 0, 0), 250, 8, K.hexc("#C8D8FF"))
    board_cam(xo)
    finish()


def shot_leo_past():
    case = BASE
    c0 = X(case, 100, 159.0)
    fl = line_world(case, [(c0 - 200, c0 + 450)], side=True, idx=range(90, 108), figures=range(90, 108), leo=100)
    leo = fl.kid(100, "leo", {"o": LEO_V["o"], "grin": LEO_V["grin"], "smile": LEO_V["smile"]}, s=1.35)
    leo.show(1, "o"); leo.show(fb("wrong3", 0.25), "smile"); leo.show(fb("wrong3", 0.6), "o"); leo.show(fb("wrong3", 0.8), "grin"); leo.bake()
    fl.tmap = tmap_from([(1, 161.0), (N, 190.0)])
    cx = lambda f: X(case, 100, fl.tmap(f))  # noqa: E731
    cam_track(W.follow(1, N, lambda f: ((cx(f) + 6, -10.5, 2.4), (cx(f) + 1, 0, 1.4), 36)))
    finish()
