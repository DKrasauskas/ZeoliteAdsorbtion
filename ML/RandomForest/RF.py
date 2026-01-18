import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.model_selection import RandomizedSearchCV
import joblib
import os

# ---------------------------------------------------------------------------------- loading data and preprocessing it
DATA_PATH_train = "/Users/konti/Desktop/CSE/minor project/ml/data_train.csv"
train = pd.read_csv(DATA_PATH_train)

DATA_PATH_test = "/Users/konti/Desktop/CSE/minor project/ml/data_test.csv"
test = pd.read_csv(DATA_PATH_test)

target_column = "N_max"
id_column = "zeolite_id"

Y_train = train[target_column]
X_train = train.drop(columns=[target_column, id_column])

Y_test = test[target_column]
X_test = test.drop(columns=[target_column, id_column])

rf = RandomForestRegressor(
    n_estimators=800,
    random_state=0,
    n_jobs=1
)

# making sure that empty descriptors (in case some are missing) 
# get replaced by the median of the column by using a median imputer
pipe = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("rf", rf)
])
# -----------------------------------------------------------------------------------------
#------------------------------------------------------------------------------------------ fitting and evaluating baseline performance
pipe.fit(X_train, Y_train)
pred_baseline = pipe.predict(X_test)

mae_baseline = mean_absolute_error(Y_test, pred_baseline)
rmse_baseline = root_mean_squared_error(Y_test, pred_baseline, squared=False)
r2_baseline = r2_score(Y_test, pred_baseline)

print("Baseline performance")
print(f"MAE:  {mae_baseline:.4f}")
print(f"RMSE: {rmse_baseline:.4f}")
print(f"R^2:  {r2_baseline:.4f}")
#-----------------------------------------------------------------------------
# ---------------------------------------------------------------------------- hyperparameter tuning

parameter_distributions = {
    "rf__n_estimators": [300, 600, 900, 1200],
    "rf__max_depth": [None, 10, 20, 40],
    "rf__min_samples_leaf": [1, 2, 5, 10],
    "rf__max_features": ["sqrt", 0.5, 0.8, 1.0],
}

search = RandomizedSearchCV(
    pipe,
    param_distributions=parameter_distributions,
    n_iter=25,
    cv=5,
    scoring="neg_root_mean_squared_error",
    random_state=0,
    n_jobs=-1
)
# -----------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------- testing 

# performing the search for the most optimal hyperparameter combo
search.fit(X_train, Y_train)
best_model = search.best_estimator_

# using the tuned model to predict outcomes 
# and evaluating how it performs on the testing data

pred_tuned = best_model.predict(X_test)
mae = mean_absolute_error(Y_test, pred_tuned)
rmse = root_mean_squared_error(Y_test, pred_tuned)
r2 = r2_score(Y_test, pred_tuned)

print("\nTuned performance")
print("Best params:", search.best_params_)
print(f"MAE:  {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R^2:  {r2:.4f}")
# -------------------------------------------------------------------------------
# saving the model
os.makedirs("models", exist_ok=True)
joblib.dump(best_model, "models/rf_methane_Nmax.joblib")
print("CWD is:", os.getcwd(), "this is where the models directory is created")