"""Own calculation for s009: seven years of one gum a day vs stomach volume (illustrative)."""
days = 7 * 365
ml_each = 2.0          # chewed piece of gum roughly 2 mL (about 3 g at ~1.1-1.3 g/mL)
stomach_l = 1.0        # stomach holds roughly 1 liter comfortably
total_l = days * ml_each / 1000
print("days", days, "pieces", days, "volume %.1f L" % total_l, "stomach", stomach_l, "L; ratio %.1fx" % (total_l / stomach_l))
print("real passage: a few days (say 2 days) vs %d days -> about %dx shorter" % (days, days // 2))
