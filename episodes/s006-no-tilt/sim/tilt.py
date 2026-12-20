"""Own calculation for s006: what does Earth's 23.4 degree tilt do to noon sunlight at 40N?"""
import math
lat, tilt = 40.0, 23.44
def elev(decl): return 90 - lat + decl
for name, d in (("June solstice", tilt), ("equinox / no tilt", 0.0), ("December solstice", -tilt)):
    e = elev(d)
    print("%-18s noon sun %.1f deg above horizon, sunlight per ground area = sin = %.3f" % (name, e, math.sin(math.radians(e))))
s, w = math.sin(math.radians(elev(tilt))), math.sin(math.radians(elev(-tilt)))
print("June/Dec noon ground-light ratio: %.2f" % (s / w))
# flashlight on card: card tilted so the beam hits at 30 deg -> spot area = 1/sin(30) = 2x
for a in (90, 60, 30):
    print("beam at %d deg -> spot %.2fx bigger" % (a, 1 / math.sin(math.radians(a))))
# day length at 40N (hour angle) on solstices
for name, d in (("June", tilt), ("Dec", -tilt), ("no tilt", 0.0)):
    x = -math.tan(math.radians(lat)) * math.tan(math.radians(d))
    print("day length %s: %.1f h" % (name, 24 / math.pi * math.acos(max(-1, min(1, x)))))
