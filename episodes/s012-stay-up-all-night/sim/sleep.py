"""Own calculation for s012: how far does a car travel during a microsleep, and how many hours awake."""
speed_kmh = 100.0
for secs in (1, 2, 4):
    m = speed_kmh / 3.6 * secs
    print("microsleep %d s at %d km/h -> %.0f m" % (secs, speed_kmh, m))
print("football field (American, end zone to end zone) = 109.7 m; soccer pitch 100-110 m -> 4 s is about one whole field")
wake = 7  # woke at 7 am
for h in (17, 19):
    print("awake since 7:00 -> %d h later is %02d:00 (next day %s)" % (h, (wake + h) % 24, "" if wake + h < 24 else "after midnight"))
print("Williamson & Feyer 2000: 17-19 h awake -> performance as bad as BAC 0.05%; reaction up to 50%% slower")
print("rested reaction 0.30 s -> 50%% slower = %.2f s (illustrative)" % (0.30 * 1.5))
