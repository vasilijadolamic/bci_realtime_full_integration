from collections import deque
import matplotlib.pyplot as plt
import numpy as np
import time

"""Visualise the realtime EEG stream (from .xdf file).
Starts plotting the realtime EEG stream after the buffer is fulled."""
class Visualise_EEG:
    def __init__(self, fs, channels, plot_len = 1000, offset=200.0):
        self.fs = fs
        self.channels = channels
        self.plot_len = plot_len 
        self.offset = offset

        #rolling buffer, appendings drops old sample
        self.buffer = deque(maxlen=plot_len)
        #offset between channels
        self.shifts = self.offset * np.arange(channels)

        self.init_plot()

    def init_plot(self):
        #x-axis time ms
        t = np.arange(self.plot_len) / self.fs * 1000

        #interactive plot
        plt.ion()
        self.fig, self.ax = plt.subplots()

        #init flat channel lines
        y0 = np.zeros((self.plot_len, self.channels)) + self.shifts 
        self.lines = self.ax.plot(t, y0)

        #self.ax.set_ylim(-self.offset, self.offset * self.channels)
        self.ax.set_xlim(0, t[-1])
        self.ax.set_title("Live EEG")
        self.ax.set_ylabel("Channels")
        self.ax.set_xlabel("Time (ms)")

        self.ax.set_yticks(self.shifts)
        self.ax.set_yticklabels([f"Ch {n + 1}" for n in range(self.channels)])

        plt.show(block=False)

    def update_plot(self, sample):
        """Called per sample."""
        if sample is None:
            return

        self.buffer.append(sample)
        
        #wait until buffer is full
        if len(self.buffer) < self.plot_len: 
            return

        data = np.array(self.buffer) + self.shifts

        #draw line per channel
        for line, y in zip(self.lines, data.T):
            line.set_ydata(y)

        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()




