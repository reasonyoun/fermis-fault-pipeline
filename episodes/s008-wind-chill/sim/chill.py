"""Own calculation for s008: NWS wind chill formula (deg F / mph) converted to C / km-h, plus Newton-cooling time for a cup of water."""
import math
def wct_c(tc, vkmh):
    tf = tc * 9 / 5 + 32; vm = vkmh / 1.609344
    f = 35.74 + 0.6215 * tf - 35.75 * vm ** 0.16 + 0.4275 * tf * vm ** 0.16
    return (f - 32) * 5 / 9
for tc, v in ((-10, 0.0001), (-10, 10), (-10, 30), (-10, 50), (0, 30), (-5, 30)):
    print("air %4d C wind %5.1f km/h -> feels like %6.1f C (difference %.1f)" % (tc, v, wct_c(tc, max(v, 5)) if v > 5 else tc, (wct_c(tc, v) - tc) if v > 5 else 0))
# Newton cooling of a cup of 20C water in -10C air, k scales with wind: still k=1, windy k=2 (illustrative only)
for k, name in ((1, "still"), (2, "windy (twice the heat loss rate)")):
    # time to reach 0C from 20C toward -10C: T(t) = -10 + 30 e^{-kt}; T=0 -> t = ln(3)/k (in units of still time constant)
    print(name, "time to reach freezing point (units of still time constant): %.2f" % (math.log(3) / k), "| final temp -> -10 C either way")
