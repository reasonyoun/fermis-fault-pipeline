"""Own calculation for s010: how many carrots a day tint skin, and how much that is over three weeks."""
mg_per_carrot = 4.0        # Cleveland Clinic: one medium carrot has about 4 mg beta-carotene
g_per_carrot = 61.0        # one medium carrot, about 61 g (USDA medium carrot)
threshold = 30.0           # StatPearls: >30 mg/day for a prolonged period can cause carotenemia
weeks = 3
per_day = threshold / mg_per_carrot
print("carrots per day for 30 mg: %.1f -> round up to %d" % (per_day, -(-threshold // mg_per_carrot)))
n_day = int(-(-threshold // mg_per_carrot))
total = n_day * 7 * weeks
print("over %d weeks: %d carrots, about %.1f kg" % (weeks, total, total * g_per_carrot / 1000))
print("normal snack: 2 carrots = %.0f mg/day, about %.0f%% of the 30 mg line" % (2 * mg_per_carrot, 2 * mg_per_carrot / threshold * 100))
