import csv

rows = list(csv.DictReader(open("fast_loop_log.csv")))
atts = [float(r["attention"]) for r in rows]
sw = [(i, rows[i]["music"]) for i, r in enumerate(rows) if r["switched"] == "True"]

meta = list(csv.DictReader(open("calibration_meta.csv")))[0]
base_music = meta["base_music"]
raise_music = meta["raise_music"]
lower_music = meta["lower_music"]

def avg(xs):
    return sum(xs) / len(xs) if xs else 0.0

ok = 0
for i, music in sw:
    if i + 5 >= len(atts):
        continue
    before = avg(atts[max(0, i - 3):i])
    after = avg(atts[i:i + 5])
    if music == raise_music and after > before:
        ok += 1
    elif music == lower_music and after < before:
        ok += 1
    elif music == base_music and after > before:
        ok += 1

print(f"switches={len(sw)}")
print(f"directionally_correct={ok}")
print(f"rate={ok/len(sw):.2%}" if sw else "no switches")
