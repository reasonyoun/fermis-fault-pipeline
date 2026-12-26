"""Own calculation for s007: how much water is in 30 cm of snow, and how heavy is it on a roof?"""
depth_cm, roof_m2 = 30, 100
for name, ratio in (("wet snow near freezing", 5), ("typical (rule of thumb)", 10), ("typical per UCAR", 12), ("cold fluffy powder", 20)):
    water_cm = depth_cm / ratio
    vol_m3 = roof_m2 * depth_cm / 100
    water_kg = vol_m3 / ratio * 1000          # 1 m3 of water = 1000 kg
    print("%-26s %2d:1 -> %.1f cm water | air share ~%d%% | roof %d m2: %.0f m3 snow = %.1f tonnes (~%.1f small cars of 1 t)" %
          (name, ratio, water_cm, round(100 * (1 - 1 / ratio)), roof_m2, vol_m3, water_kg / 1000, water_kg / 1000))
print("cup test: 1 cup of snow at 10:1 melts to 1/10 cup of water")
