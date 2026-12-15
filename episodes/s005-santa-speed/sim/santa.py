"""Own calculation for s005: how fast would Santa have to work? (all assumptions printed)"""
homes = 100e6                      # assumption: homes with a child waiting
# bedtime 9pm in UTC+14 on Dec 24 .. 6am in UTC-12 on Dec 25
start_utc = 21 - 14                # hours after 00:00 UTC Dec 24
end_utc = 24 + 6 + 12              # Dec 25 06:00 at UTC-12 = 18:00 UTC Dec 25 -> 42h after 00:00 Dec 24
hours = end_utc - start_utc
sec = hours * 3600
rate = homes / sec
print("time-zone window: %d h (one local night would be 9 h)" % hours)
print("homes per second over window: %.0f ; over one 9h night: %.0f" % (rate, homes / (9 * 3600)))
print("homes per blink (0.15 s): %.0f" % (rate * 0.15))
leo = 3.0
print("Leos needed at %.0f cups/s each: %.0f" % (leo, rate / leo))
for gap_km in (0.5, 1.0):
    v = rate * gap_km
    print("avg gap %.1f km -> sleigh %.0f km/s = %.0fx ISS (7.66 km/s) = Mach %.0f" % (gap_km, v, v / 7.66, v / 0.343))
