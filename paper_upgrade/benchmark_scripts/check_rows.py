from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "paper_upgrade" / "artifacts"
DATA = ROOT / "data"

train = pd.read_csv(DATA / "training_data.csv")
stream = pd.read_csv(DATA / "streaming_data.csv")
print("train rows:", len(train))
print("stream rows:", len(stream))
panel = pd.read_csv(ART / "ROUND8_SOURCE_PANEL_VIDEO_LEVEL.csv")
print("panel rows:", len(panel))
manifest = pd.read_csv(ART / "SPLIT_MANIFEST.csv")
print("manifest rows:", len(manifest))
