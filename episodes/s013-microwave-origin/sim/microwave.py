"""Own calculation for s013: microwave wavelength, hot-spot spacing, and the speed-of-light check."""
f = 2.45e9           # Hz, nominal consumer microwave oven (Wikipedia Microwave oven)
c = 299_792_458.0    # m/s
wl = c / f
print("wavelength = c/f = %.2f cm" % (wl * 100))
print("melt spots (standing-wave antinodes) sit half a wavelength apart = %.2f cm" % (wl * 50))
gap = 0.0612
print("measure gap %.2f cm -> x2 = %.2f cm -> x 2.45e9 = %.4g m/s (light = %.4g)" % (gap*100, gap*200, gap * 2 * f, c))
print("1947 Radarange ~ 340 kg (750 lb), ~ 1.8 m tall, about $5,000; 1967 Amana countertop $495 -> %.0f x cheaper" % (5000/495))
print("1967 countertop about 40 cm tall x 50 cm wide x 30 cm deep (IEEE Spectrum) vs 180 cm tall -> %.1f x shorter" % (180/40))
