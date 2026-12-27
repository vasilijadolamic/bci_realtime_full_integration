import pandas as pd
import numpy as np
from collections import deque
import matplotlib.pyplot as plt

"""Visualise the feature stability (log mu power) realtime."""
class VisualiseFeatures:
    def __init__(self, fs, step=25, plot_len=100, labels=("C3", "C4")):
        #seconds between feature updates, every 10 seconds
        self.dt = step / fs 
        self.labels = labels
        #feature values, appendings drops old sample
        self.values = deque(maxlen=plot_len)
        self.n_total = 0

        plt.ion()
        self.fig, self.ax = plt.subplots()
        #init lines 
        self.lines = self.ax.plot([], [], [], [])
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Log mu power")
        plt.show(block=False)

    def update_plot(self, features):
        """Called per feature vector."""
        if features is None:
            return

        self.values.append(features)
        self.n_total += 1

        #extract current feature values
        v = np.array(self.values, dtype=float)
        #extract time
        t = (self.n_total - len(v) + np.arange(len(v))) * self.dt

        self.ax.clear()
        self.ax.plot(t, v, marker="o", markersize=3, label=self.labels)
        self.ax.legend(loc="upper right")
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Log mu power")

        self.ax.set_title(f"Log mu power C3 and C4")

        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()