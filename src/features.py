import numpy as np
from scipy.signal import welch
import pandas as pd

"""Slidingwindow implementation."""
class SlidingWindow:
    def __init__(self, size, step):
        self.win_size = size
        self.step = step
        self.buffer = []
        self.counter = 0

    def update(self, sample):
        self.buffer.append(sample)

        self.counter += 1
        if len(self.buffer) == self.win_size:  #will only print the first time the buffer is filled, as it occurs before pop
            self.counter = 0
            return np.array(self.buffer)

        elif len(self.buffer) > self.win_size:
            self.buffer.pop(0)
            if self.counter == self.step:
                self.counter = 0
                return np.array(self.buffer)
            else:
                return None

        else:
            return None

""""Computing the power spectral density over c3 and c4 using Welch."""
class BandPower:
    def __init__(self, fs, band):
        self.fs = fs
        self.band = band

    def compute(self, window):
        freqs, psd = welch(window, fs=self.fs, axis=0)
        idx = (freqs >= self.band[0]) & (freqs <= self.band[1])
        avg_over_samples = psd[idx].mean(axis=0)
        #extracts chan C3 & C4
        c3,c4 = np.log10(avg_over_samples[1]), np.log10(avg_over_samples[3])
        return [c3,c4]