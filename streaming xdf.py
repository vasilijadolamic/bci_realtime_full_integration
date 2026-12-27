import numpy as np
import pyxdf
import pandas as pd
import json

# LOAD XDF FILE AND SEPARATE STREAMS
xdf_path = "stream_xdf_test.xdf"
streams, header = pyxdf.load_xdf(xdf_path)

eeg_stream = None
marker_stream = None

# Identify streams by type or name
for stream in streams:
    s_type = stream['info']['type'][0]
    s_name = stream['info']['name'][0]

    if s_type == 'EEG' or 'Unicorn' in s_name:
        eeg_stream = stream
    elif s_type == 'Markers' or s_name == 'MotorImageryMarkers':
        marker_stream = stream

# Extract data matrices and timestamps
eeg_data = np.array(eeg_stream['time_series'])  # Shape: (samples, channels)
eeg_timestamps = np.array(eeg_stream['time_stamps'])  # Shape: (samples,)

fs = float(eeg_stream['info']['nominal_srate'][0])  # Nominal sampling rate (e.g., 250 Hz)

marker_series = [m[0] for m in marker_stream['time_series']]

marker_timestamps = np.array(marker_stream['time_stamps'])

print(f"Loaded EEG Stream: {eeg_data.shape[1]} channels @ {fs:.1f} Hz ({eeg_data.shape[0]} samples)")
print(f"Loaded Marker Stream: {len(marker_series)} markers found")

# EPOCH EEG DATA AROUND MARKERS 
epochs = {"index": [], "marker": [], "eeg_data": []}

for ts_idx in range(len(marker_timestamps)):
    diffs = [x - marker_timestamps[ts_idx] for x in eeg_timestamps]
    start_idx = np.argmin(np.abs(diffs))

    if ts_idx != len(marker_timestamps) - 1:
        diffs_end = [x - marker_timestamps[ts_idx + 1] for x in eeg_timestamps]
        end_idx = np.argmin(np.abs(diffs_end))
    else:
        end_idx = len(eeg_data)

    epochs["eeg_data"].append(eeg_data[start_idx:end_idx, :])
    epochs["index"].append(ts_idx)
    epochs["marker"].append(marker_series[ts_idx])

epoched_data = pd.DataFrame.from_dict(epochs)

# to get the imagery
# cue marker -> 4 seconds -> imagery marker
epoched_data_cue = epoched_data.iloc[::2]

epoched_data_cue = epoched_data_cue.copy()
epoched_data_cue["eeg_data"] = epoched_data_cue["eeg_data"].apply(lambda a: json.dumps(a.tolist()))
epoched_data_cue.to_csv("Epoched_data_stream.csv", index=False)