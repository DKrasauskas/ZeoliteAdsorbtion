from sklearn import linear_model
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X = np.load("X.npy")
y = np.load("y.npy")

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, shuffle=True, random_state=42
)

# Try a log-spaced grid of alphas
alphas = np.logspace(-4, 4, 50)

ridgecv_model = make_pipeline(
    StandardScaler(),
    linear_model.RidgeCV(alphas=alphas, cv=5)
)
ridgecv_model.fit(X_train, y_train)

y_pred = ridgecv_model.predict(X_val)

print(f"Mean squared error: {mean_squared_error(y_val, y_pred):.2f}")
print(f"Coefficient of determination: {r2_score(y_val, y_pred):.2f}")

ridgecv = ridgecv_model.named_steps["ridgecv"]
print("Best alpha: ", ridgecv.alpha_)
print("Coefficients (scaled-feature space): ", ridgecv.coef_)
print("Intercept: ", ridgecv.intercept_)
