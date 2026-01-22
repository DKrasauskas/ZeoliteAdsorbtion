from pathlib import Path
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

import optuna
import xgboost as xgb

# ---------------------------------------------------------- data import
y = np.load("y_batch1_log.npy")   # y_log = log1p(y)
X = np.load("X_batch1_log.npy")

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

print("Train shape:", X_train.shape)
print("Val shape:  ", X_val.shape)
print("Test shape: ", X_test.shape)

# ----------------------------------------------------------------------------
# impute missing descriptors by the median of the column
imputer = SimpleImputer(strategy="median")
X_train_imp = imputer.fit_transform(X_train)
X_val_imp   = imputer.transform(X_val)
X_test_imp  = imputer.transform(X_test)

# Convert to DMatrix once (faster in Optuna)
dtrain = xgb.DMatrix(X_train_imp, label=y_train)
dval   = xgb.DMatrix(X_val_imp,   label=y_val)
dtest  = xgb.DMatrix(X_test_imp,  label=y_test)

# ----------- Parameter tuning (Optuna + xgb.train) --------------
NUM_BOOST_ROUND = 30000
EARLY_STOPPING_ROUNDS = 300

def objective(trial):
    params = {
        "objective": "reg:squarederror",
        "eval_metric": "rmse",
        "tree_method": "hist",
        "seed": 0,

        # Optuna search space
        "eta": trial.suggest_float("eta", 0.005, 0.05, log=True),  # learning_rate
        "max_depth": trial.suggest_int("max_depth", 4, 10),
        "min_child_weight": trial.suggest_int("min_child_weight", 1, 10),
        "gamma": trial.suggest_float("gamma", 0.0, 5.0),
        "subsample": trial.suggest_float("subsample", 0.6, 1.0),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 1.0),
        "alpha": trial.suggest_float("alpha", 0.0, 1.0),     # reg_alpha
        "lambda": trial.suggest_float("lambda", 0.5, 5.0),   # reg_lambda
    }

    booster = xgb.train(
        params=params,
        dtrain=dtrain,
        num_boost_round=NUM_BOOST_ROUND,
        evals=[(dval, "val")],
        early_stopping_rounds=EARLY_STOPPING_ROUNDS,
        verbose_eval=False,
    )

    # RMSE in log space on validation set
    pred_val = booster.predict(dval, iteration_range=(0, booster.best_iteration + 1))
    rmse = root_mean_squared_error(y_val, pred_val)
    return rmse

study = optuna.create_study(direction="minimize")
study.optimize(objective, n_trials=50)

print("Best RMSE (log space, val):", study.best_value)
print("Best parameters:")
for k, v in study.best_params.items():
    print(f"{k}: {v}")

# ---------------------------------------------------------
# Train final model using best params found by Optuna
best = study.best_params

final_params = {
    "objective": "reg:squarederror",
    "eval_metric": "rmse",
    "tree_method": "hist",
    "seed": 0,

    # best hyperparams
    "eta": best["eta"],
    "max_depth": best["max_depth"],
    "min_child_weight": best["min_child_weight"],
    "gamma": best["gamma"],
    "subsample": best["subsample"],
    "colsample_bytree": best["colsample_bytree"],
    "alpha": best["alpha"],
    "lambda": best["lambda"],
}

# Use early stopping on val to choose best_iteration
final_booster = xgb.train(
    params=final_params,
    dtrain=dtrain,
    num_boost_round=NUM_BOOST_ROUND,
    evals=[(dval, "val")],
    early_stopping_rounds=EARLY_STOPPING_ROUNDS,
    verbose_eval=False,
)

best_iter = final_booster.best_iteration + 1
print(f"Trees used (best iteration): {best_iter}")

# ----------------------------------------------------------------------------
# testing (log space)
pred_log = final_booster.predict(dtest, iteration_range=(0, best_iter))

mae_log = mean_absolute_error(y_test, pred_log)
rmse_log = root_mean_squared_error(y_test, pred_log)
r2_log = r2_score(y_test, pred_log)

print("XGBoost Test Performance (log space)")
print(f"MAE:  {mae_log:.4f}")
print(f"RMSE: {rmse_log:.4f}")
print(f"R^2:  {r2_log:.4f}")

# ----------------------------------------------------------------------------
# testing (original units)
pred = np.expm1(pred_log)
y_true = np.expm1(y_test)

mae = mean_absolute_error(y_true, pred)
rmse = root_mean_squared_error(y_true, pred)
r2 = r2_score(y_true, pred)

print("XGBoost Test Performance (original units)")
print(f"MAE:  {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R^2:  {r2:.4f}")

# -------------------------------------------------------------------------------------------------
# save the model into the directory "models"
out_dir = Path("models")
out_dir.mkdir(exist_ok=True)

feature_names = [
    "ASA_m2_g",
    "density_g_cm3",
    "void_fraction",
    "accessible_volume_fraction",
    "helium_accessible_volume_fraction",
    "largest_included_sphere_A",
    "largest_free_sphere_A",
    "largest_included_on_path_A",
    "dominant_pore_size_A",
    "pore_size_std_dev_A",
]

bundle = {
    "imputer": imputer,
    "booster": final_booster,          # xgboost Booster
    "feature_names": feature_names,
    "best_params": final_params,
    "best_iteration": best_iter,
    "target_transform": "log1p",
}

out_path = out_dir / "xgb_methane_Nmax.joblib"
joblib.dump(bundle, out_path)
print("Saved model bundle to:", out_path.resolve())

# Optional: also save native xgboost model (recommended)
final_booster.save_model(str(out_dir / "xgb_methane_Nmax.json"))
print("Saved native XGBoost model to:", (out_dir / "xgb_methane_Nmax.json").resolve())



# import matplotlib.pyplot as plt

plt.figure(figsize=(6,6))
plt.scatter(y_true, pred, alpha=0.4)
plt.plot([y_true.min(), y_true.max()],
         [y_true.min(), y_true.max()], 'r--')
plt.xlabel("True adsorption")
plt.ylabel("Predicted adsorption")
plt.title("XGBoost: True vs Predicted")
plt.grid(True)
plt.show()



















































