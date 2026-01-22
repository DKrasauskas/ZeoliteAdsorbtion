import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
import joblib
import os
from sklearn.model_selection import KFold
import numpy as np

# ----------------------------------------------------------------------------------
# Loading the dataset
Y = np.load("y_batch1_log.npy")
X = np.load("X_batch1_log.npy")

# train/test split
X_train, X_test, Y_train, Y_test = train_test_split(
    X, Y,
    test_size=0.20,
    random_state=0
)



# ----------------------------------------------------------------------------------
# Model + pipeline (median imputation in case of missing descriptor values)

rf = RandomForestRegressor(
    n_estimators=1200,
    random_state=6,
    n_jobs=1,
    max_depth=None,         
    min_samples_leaf=3,      
    min_samples_split=7,    
    max_features=0.6,
    bootstrap=True,
    max_samples=0.8          
)


pipe = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("rf", rf)
])

# ----------------------------------------------------------------------------------
# Baseline fit + evaluation


# evaluating performance on the test set

pipe.fit(X_train, Y_train)
pred_baseline_test = pipe.predict(X_test)


mae_baseline_test = mean_absolute_error(Y_test, pred_baseline_test)
rmse_baseline_test = root_mean_squared_error(Y_test, pred_baseline_test)
r2_baseline_test = r2_score(Y_test, pred_baseline_test)

print("Baseline performance test set")
print(f"MAE:  {mae_baseline_test:.4f}")
print(f"RMSE: {rmse_baseline_test:.4f}")
print(f"R^2:  {r2_baseline_test:.4f}")

# evaluating performance on the training set

pred_baseline_train = pipe.predict(X_train)

mae_baseline_train = mean_absolute_error(Y_train, pred_baseline_train)
rmse_baseline_train = root_mean_squared_error(Y_train, pred_baseline_train)
r2_baseline_train = r2_score(Y_train, pred_baseline_train)

print("\nBaseline performance training set")
print(f"MAE:  {mae_baseline_train:.4f}")
print(f"RMSE: {rmse_baseline_train:.4f}")
print(f"R^2:  {r2_baseline_train:.4f}")


# ----------------------------------------------------------------------------------
# Hyperparameter tuning (RandomizedSearchCV)

parameter_distributions = {
    "rf__n_estimators": [200, 400, 600],          
    "rf__max_depth": [None, 8, 12, 20],
    "rf__min_samples_leaf": [1, 2, 4, 8, 12],
    "rf__min_samples_split": [2, 5, 10, 20],
    "rf__max_features": ["sqrt", 0.6, 1.0],
    "rf__bootstrap": [True],
    "rf__max_samples": [0.7, 0.85, 1.0],
}

cv = KFold(n_splits=5, shuffle=True, random_state=0)

search = RandomizedSearchCV(
    pipe,
    param_distributions=parameter_distributions,
    n_iter=60,
    cv=cv,
    scoring="neg_root_mean_squared_error",
    random_state=0,
    n_jobs=1,
    verbose=1,
    return_train_score=True
)

# ----------------------------------------------------------------------------------
# Fit search on training set, evaluate best model on the test and training data

search.fit(X_train, Y_train)
best_model = search.best_estimator_

# tuned performance on the test set
pred_tuned = best_model.predict(X_test)
mae = mean_absolute_error(Y_test, pred_tuned)
rmse = root_mean_squared_error(Y_test, pred_tuned)
r2 = r2_score(Y_test, pred_tuned)

print("\nTuned performance test set")
print("Best params:", search.best_params_)
print(f"MAE:  {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R^2:  {r2:.4f}")

# tuned performance on the training set
pred_tuned_train = best_model.predict(X_train)

mae_tr = mean_absolute_error(Y_train, pred_tuned_train)
rmse_tr = root_mean_squared_error(Y_train, pred_tuned_train)
r2_tr = r2_score(Y_train, pred_tuned_train)

print("\nTuned performance training set")
print(f"MAE:  {mae_tr:.4f}")
print(f"RMSE: {rmse_tr:.4f}")
print(f"R^2:  {r2_tr:.4f}")



#----------------------------------------------------------------------------------
#saving the tuned model 

os.makedirs("models", exist_ok=True)
joblib.dump(best_model, "models/rf_methane_Nmax.joblib")
print("CWD is:", os.getcwd(), "this is where the models directory is created")
