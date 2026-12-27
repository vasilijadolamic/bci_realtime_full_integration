import numpy as np
from scipy.signal import butter, filtfilt

"""Quasicausal filter implementation."""
class QuasiCausalBandpass:
    def __init__(self, fs, low, high, delay_size, middle=None):
        self.b, self.a = butter(4, [low, high], btype="band", fs=fs)
        self.delay_size = delay_size #the size of the delay in samples
        self.middle = middle if middle is not None else delay_size // 2 #we need to have the middle sample of the delay buffer (not the oldes or youngest bc fft)
        self.delay_buffer = [] #the delay buffer where we store the samples

    def process(self, sample):
        self.delay_buffer.append(sample)

        if len(self.delay_buffer) > self.delay_size:
            self.delay_buffer.pop(0)

        if len(self.delay_buffer) < self.delay_size:
            return None

        window = np.array(self.delay_buffer)
        filtered_window = filtfilt(self.b, self.a, window, axis=0)

        output_index = self.delay_size - 1 - self.middle #index in the middle of the delay window
        return filtered_window[output_index]

