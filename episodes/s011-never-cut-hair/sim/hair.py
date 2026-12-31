"""Own calculation for s011: how long can hair get if you never cut it?"""
cm_per_month = 1.0          # commonly stated ~1 cm/month (Wikipedia: 0.6-3.4, commonly ~1; US Trichology/Cleveland: ~1 cm)
for yrs in (1, 3, 5, 7):
    print("after %d yr: %.0f cm" % (yrs, cm_per_month * 12 * yrs))
print("growth phase 2-7 yr -> cap about %.0f to %.0f cm (typical 3-5 yr: %.0f-%.0f cm)" % (24, 84, 36, 60))
print("84 cm vs a baseball bat (about 84 cm / 33 in): roughly the same")
shed = 100
print("up to %d shed hairs/day -> about %d per month" % (shed, shed * 30))
