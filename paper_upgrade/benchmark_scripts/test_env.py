import sys
import numpy as np
import pandas as pd
import scipy
import sklearn
import catboost

print("Python:", sys.version)
try:
    import torch
    print("PyTorch:", torch.__version__, "CUDA:", torch.cuda.is_available())
except ImportError:
    print("PyTorch: Not installed")

try:
    import lightgbm
    print("LightGBM:", lightgbm.__version__)
except ImportError:
    print("LightGBM: Not installed")

try:
    import xgboost
    print("XGBoost:", xgboost.__version__)
except ImportError:
    print("XGBoost: Not installed")
