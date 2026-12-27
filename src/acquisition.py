import pylsl
from pylsl import StreamInlet, resolve_streams

class EEGStream:
    def __init__(self):
        streams = resolve_streams(0.5)
        self.inlet = StreamInlet(streams[0])

    def pull(self):
        # chunk, times = self.inlet.pull_chunk() 
        # for sample, timestamp in zip(chunk,times):
        #     return sample
        sample, timestamp = self.inlet.pull_sample()
        return sample

