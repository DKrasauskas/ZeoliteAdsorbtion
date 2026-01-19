import os
from pathlib import Path

import pandas as pd
import joblib


from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.metrics import root_mean_squared_error

from xgboost import XGBRegressor

# ---------------------------------------------------------- data import and preprocessing
TRAIN_PATH = ""
TEST_PATH  = ""

TARGET_COL = "N_max"
ID_COL = "zeolite_id"

train_df = pd.read_csv(TRAIN_PATH)
test_df  = pd.read_csv(TEST_PATH)

# confirming I'm reading the right files
print("Train shape:", train_df.shape)
print("Test shape:", test_df.shape)


y_train_full = train_df[TARGET_COL]
X_train_full = train_df.drop(columns=[TARGET_COL, ID_COL])

y_test = test_df[TARGET_COL]
X_test = test_df.drop(columns=[TARGET_COL, ID_COL])
# ----------------------------------------------------------------------------
# splitting training file into train and validation in order to perform early stopping
X_train, X_val, y_train, y_val = train_test_split(
    X_train_full, y_train_full, test_size=0.15, random_state=0)
# ------------------------------------------------------------------------------
# imput missing descriptors by the meadian of the column
imputer = SimpleImputer(strategy="median")
X_train_imp = imputer.fit_transform(X_train)
X_val_imp   = imputer.transform(X_val)
X_test_imp  = imputer.transform(X_test)
# -----------------------------------------------------------------------------
# ----------------------------------------------------------------------------- creating a XGboost regressor
# creation of trees stops when the RMSE for the validation set stops improoving

model = XGBRegressor(
    n_estimators=5000,   # a safe upper limit in case early stopping doesn't happen
    learning_rate=0.05,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_lambda=1.0,
    random_state=0,
    n_jobs=-1,
    objective="reg:squarederror",
    tree_method="hist",
    eval_metric="rmse",
)
# ------------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------------ trainig

model.fit(
    X_train_imp, y_train,
    eval_set=[(X_val_imp, y_val)],
    early_stopping_rounds=50,  # stop creating trees if RMSE doesn't improve for this many rounds (reffered to as "patience")
    verbose=False              # don't print rmse valuse during training 
)
# -------------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------------- testing

pred = model.predict(X_test_imp)

mae = mean_absolute_error(y_test, pred)
rmse_val = root_mean_squared_error(y_test, pred)
r2 = r2_score(y_test, pred)

print("XGBoost Test Performance")
print(f"MAE:  {mae:.4f}")
print(f"RMSE: {rmse_val:.4f}")
print(f"R^2:  {r2:.4f}")

# model.best_iteration starts counting trees from zero
print(f"Trees used (best iteration): {model.best_iteration + 1}")
# -------------------------------------------------------------------------------------------------

# save the model into the directory "models"
out_dir = Path("models")
out_dir.mkdir(exist_ok=True)

bundle = {
    "imputer": imputer,
    "model": model,
    "feature_names": X_train_full.columns.tolist(), # makes sure it interprets the ordering based on column names
}

out_path = out_dir / "xgb_methane_Nmax.joblib"
joblib.dump(bundle, out_path)

print("Saved model bundle to:", out_path.resolve())





















































