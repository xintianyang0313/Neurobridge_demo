import csv
from Synthetic_Signal import next_attention

best = {}
with open("slow_loop_best.csv") as f:
    for r in csv.DictReader(f):
        atts = {
            "low": float(r["att_low"]),
            "moderate": float(r["att_moderate"]),
            "high": float(r["att_high"]),
        }
        best[r["task"]] = {
            "base": r["best_music"],
            "low": float(r["target_low"]),
            "high": float(r["target_high"]),
            "att": atts,
        }

task = "reading"
info = best[task]
base_music = info["base"]
low = info["low"]
high = info["high"]
atts_by_music = info["att"]

raise_music = max(atts_by_music, key=atts_by_music.get)
lower_music = min(atts_by_music, key=atts_by_music.get)

margin = 0.03
ma_window = 5
MIN_DWELL = 3

current = base_music
dwell = 0
atts = []
prev_a = (low + high) / 2

with open("fast_loop_log.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["t", "attention", "ma", "target_low", "target_high", "music", "switched"])

    for i in range(60):
        a = next_attention(
            prev_a, low, high, current,
            raise_music, lower_music, base_music
        )
        prev_a = a
        atts.append(a)
        ma = sum(atts[-ma_window:]) / len(atts[-ma_window:])

        switched = False
        dwell += 1

        if dwell >= MIN_DWELL:
            if ma < low - margin and current != raise_music:
                current = raise_music
                switched = True
                dwell = 0
            elif ma > high + margin and current != lower_music:
                current = lower_music
                switched = True
                dwell = 0
            elif low <= ma <= high and current != base_music:
                current = base_music
                switched = True
                dwell = 0

        w.writerow([i * 3, round(a, 3), round(ma, 3), low, high, current, switched])

with open("calibration_meta.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["task", "base_music", "raise_music", "lower_music"])
    w.writerow([task, base_music, raise_music, lower_music])

switches = sum(1 for r in csv.DictReader(open("fast_loop_log.csv")) if r["switched"] == "True")
print("fast loop done. switches:", switches)
print("base_music:", base_music, "raise_music:", raise_music, "lower_music:", lower_music)
