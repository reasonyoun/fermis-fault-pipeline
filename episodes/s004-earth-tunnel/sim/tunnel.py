"""Own calculation for s004: fall time through a straight tunnel (no air, no spin).
Uniform Earth: g(r)=g0*r/R  -> simple harmonic motion, half period = pi*sqrt(R/g0), same for ANY straight chord.
Two-layer Earth (dense core): numeric integration along the diameter and along a chord."""
import math
R = 6371e3; g0 = 9.81; G = 6.674e-11
print("uniform: one-way time = %.1f min, top speed through centre = %.2f km/s" % (math.pi*math.sqrt(R/g0)/60, math.sqrt(g0*R)/1e3))
# chord of length 400 km in uniform Earth (distance of chord from centre d), gravity component along chord = g0*x/R
L = 400e3; x0 = L/2
print("400 km chord (uniform): %.1f min, top speed %.0f m/s" % (math.pi*math.sqrt(R/g0)/60, x0*math.sqrt(g0/R)))
# two-layer: core radius 3480 km density rc, mantle+crust density rm, total mass = M
Rc = 3480e3; M = g0*R*R/G
# choose rm=4400 kg/m3 (approx), solve rc so mass matches
rm = 4400.0
vol_c = 4/3*math.pi*Rc**3; vol_t = 4/3*math.pi*R**3
rc = (M - rm*(vol_t - vol_c))/vol_c
print("two-layer densities: core %.0f, mantle+crust %.0f kg/m3" % (rc, rm))
def mass(r):
    return 4/3*math.pi*(rc*min(r,Rc)**3 + rm*max(0, r**3 - Rc**3)) if r > Rc else 4/3*math.pi*rc*r**3
def grav(r): return G*mass(r)/(r*r) if r > 1 else 0.0
def fall(d):  # chord at distance d from centre (d=0 diameter). integrate position along chord
    half = math.sqrt(R*R - d*d); x = -half; v = 0.0; t = 0.0; dt = 0.05
    while True:
        r = math.hypot(x, d); a = -grav(r)*(x/r) if r > 1 else 0
        v += a*dt; x += v*dt; t += dt
        if x >= half or v <= 0: break
    return t/60, abs(v)
print("two-layer diameter: %.1f min" % fall(0)[0])
print("two-layer 400 km chord: %.1f min" % fall(math.sqrt(R*R-(200e3)**2))[0])
