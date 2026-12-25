import numpy as np

def next_attention(prev_a, target_low, target_high, current_music,
                   raise_music, lower_music, base_music, noise=0.04):
    drift = np.random.normal(0, noise)

    if current_music == raise_music:
        pull = 0.05
    elif current_music == lower_music:
        pull = -0.05
    elif current_music == base_music:
        pull = 0.02
    else:
        pull = 0.0

    dip = -0.15 if np.random.random() < 0.08 else 0.0
    return float(np.clip(prev_a + drift + pull + dip, 0, 1))
