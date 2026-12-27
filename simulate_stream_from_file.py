import time
import numpy as np
from pylsl import StreamInfo, StreamOutlet
import pandas as pd
import json

info = StreamInfo("SimEEG",
                  "EEG",
                  8,
                  250,
                  "float32")

outlet = StreamOutlet(info)

stream = pd.read_csv("final/Epoched_data_stream.csv")

while True:
    for i in stream["eeg_data"]:
        for sample in np.array(json.loads(i), dtype=np.float32):
            outlet.push_sample(sample[:8])
            time.sleep(1 / 250)