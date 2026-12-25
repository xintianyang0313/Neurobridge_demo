import numpy as np
import csv
np.random.seed(42)
#3 different types of tasks x 3 mental states
#the configuration is a type of baseline
configuration = {
    ("reading","low") : {'efficiency':0.71,'attention':0.6},
    ("reading","moderate") : {'efficiency':0.86,'attention':0.75},
    ("reading","high") : {'efficiency':0.73,'attention':0.85},
    ("math","low") : {'efficiency':0.68,'attention':0.58},
    ("math","moderate") : {'efficiency':0.80,'attention':0.72},
    ("math","high") : {'efficiency':0.92,'attention':0.85},
    ("working_memory","low") : {'efficiency':0.89,'attention':0.71},
    ("working_memory","moderate") : {'efficiency':0.78,'attention':0.75},
    ("working_memory","high") : {'efficiency':0.72,'attention':0.83},
}

rows = []
#randomly generate more data for different tasks and music ase on the configuration
for (task,music), p in configuration.items():
    for trials in range(6):
        efficiency = np.clip(p['efficiency']+np.random.normal(0,0.04),0,1)
        series = []
        base = p['attention']
        for t in range(30):
            #add random fluctuations, temporal drift and periodic attention dips here in order to simulate the true situation
            drift = np.random.normal(0,0.03)
            dip = -0.15 if t % 12 in range(5,8) else 0.0 #attention dip happens every 12 time windows
            a = np.clip(base+drift+dip,0,1)
            series.append(round(float(a),3))
        rows.append([task,music,trials,round(float(efficiency),3),series])
with open('slow_loop_raw_data.csv','w',newline='') as f:
    w = csv.writer(f)
    w.writerow(['task','music','trials','efficiency','attention_series'])
    w.writerows(rows)
