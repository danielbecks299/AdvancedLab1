import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# 1. Load your summary data
df = pd.read_csv("With_Light/Average_with_Light.csv")

r = df["Dist_cm"].values
Rp = df["Avg_Rp"].values

# Load resistance uncertainty (update column name if yours differs)
if "Std_Rp" in df.columns:
  Rp_err = df["Std_Rp"].values
elif "Err_Rp" in df.columns:
  Rp_err = df["Err_Rp"].values
else:
  Rp_err = 0.02 * Rp

# Convert Resistance to Lux using your datasheet / proposal parameters
gamma = 0.7
R_10 = 60000.0
A_lux_const = (10**gamma) * R_10
lux_values = (A_lux_const / Rp) ** (1 / gamma)

# Propagate uncertainty from Rp to Lux and ln(Lux)
lux_err = (1.0 / gamma) * lux_values * (Rp_err / Rp)
log_lux_err = lux_err / lux_values

# 2. Fit to a power law: Lux = A * r^(-n)
# Taking the natural log: ln(Lux) = ln(A) + n * ln(r)
log_r = np.log(r)
log_lux = np.log(lux_values)

# Weighted linear regression on log-log data to extract parameter covariance
(slope, intercept), cov = np.polyfit(
    log_r, log_lux, 1, w=1.0 / log_lux_err, cov=True
)
slope_err, intercept_err = np.sqrt(np.diag(cov))

n = slope
n_err = slope_err
A = np.exp(intercept)
A_err = A * intercept_err  # Error propagation: d(e^b) = e^b * db

# Compute R^2 on log-log fit
log_lux_pred = intercept + slope * log_r
ss_res = np.sum((log_lux - log_lux_pred) ** 2)
ss_tot = np.sum((log_lux - np.mean(log_lux)) ** 2)
r_squared = 1.0 - (ss_res / ss_tot)

print(f"Fitted Exponent (n)     : {n:.4f} ± {n_err:.4f}")
print(f"Fitted Intercept ln(A)  : {intercept:.4f} ± {intercept_err:.4f}")
print(f"Fitted Constant (A)     : {A:.4e} ± {A_err:.4e}")
print(f"Log-Log R^2             : {r_squared:.4f}")

# Generate theoretical curve values for smooth plotting
r_smooth = np.linspace(r.min(), r.max(), 200)
lux_fit = A * (r_smooth**n)

# 3. Plotting the results (keeping your original large figure format)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# --- Plot 1: Direct Lux vs Fitted Curve ---
ax1.errorbar(
    r,
    lux_values,
    yerr=lux_err,
    fmt="o",
    color="blue",
    ecolor="blue",
    elinewidth=1.2,
    capsize=4,
    label="Experimental Data (Lux)",
    zorder=5,
)
ax1.plot(
    r_smooth,
    lux_fit,
    color="red",
    linestyle="--",
    label=(
        f"Power Fit ($R^2 = {r_squared:.3f}$):\n"
        f"$A = ({A:.2e} \\pm {A_err:.1e})$\n"
        f"$n = {n:.2f} \\pm {n_err:.2f}$"
    ),
)
ax1.set_xlabel("Distance (cm)")
ax1.set_ylabel("Light Intensity (Lux)")
ax1.set_title(
    f"Light Intensity vs. Distance\n($n = {n:.2f} \\pm {n_err:.2f}$)",
    fontweight="bold",
)
ax1.legend()
ax1.grid(True, linestyle=":", alpha=0.6)

# --- Plot 2: Log-Log Plot (To visualize linearity) ---
ax2.errorbar(
    log_r,
    log_lux,
    yerr=log_lux_err,
    fmt="o",
    color="blue",
    ecolor="blue",
    elinewidth=1.2,
    capsize=4,
    label="Log Data",
    zorder=5,
)
ax2.plot(
    log_r,
    log_lux_pred,
    color="green",
    linestyle="-",
    label=(
        f"Linear Fit ($R^2 = {r_squared:.3f}$):\n"
        f"$\\ln(A) = {intercept:.2f} \\pm {intercept_err:.2f}$\n"
        f"Slope $= {n:.2f} \\pm {n_err:.2f}$"
    ),
)
ax2.set_xlabel("ln(Distance)")
ax2.set_ylabel("ln(Light Intensity)")
ax2.set_title(
    f"Log-Log Linearized Fit\n($\\ln(A) = {intercept:.2f} \\pm {intercept_err:.2f}$",
    fontweight="bold",
)
ax2.legend()
ax2.grid(True, linestyle=":", alpha=0.6)

plt.tight_layout()
plt.savefig("inverse_square_analysis.pdf", dpi=300)
plt.show()