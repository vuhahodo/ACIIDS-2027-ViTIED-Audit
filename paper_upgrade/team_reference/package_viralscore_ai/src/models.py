#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
models.py
---------
Wrapper tự động khởi tạo và huấn luyện 5 mô hình máy học:
1. LightGBM (LGBMRegressor)
2. XGBoost (XGBRegressor)
3. CatBoost (CatBoostRegressor)
4. Random Forest (RandomForestRegressor)
5. Linear Regression (Ridge / LinearRegression)
"""

from typing import Any

def get_model(model_name: str, random_state: int = 42) -> Any:
    """Tự động trả về instance của mô hình dựa vào tên gọi."""
    name = model_name.lower().replace("-", "_").strip()

    if name in ["lightgbm", "lgbm"]:
        try:
            import lightgbm as lgb
            return lgb.LGBMRegressor(
                n_estimators=100,
                learning_rate=0.05,
                num_leaves=31,
                random_state=random_state,
                verbose=-1
            )
        except ImportError:
            raise ImportError("Chưa cài đặt package 'lightgbm'. Hãy chạy: pip install lightgbm")

    elif name in ["xgboost", "xgb"]:
        try:
            import xgboost as xgb
            return xgb.XGBRegressor(
                n_estimators=100,
                learning_rate=0.05,
                max_depth=6,
                random_state=random_state,
                verbosity=0
            )
        except ImportError:
            raise ImportError("Chưa cài đặt package 'xgboost'. Hãy chạy: pip install xgboost")

    elif name in ["catboost", "cat"]:
        try:
            from catboost import CatBoostRegressor
            return CatBoostRegressor(
                iterations=150,
                learning_rate=0.05,
                depth=6,
                random_seed=random_state,
                verbose=0
            )
        except ImportError:
            raise ImportError("Chưa cài đặt package 'catboost'. Hãy chạy: pip install catboost")

    elif name in ["random_forest", "rf", "rforest"]:
        try:
            from sklearn.ensemble import RandomForestRegressor
            return RandomForestRegressor(
                n_estimators=100,
                max_depth=12,
                random_state=random_state,
                n_jobs=-1
            )
        except ImportError:
            raise ImportError("Chưa cài đặt package 'scikit-learn'. Hãy chạy: pip install scikit-learn")

    elif name in ["linear_regression", "lr", "linear", "ridge"]:
        try:
            from sklearn.linear_model import Ridge
            return Ridge(alpha=1.0)
        except ImportError:
            raise ImportError("Chưa cài đặt package 'scikit-learn'. Hãy chạy: pip install scikit-learn")

    else:
        raise ValueError(f"Mô hình '{model_name}' không được hỗ trợ. Hãy chọn: lightgbm, xgboost, catboost, random_forest, linear_regression.")
