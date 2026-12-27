import yaml
import csv
import time
import os
import numpy as np
from .acquisition import EEGStream
from .preprocessing import QuasiCausalBandpass
from .features import SlidingWindow, BandPower
from .feedback import VisualBar
from .profiler import Profiler
from .visualise_eeg import Visualise_EEG
from .visualise_feature import VisualiseFeatures

"""Final system integration"""
class RealTimeBCI:
    def __init__(self, config_path, classifier):
        with open(config_path) as f:
            cfg = yaml.safe_load(f)

        self.eeg = EEGStream()
        self.final_pull_time = 0

        self.filter = QuasiCausalBandpass(
            cfg["sampling_rate"],
            cfg["filter"]["low"],
            cfg["filter"]["high"],
            cfg["filter"]["delay_size"]
        )
        self.final_filter_time = 0

        self.window = SlidingWindow(
            cfg["window"]["size"],
            cfg["window"]["step"]
        )
        self.final_window_time = 0

        self.features = BandPower(
            cfg["sampling_rate"],
            cfg["features"]["band"]
        )

        self.classifier = classifier
        self.feedback = VisualBar(cfg["feedback"]["smoothing"])
        self.profiler = Profiler()

        self.fs = cfg["sampling_rate"]
        self.channels = cfg["channels"]

        self.vis_eeg = cfg["visualise"]["eeg"]
        self.vis_features = cfg["visualise"]["features"]
        self.final_eeg = 0
        self.final_features = 0


    """Loggers - functions to write latency and probabilities to """

    def write_csv(self, action, latency, csv_path, columns=["Action", "Latency", "Timestamp"]):
        write_header = not os.path.exists(csv_path) or os.path.getsize(csv_path) == 0
        with open(csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow(columns)
            writer.writerow([action, f"{latency * 1000:.4f}ms", f"{time.time():.4f}"])

    def write_prob(self, pred, p1, p2, csv_path, columns=["Prediction", "P(L)", "P(R)"]):
        write_header = not os.path.exists(csv_path) or os.path.getsize(csv_path) == 0
        with open(csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow(columns)
            writer.writerow([pred, p1, p2])

    def run(self):
        if self.vis_eeg == "yes":
            graph_eeg = Visualise_EEG(self.fs, self.channels)
        if self.vis_features == "yes":
            graph_features = VisualiseFeatures(self.fs)
        try:
            while self.feedback.process_events():

                self.profiler.tic("loop")
                sample = self.eeg.pull()
                pull_time = self.profiler.toc("loop")
                self.final_pull_time += pull_time
                self.write_csv("Pull sample from LSL per sample", pull_time, "latency_sample_log.csv")

                self.profiler.tic("filter")
                sample = self.filter.process(sample)
                filter_time = self.profiler.toc("filter")
                self.final_filter_time += filter_time
                self.write_csv("Filtering per sample", filter_time, "latency_sample_log.csv")

                if self.vis_eeg == "yes":
                    self.profiler.tic("visualise_eeg")
                    graph_eeg.update_plot(sample)
                    visualise_eeg_time = self.profiler.toc("visualise_eeg")
                    self.write_csv("Visualise eeg per sample", visualise_eeg_time, "latency_sample_log.csv")
                    self.final_eeg += visualise_eeg_time

                if sample is not None:
                    self.profiler.tic("window")
                    win = self.window.update(sample)
                    win_time = self.profiler.toc("window")
                    self.final_window_time += win_time
                    self.write_csv("Windowing per sample", win_time, "latency_sample_log.csv")

                    if win is not None:
                        self.profiler.tic("features")
                        feats = self.features.compute(win)
                        feat_time = self.profiler.toc("features")

                        if self.vis_features == "yes":
                            self.profiler.tic("feature stab")
                            graph_features.update_plot(feats)
                            vis_feat_time = self.profiler.toc("feature stab")
                            self.write_csv("Visualise feature per sample", vis_feat_time, "latency_sample_log.csv")
                            self.final_features += vis_feat_time

                        """Classification"""
                        self.profiler.tic("classifier")
                        pred = self.classifier.predict(feats)
                        x = np.asarray(feats, dtype=float).reshape(1, -1)
                        class_time = self.profiler.toc("classifier")

                        """Feedback from predictions"""
                        if pred is not None:
                            self.profiler.tic("feedback")
                            proba = self.classifier.model.predict_proba(x.reshape(1, -1))[0]
                            self.feedback.update(proba)
                            feedback_time = self.profiler.toc("feedback")

                            """Logging of latencies per feature"""


                            self.write_csv("Feedback latency per sample", feedback_time, "latency_sample_log.csv")
                            self.write_prob(pred, proba[0], proba[1], "probabilities_log.csv")

                            self.write_csv("Pull sample time per trial", self.final_pull_time, "latency_trial_log.csv")
                            self.write_csv("Filter sample time per trial", self.final_filter_time, "latency_trial_log.csv")
                            self.write_csv("Windowing time per trial", self.final_window_time, "latency_trial_log.csv")
                            self.write_csv("Feature extraction latency per trial", feat_time, "latency_trial_log.csv")
                            self.write_csv("Classifier latency per trial", class_time, "latency_trial_log.csv")
                            self.write_csv("Feedback latency per trial", feedback_time, "latency_trial_log.csv")
                            self.write_csv("Visualise eeg latency per trial", self.final_eeg, "latency_trial_log.csv")
                            self.write_csv("Visualise feature latency per trial", self.final_features, "latency_trial_log.csv")
                            final_latency = self.final_pull_time + self.final_filter_time + self.final_window_time + feat_time + class_time + feedback_time
                            self.write_csv("Total latency per trial", final_latency, "latency_trial_log.csv")

                            self.final_pull_time, self.final_filter_time, self.final_window_time, self.final_eeg, self.final_features = 0, 0, 0, 0, 0
        finally:
            self.feedback.close()