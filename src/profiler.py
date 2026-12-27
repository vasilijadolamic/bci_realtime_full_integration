import time

"""Profiler to keep track of the latency within the system."""
class Profiler:
    def __init__(self):
        self.times = {}

    def tic(self, key):
        self.times[key] = time.time()

    def toc(self, key):
        return time.time() - self.times.get(key, time.time())

