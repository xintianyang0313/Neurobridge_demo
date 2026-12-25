import csv
import ast
import numpy as np

rows = list(csv.DictReader(open("slow_loop_raw_data.csv")))

tasks = sorted(set(r["task"] for r in rows))
musics = sorted(set(r["music"] for r in rows))

best = {}
for t in tasks:
    avg_eff = {}
    for m in musics:
        effs = [
            float(r["efficiency"])
            for r in rows
            if r["task"] == t and r["music"] == m
        ]
        avg_eff[m] = sum(effs) / len(effs)

    best_music = max(avg_eff, key=avg_eff.get)

    # 方案 A：只取最佳音乐下效率高于中位数的 trial
    cond_rows = [
        r for r in rows
        if r["task"] == t and r["music"] == best_music
    ]
    effs = [float(r["efficiency"]) for r in cond_rows]
    median_eff = float(np.median(effs))

    all_att = []
    for r in cond_rows:
        if float(r["efficiency"]) >= median_eff:
            all_att.extend(ast.literal_eval(r["attention_series"]))

    low = float(np.percentile(all_att, 25))
    high = float(np.percentile(all_att, 75))

    # 新增：算每种音乐条件下的平均 attention，用于 Fast Loop 决定切换方向
    att_mean_by_music = {}
    for m in musics:
        all_a = []
        for r in rows:
            if r["task"] == t and r["music"] == m:
                all_a.extend(ast.literal_eval(r["attention_series"]))
        att_mean_by_music[m] = round(float(np.mean(all_a)), 3)

    best[t] = {
        "music": best_music,
        "low": round(low, 3),
        "high": round(high, 3),
        "avg_eff": round(avg_eff[best_music], 3),
        "att_low": att_mean_by_music.get("low", 0),
        "att_moderate": att_mean_by_music.get("moderate", 0),
        "att_high": att_mean_by_music.get("high", 0),
    }

with open("slow_loop_best.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "task", "best_music", "target_low", "target_high", "avg_efficiency",
        "att_low", "att_moderate", "att_high"
    ])
    for t, v in best.items():
        w.writerow([
            t, v["music"], v["low"], v["high"], v["avg_eff"],
            v["att_low"], v["att_moderate"], v["att_high"]
        ])

for t, v in best.items():
    print(t, "->", v)
