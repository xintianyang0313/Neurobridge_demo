# Neurobridge_demo
This synthetic-data closed-loop demo implements an EEG-based attention tracking and adaptive music switching to maintain task-specific optimal attention levels and improve working efficiency.

# Experimental Goal
Neurobridge uses adaptive music to maintain an attentional range that matches optimal task efficiency. In the calibration stage, users are given multiple task types(e.g., reading, working memory, math) and different types of music. Neurobridge records the task efficiency(e.g., response rate, subjective feeling, task difficulty, accuracy), EEG-derived attentional level, music type(e.g., low, moderate, high arousal), and task type(e.g. reading, working memory, math). After the calibration stage, the system  maps each task type to the best music condition and the target attentional level associated with the highest efficiency. During online tasks, if the user's estimated attentional level deviates from this range, the system dynamically switches music to bring attention back toward the range associated with the highest efficiency.

# System Design 
Layer 1: Slow Loop(Offline Calibration; Slow Loop.py)

Goal: Mapping each task type to the best music condition and the target attentional level associated with the highest efficiency

Procedure:
1. Setting up three task types(reading, math, working memory) and three music types(low, moderate, high arousal)
2. Each condition is repeated multiple times. Efficiency is recorded (primary calculation: accuracy × completion speed; secondary calculation: task difficulty and subjective experience), along with EEG-derived attentional level (proxy: beta / (alpha + theta)). Formal protocols would randomize music order to avoid fatigue and practice effects.
3. Average efficiency is computed per condition; the best-performing music is selected for each task type.
4. For the best-music condition, only trials with efficiency above the condition median are retained. Attention values across these high-efficiency trials and all time points are pooled, and the 25th and 75th percentiles are used as the target range bounds.
5. output: task --> best music --> target attentional range

Characteristic: offline, updated only after each task is completed.

Layer2: Fast Loop(Online Adaptive Control; Fast Loop.py)

Goal: Using the Slow Loop calibration output and the task-specific music-direction mapping, monitor EEG-derived attention in real time and adaptively switch music when attention deviates from the target range, maintaining attention within the task-specific optimal range and closing the feedback loop.

Input: Slow Loop output (task → best music → target range) and the task-specific calibration-derived music-direction mapping (calibration_meta.csv: base_music, raise_music, lower_music). raise_music is the music condition with the highest mean attention in synthetic calibration data; lower_music is the lowest. These are not defined by arousal labels.

Each cycle:
1. Read EEG signal in real time and extract the attention feature.
2. Use a moving average over the most recent N windows so a single-window drift does not trigger a switch.
3. Compare the moving average with the target range:
   1) below range: switch to the calibration-derived higher-attention music (raise_music)
   2) within range: maintain
   3) above range: switch to the calibration-derived lower-attention music (lower_music)
4. When attention returns to range, switch back to the original music.
5. Enforce a minimum dwell time and hysteresis margin to prevent overly frequent switching.

Characteristic: online, real-time closed-loop control.

# Synthetic Data: Source and Purpose

This demo uses synthetic data because real EEG recordings with synchronized music conditions, task performance, and behavioral feedback are not publicly available in a form that matches the two-level protocol, and a human EEG study is outside the scope of a one-week prototype.

Two synthetic data sources are used:

1. Offline calibration data (Synthetic Data.py → slow_loop_raw_data.csv)
   1) A ground-truth table defines the designed mean efficiency and mean attention for each (task, music) pair.
   2) For each condition, 6 trials are generated. Efficiency = designed mean + Gaussian noise. Attentional series = designed mean + random drift + periodic dips, clipped to [0, 1].
   3) Purpose: gives the Slow Loop a structured dataset from which it can select the best music per task and compute the 25th/75th percentile target range.

2. Online real-time signal (Synthetic_Signal.py)
   - A stepwise rule-based response model (next_attention) generates the next attention value from the previous state and the currently playing music.
   - 'raise_music' produces positive drift, 'lower_music' negative drift, and 'base_music' a small positive pull, plus random noise and occasional attention dips, clipped to [0, 1].
   - Purpose: gives the Fast Loop a responsive signal whose trajectory changes with music switching, so the controller's switching, hysteresis, and dwell-time logic can be exercised and its feedback path is closed at the simulation level.

Important boundary: the synthetic response is generated by a simple rule-based model, not measured from humans. The 'beta/(alpha+theta)' formula is kept as the conceptual EEG attention proxy, but its values in this demo are synthetic. Results validate the two-level control logic, not the real-world causal effect of music on attention.

# How to Run(Sequence)
Step1: python Synthetic Data.py

Step2: python Slow Loop.py

Step3: python Synthetic_Signal.py

Step4: python Fast Loop.py

Step5: python Stats.py

# Result
Slow Loop Output, equivalent to content in slow_loop_best.csv:

| task           | best_music | target_low | target_high | avg_efficiency | att_low | att_moderate | att_high |

| math           | high       | 0.78       | 0.867       | 0.936          | 0.545   | 0.691        | 0.817    |

| reading        | moderate   | 0.706      | 0.763       | 0.871          | 0.564   | 0.716        | 0.813    |

| working_memory | low        | 0.669      | 0.723       | 0.903          | 0.677   | 0.716        | 0.796    |

Interpretation:
When doing math task, the best music is high arousal music and the corresponding attention range is 0.780–0.867.
When doing reading task, the best music is moderate arousal music and the corresponding attention range is 0.706–0.763.
When doing working_memory task, the best music is low arousal music and the corresponding attention range is 0.669-0.723.

Fast Loop / Controller Evaluation
Reading task, rule-based synthetic response model:

From 'Fast Loop.py', equivalent to content in calibration_meta.csv:

base_music: moderate 

raise_music: high 

lower_music: low

"Fast Loop.py" writes "fast_loop_log.csv" and "calibration_meta.csv". "stats.py" reads both: it extracts each "switched=True" event from "fast_loop_log.csv" and uses "base_music / raise_music / lower_music" from "calibration_meta.csv" to judge whether the post-switch attention moved in the expected direction. Result: 

switches: 12

directionally_correct=7

rate=58.33%

Interpretation:
Over a 60-step simulated session, the Fast Loop triggered 12 switches with a directional-correctness rate of 58.33%, indicating that the calibration-derived controller generally moves simulated attention toward the target range, while stochastic drift and control lag account for the remaining switches.

# Limitation
1. Synthetic data only: EEG-derived attentional series, efficiency values, and music responses are generated by rule-based simulation, not measured from real participants. Results validate the control logic, not the real-world causal effect of music on attention.
2. No validated attention biomarker: beta / (alpha + theta) is a conceptual proxy, not a clinically validated measure.
3. Single-task demo: Fast Loop is demonstrated on reading only.
4. Random seed is not fixed in Fast Loop: Synthetic_Signal.py uses unseeded randomness, so switching counts and directional-correctness rates vary across runs. The reported numbers are from one stochastic run. After repeating for more than 10 times, the rate will range from 33.3% to 66.7%
