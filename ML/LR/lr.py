from sklearn import linear_model
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression



'''total number of datapoints is 2698'''
#--------------data---------------
X = np.load("X.npy")
y = np.load("y.npy")
print('Shape of X: ',np.shape(X))
print('Shape of y: ',np.shape(y))
print('The average value of y is: ', np.mean(y))
X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, shuffle=True, random_state=42
) 


# ------------------Model------------------------

regressor = linear_model.LinearRegression().fit(X_train, y_train)


#-------------Validation-----------------
y_pred = regressor.predict(X_val)

print(f"Mean squared error: {mean_squared_error(y_val, y_pred):.2f}")
print(f"Coefficient of determination: {r2_score(y_val, y_pred):.2f}")

y_baseline = np.full_like(y_val, y_train.mean())
print("Baseline MSE: ", mean_squared_error(y_val, y_baseline))

residuals = y_val - y_pred
print("Residual mean: ", residuals.mean())
print("Residual std: ", residuals.std())


# ----------dependency analysis-------------------
print("Coefficients: ", regressor.coef_)

model = make_pipeline(StandardScaler(), LinearRegression())
model.fit(X_train, y_train)

coefs = model.named_steps["linearregression"].coef_
print(coefs)

# -------------plots---------------------


import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

# ---- 1) pick top-2 dominant descriptors by absolute coefficient
coefs = regressor.coef_
top2 = np.argsort(np.abs(coefs))[-2:]  
      # indices of 2 largest |coef|
i, j = top2[0], top2[1]
print("Top 2 descriptor indices:", top2)
print("Their coefficients:", coefs[i], coefs[j])

# ---- 2) data for scatter
x = X[:, i]
y2 = X[:, j]
z = y

# ---- 3) build a grid over those 2 features
grid_n = 60
x_lin = np.linspace(x.min(), x.max(), grid_n)
y_lin = np.linspace(y2.min(), y2.max(), grid_n)
XX, YY = np.meshgrid(x_lin, y_lin)

# ---- 4) create full feature matrix for prediction on the grid
# hold other features at their mean
X_mean = X.mean(axis=0)
X_grid = np.tile(X_mean, (XX.size, 1))
X_grid[:, i] = XX.ravel()
X_grid[:, j] = YY.ravel()

Z_hat = regressor.predict(X_grid).reshape(XX.shape)

# ---- 5) plot: scatter (true) + surface (predicted) + contours
fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection="3d")

# scatter of real datapoints
ax.scatter(x, y2, z, alpha=0.25)

# predicted surface (linear regression plane in this 2D slice)
ax.plot_surface(XX, YY, Z_hat, alpha=0.35)

# contours projected onto a "floor" below the data
z_floor = z.min()
ax.contour(XX, YY, Z_hat, zdir="z", offset=z_floor, levels=12)

ax.set_xlabel(f"Accessible_volume_fraction")
ax.set_ylabel(f"Void_fraction")
ax.set_zlabel("$N_{max}$")
ax.set_title("True data (points) + Linear Regression prediction (surface + contours)")

ax.set_zlim(z_floor, max(z.max(), Z_hat.max()))
plt.show()

