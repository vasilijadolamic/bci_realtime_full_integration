from src.system import RealTimeBCI
from src.classifier import OnlineLDA
import pandas as pd

clf = OnlineLDA()
features = pd.read_csv("final/features_labeled.csv")
X = pd.DataFrame([features["C3_log"],features["C4_log"]]).T #transpose so each is col instead of row
y = features["label"]

clf.train(X, y)

###################

bci = RealTimeBCI("config/config.yaml", clf)
bci.run()
