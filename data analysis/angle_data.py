import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

df = pd.read_csv("Average_with_Light_ang copy.csv")

# Keep all entries (including index 0)
angles_deg = np.asarray(df["Angle"].values, dtype=float)
angles_rad = np.radians(angles_deg)
R_avg = np.asarray(df["Avg_Rp"].values, dtype=float)

# Load resistance uncertainty (update column name if yours differs)
if "Std_Rp" in df.columns:
  R_err = np.asarray(df["Std_Rp"].values, dtype=float)
elif "Err_Rp" in df.columns:
  R_err = np.asarray(df["Err_Rp"].values, dtype=float)
else:
  R_err = 0.02 * R_avg

R_0 = R_avg[0]
R_0_err = R_err[0]

# LDR sensitivity exponent gamma: I_norm = (R_avg / R_0)**(-1 / gamma)
gamma = 0.7
ratio = R_avg / R_0
I_norm = ratio ** (-1.0 / gamma)

# Propagate uncertainty from R_avg and R_0 into I_norm:
rel_ratio_err = np.sqrt((R_err / R_avg) ** 2 + (R_0_err / R_0) ** 2)
I_norm_err = (1.0 / gamma) * I_norm * rel_ratio_err


# Generalized cosine model: I_norm(theta) = cos(theta)**m
def cos_power_model(theta_rad, m):
  # Clip cos(theta) slightly above 0 to avoid numerical issues near 90 deg
  c = np.clip(np.cos(theta_rad), 1e-12, 1.0)
  return c**m


popt, pcov = curve_fit(
    cos_power_model,
    angles_rad,
    I_norm,
    p0=[1.0],
    sigma=I_norm_err,
    absolute_sigma=True,
    bounds=([0.0], [10.0]),
)
m_fit = popt[0]
m_err = np.sqrt(np.diag(pcov))[0]

# Goodness of fit (R^2)
theta_fine_deg = np.linspace(angles_deg.min(), angles_deg.max(), 300)
theta_fine_rad = np.radians(theta_fine_deg)
I_pred = cos_power_model(angles_rad, m_fit)
ss_res = np.sum((I_norm - I_pred) ** 2)
ss_tot = np.sum((I_norm - np.mean(I_norm)) ** 2)
r_squared = 1.0 - (ss_res / ss_tot)

# Quick linear check on log-log axes: ln(I_norm) = m * ln(cos(theta))
cos_vals = np.cos(angles_rad)
slope_log, _ = np.polyfit(np.log(cos_vals), np.log(I_norm), 1)

print(f"Fitted exponent m (curve_fit): {m_fit:.4f} ± {m_err:.4f}")
print(f"Log-log slope check          : {slope_log:.4f}")
print(f"R^2                          : {r_squared:.4f}")

# Clean publication styling
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "font.size": 10.5,
    "axes.labelsize": 11.5,
    "axes.titlesize": 12.5,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "legend.fontsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

fig, ax = plt.subplots(figsize=(8.0, 4.8), dpi=300)

ax.errorbar(
    angles_deg,
    I_norm,
    yerr=I_norm_err,
    fmt="o",
    color="#1B4965",
    ecolor="#1B4965",
    elinewidth=1.2,
    capsize=4,
    markersize=6.5,
    label="Measured $\\frac{I(\\theta)}{I(0^\\circ)}$",
    zorder=5,
)
ax.plot(
    theta_fine_deg,
    cos_power_model(theta_fine_rad, m_fit),
    "-",
    color="#C1292E",
    linewidth=2.2,
    label=(
        f"Fit $\\cos^m(\\theta)$: $m = {m_fit:.2f} \\pm {m_err:.2f}$ "
        f"($R^2 = {r_squared:.3f}$)"
    ),
)
ax.plot(
    theta_fine_deg,
    np.cos(theta_fine_rad),
    "--",
    color="#2D6A4F",
    linewidth=1.5,
    label="Lambertian Reference ($m = 1.00$)",
)

ax.set_title(
    "Generalized Cosine Fit to Normalized Intensity",
    pad=12,
    fontweight="bold",
)
ax.set_xlabel("Incident Angle $\\theta$ (deg)", labelpad=8)
ax.set_ylabel("Normalized Intensity $\\frac{I(\\theta)}{I(0^\\circ)}$", labelpad=8)
ax.set_xticks(angles_deg)

x_min, x_max = angles_deg.min(), angles_deg.max()
x_pad = 0.03 * (x_max - x_min)
ax.set_xlim(x_min - x_pad, x_max + x_pad)

y_low = np.min(I_norm - I_norm_err)
y_high = np.max(I_norm + I_norm_err)
y_pad = 0.06 * (y_high - y_low)
ax.set_ylim(max(0.0, y_low - y_pad), y_high + y_pad)

ax.grid(
    True, which="major", linestyle=":", linewidth=0.8, color="#CCCCCC", alpha=0.8
)
ax.minorticks_on()
ax.tick_params(direction="in", which="both", top=False, right=False)
ax.legend(frameon=True, facecolor="white", edgecolor="#E0E0E0", loc="best")

plt.tight_layout()
plt.savefig("lambert_cos_m_fit.pdf", dpi=300, bbox_inches="tight")
plt.show()