from sklearn.model_selection import cross_val_predict
from sklearn.metrics import classification_report, ConfusionMatrixDisplay, balanced_accuracy_score,accuracy_score
from sklearn.preprocessing import StandardScaler
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from .src.features import SlidingWindow
from .src.preprocessing import BandPower, QuasiCausalBandpass
import numpy as np
import pyxdf
import pandas as pd
import matplotlib as plt

# LOAD XDF FILE AND SEPARATE STREAMS
xdf_path = "training_lda.xdf"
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

# EPOCH EEG DATA AROUND MARKERS (hint: find the closest EEG timestamps to marker timestamp)
# you can also infer 'y' based on your markers: IMAGERY_LEFT, CUE_RIGHT, etc.
# process and extract the features

# init dict
epochs = {"index": [], "marker": [], "eeg_data": []}

for ts_idx in range(len(marker_timestamps)):
    diffs = [x - marker_timestamps[ts_idx] for x in eeg_timestamps]
    start_idx = np.argmin(np.abs(diffs))

    if ts_idx != len(marker_timestamps) - 1:
        diffs_end = [x - marker_timestamps[ts_idx + 1] for x in eeg_timestamps]
        end_idx = np.argmin(np.abs(diffs_end))
        # print(f"End {start_idx}")
    else:
        end_idx = len(eeg_data)

    epochs["eeg_data"].append(eeg_data[start_idx:end_idx, :])
    epochs["index"].append(ts_idx)
    epochs["marker"].append(marker_series[ts_idx])

epoched_data = pd.DataFrame.from_dict(epochs)

# to get the imagery
# cue marker -> 4 seconds -> imagery marker
epoched_data_cue = epoched_data.iloc[::2]

epoched_data_cue.to_csv("Epoched_data_test.csv", index=False)

# Lists for feature extraction
feature_rows = []
valid_markers = []

bp = BandPower(fs, (8, 12))
filter= QuasiCausalBandpass(250,8,30,30)
feats = []
rows = []

# loop over epoched data
for i, (epoch, marker) in enumerate(zip(epoched_data_cue["eeg_data"], epoched_data_cue["marker"])):
    w = epoch[:, :8]

    # skip empty epochs
    if w.shape[0] < 1:
        continue

    sw = SlidingWindow(size=250, step=62)
    for sample in w:  # sample shape: (8,)
        sample = filter.process(sample) #rename sample to apply quasicausal
        if sample is not None:
            win = sw.update(sample)
            if win is not None:
                c3, c4 = bp.compute(win)
                valid_markers.append(marker)
                feature_rows.append({"C3_log":c3, "C4_log":c4})
                rows.append({
                    "C3_log": float(c3),
                    "C4_log": float(c4),
                    "label": 1 if marker == "CUE_RIGHT" else 0,
                })

features = pd.DataFrame(rows)  # build once, after the loops
features.to_csv("features_labeled.csv", index=False)

# markers.to_csv("features_labeled.csv",index=False)
X = pd.DataFrame(feature_rows)
Y = valid_markers


clf = LinearDiscriminantAnalysis()

# 5 fold cv
Y_pred_cv = cross_val_predict(clf, X, Y, cv=5)
print(f"Y_true: {Y}, Y_pred: {Y_pred_cv}")
# Balanced accuracy, as the classes are not completely balanced
print(f'Accuracy: {accuracy_score(Y, Y_pred_cv):.3f}')
print(f'Balanced accuracy: {balanced_accuracy_score(Y, Y_pred_cv):.3f}')
print(classification_report(Y, Y_pred_cv))
