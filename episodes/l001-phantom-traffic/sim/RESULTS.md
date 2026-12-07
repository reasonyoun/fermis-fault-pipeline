# L001 toy traffic model: results used in the script

Model: `sim2.py`. 150 cars in one lane, Intelligent Driver Model (Treiber) plus a reaction delay
(each driver reacts to what the car ahead did `tau` seconds ago) and an "instinct" rule (if the real gap
gets very short, brake hard with no delay). Start: dense traffic at 18 m/s (40 mph), all evenly spaced.
At t = 5 s, Mia (car 0) slows by 5 m/s (11 mph) over 2 s, then speeds back up. She never stops.

This is a toy model. It is not a calibrated highway model. We use it to show the mechanism and
check it against real measurements (Sugiyama 2008 ring: ~20 km/h backward; Treiber: 15 ± 5 km/h).

## Main case: 1 s reaction, 1.5 s following gap (~30 m / ~100 ft)
- Lowest speeds, Mia then cars 1-5 behind her: 47, 44, 37, 24, 9, 0 km/h (29, 27, 23, 15, 6, 0 mph)
- Car 5 is the first to stop completely, 11 s after Mia's tap
- Car 100 stops 153 s (~2.5 min) after the tap, about 3.5 km (2.2 miles) behind Mia
- 145 of the 149 cars behind Mia stop at least briefly
- Jam wave moves backward at about 20 km/h (12 mph). Matches Sugiyama 2008 (~20 km/h).
- Closest gap in the run: 3.5 m (no crash)

## Same tap, different drivers (stopped = cars that come to a full stop)
| reaction | gap | result |
|---|---|---|
| 0 s (robot) | 1.5 s | 0 stop; car 100 slows only to 63 km/h |
| 0.7 s (expected event) | 1.5 s | 0 stop |
| 0.7 s | 1.0 s | 144 stop |
| 1.0 s | 1.5 s | 145 stop |
| 1.0 s | 2.0 s | 124 stop (first stop at car 26, later) |
| 1.0 s | 2.5 s | 0 stop |
| 1.0 s | 3.0 s | 0 stop; car 100 slows only to 64 km/h (<1 mph dip) |
| 1.25 s (unexpected event) | 1.5 s | 147 stop |
| 1.25 s | 3.0 s | 0 stop |

## One "Leo" car (absorber.py)
Car 10 drives smoothly with a big gap and no reaction delay. Leo himself never stops (lowest 47 km/h),
but in this model 134 of the 139 tailgating cars behind him still stop. One smooth driver cannot fix a line
where everyone else tailgates. (The real 2017 Arizona ring test had normal drivers and one controlled car;
it damped the waves. We say that as their result, not ours.)

Figure: `spacetime_compare.png` (left 1.5 s gap, right 3 s gap; color = speed).
