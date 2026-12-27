
import matplotlib.pyplot as plt
import pandas as pd
 
df = pd.read_csv('/Users/isabelle/Documents/Computational Cognitive Science/Block Ia/Realtime_BCI/latency_trial_log.csv')
df["ms"] = df["Latency"].astype(str).str.replace("ms", "", regex=False).astype(float)
#drop first trial
df = df[df.groupby("Action").cumcount() > 0]
df = df[df["ms"] > 0]
 
means = df.groupby("Action")["ms"].mean().sort_values()
 
plt.figure(figsize=(9, 5))
plt.barh(means.index, means, color="lightsteelblue")
plt.scatter(df["ms"], df["Action"], color="red", s=8, alpha=0.5)
plt.xlabel("Latency (ms)")
plt.title("Mean latency per action (dots = single trials)")
plt.tight_layout()
plt.savefig("latency_plot.png", dpi=150)
plt.show()

# plot per sample
df = pd.read_csv('/Users/isabelle/Documents/Computational Cognitive Science/Block Ia/Realtime_BCI/latency_sample_log.csv')
df["ms"] = df["Latency"].astype(str).str.replace("ms", "", regex=False).astype(float)
#drop first trial
df = df[df.groupby("Action").cumcount() > 0]
df = df[df["ms"] > 0]
 
means = df.groupby("Action")["ms"].mean().sort_values()
 
plt.figure(figsize=(9, 5))
plt.barh(means.index, means, color="lightsteelblue")
plt.scatter(df["ms"], df["Action"], color="red", s=8, alpha=0.5) 
plt.xlabel("Latency (ms)")
plt.title("Mean latency per action (dots = single samples)")
plt.tight_layout()
plt.savefig("latency_plot_sample.png", dpi=150)
plt.show()
 