from pathlib import Path

import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

from tabpfn import TabPFNRegressor
from tabpfn.model_loading import save_fitted_tabpfn_model
import joblib

# ------------------------------------------------------------------ importing data and preprocessing
TRAIN_PATH = ""
TEST_PATH  = ""

TARGET_COL = "N_max"
ID_COL     = "zeolite_id"

train_df = pd.read_csv(TRAIN_PATH)
test_df  = pd.read_csv(TEST_PATH)

y_train = train_df[TARGET_COL].astype(float)
X_train = train_df.drop(columns=[TARGET_COL, ID_COL])

y_test = test_df[TARGET_COL].astype(float)
X_test = test_df.drop(columns=[TARGET_COL, ID_COL])


# Enforce identical descriptor column order between train and test
feature_names = X_train.columns.tolist() 
X_test = X_test[feature_names]  # makes the columns of X_test be ordered by name in the same order as the feature_names list
# ----------------------------------------------------------------------------------------------------------------------------

# initializing the regressor 
reg = TabPFNRegressor()  # default uses TabPFN-2.5 weights
reg.fit(X_train, y_train)

# ----------------------------------------------------------------------------------------------- testing and evaluating results
pred = reg.predict(X_test)

mae  = mean_absolute_error(y_test, pred)
rmse = root_mean_squared_error(y_test, pred)
r2   = r2_score(y_test, pred)

print("TabPFN Test Performance")
print(f"MAE:  {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R^2:  {r2:.4f}")
# -------------------------------------------------------------------------------------------------

# saving results
out_dir = Path("models")
out_dir.mkdir(exist_ok=True)

model_path = out_dir / "tabpfn_methane_Nmax.tabpfn_fit"
save_fitted_tabpfn_model(reg, model_path) 

meta = {
    "feature_names": feature_names,
    "target_col": TARGET_COL,
    "id_col": ID_COL,
}
joblib.dump(meta, out_dir / "tabpfn_methane_Nmax_meta.joblib")

print("Saved fitted model to:", model_path.resolve())
