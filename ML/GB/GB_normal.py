from pathlib import Path

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

from xgboost import XGBRegressor
import numpy as np

# ---------------------------------------------------------- data import and preprocessing
y = np.load("y_log.npy")   # y_log = log1p(y)
X = np.load("X_log_uc.npy")

# ----------------------------------------------------------------------------
# test/train split
X_train_full, X_test, y_train_full, y_test = train_test_split(
    X, y, test_size=0.15, random_state=42
)

# ----------------------------------------------------------------------------
# Split training portion into train/validation for early stopping
X_train, X_val, y_train, y_val = train_test_split(
    X_train_full, y_train_full, test_size=0.15, random_state=42
)

# ----------------------------------------------------------------------------
# test/train split
X_train_full, X_test, y_train_full, y_test = train_test_split(
    X, y, test_size=0.15, random_state=0
)

# ----------------------------------------------------------------------------
# Spliting training portion into train/validation for early stopping 
X_train, X_val, y_train, y_val = train_test_split(
    X_train_full, y_train_full, test_size=0.15, random_state=0
)


print("Train shape:", X_train.shape)
print("Val shape:  ", X_val.shape)
print("Test shape: ", X_test.shape)

# ----------------------------------------------------------------------------
# impute missing descriptors by the median of the column
imputer = SimpleImputer(strategy="median")
X_train_imp = imputer.fit_transform(X_train)
X_val_imp   = imputer.transform(X_val)
X_test_imp  = imputer.transform(X_test)

# ----------------------------------------------------------------------------
# XGBoost regressor (early stopping uses validation RMSE)

model = XGBRegressor(
    n_estimators=5000,   
    learning_rate=0.05,
    max_depth=3,
    min_child_weight=10,
    gamma = 0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_lambda=1.0,
    random_state=0,
    n_jobs=1,
    objective="reg:squarederror",
    tree_method="hist",
    eval_metric="rmse",
    early_stopping_rounds=50,
)

# ------------------------------------------------------------------------------------------------
# training
model.fit(
    X_train_imp, y_train,
    eval_set=[(X_val_imp, y_val)],
    verbose=False
)

# -------------------------------------------------------------------------------------------------
# testing
pred = model.predict(X_test_imp)

mae = mean_absolute_error(y_test, pred)
rmse = root_mean_squared_error(y_test, pred)
r2 = r2_score(y_test, pred)

print("XGBoost Test Performance")
print(f"MAE:  {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R^2:  {r2:.4f}")

print(f"Trees used (best iteration): {model.best_iteration + 1}")

# -------------------------------------------------------------------------------------------------
# save the model into the directory "models"
out_dir = Path("models")
out_dir.mkdir(exist_ok=True)

bundle = {
    "imputer": imputer,
    "model": model,
    # "feature_names": X.columns.tolist(),
    # "target_col": target_column,
    # "id_col": id_column,
}

out_path = out_dir / "xgb_methane_Nmax.joblib"
joblib.dump(bundle, out_path)

print("Saved model bundle to:", out_path.resolve())
# import matplotlib.pyplot as plt

import matplotlib.pyplot as plt

# --- True vs Predicted plot (original units) ---
pred_log = pred                  # predictions are in log space
y_test_log = y_test              # y_test is in log space

pred_orig = np.expm1(pred_log)
y_true_orig = np.expm1(y_test_log)

# plt.figure(figsize=(6, 6))
# plt.scatter(y_true_orig, pred_orig, alpha=0.4)
# mn = min(y_true_orig.min(), pred_orig.min())
# mx = max(y_true_orig.max(), pred_orig.max())
# plt.plot([mn, mx], [mn, mx], "r--", linewidth=2)

plt.figure(figsize=(6, 6))
plt.scatter(y_test_log, pred_log, alpha=0.4)
mn = min(y_test_log.min(), pred_log.min())
mx = max(y_test_log.max(), pred_log.max())
plt.plot([mn, mx], [mn, mx], "r--", linewidth=2)

plt.xlabel("True adsorption (mol/kg)")
plt.ylabel("Predicted adsorption (mol/kg)")
plt.title("XGBoost: True vs Predicted $N_{max}$ in Zeolites(w/UC)")
plt.text(
    0.05, 0.95,                       # position in axes coordinates
    f"$R^2 = {r2:.3f}$",
    transform=plt.gca().transAxes,
    fontsize=12,
    verticalalignment="top",
    bbox=dict(boxstyle="round", facecolor="white", alpha=0.7)
)
plt.grid(True)
plt.tight_layout()
plt.savefig('Zeo_uc.pdf')
plt.show()
