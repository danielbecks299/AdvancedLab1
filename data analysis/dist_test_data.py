# Test data for project

import serial
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

arduino = serial.Serial("/dev/cu.usbmodem101", 9600)

# planned distances in cm (10 up to 90 in steps of 10)
distances = range(10, 91, 10)

# List to collect summary rows for every iteration
summary_list = []

for dist in distances:
  input(f"Position light at {dist} cm and press Enter to record...")

  time_array = []
  A0_array = []

  # Collection loop
  while True:
    line = arduino.readline().decode().strip()
    if line:
      try:
        t, A0 = map(float, line.split(","))
        time_array.append(t)
        A0_array.append(A0)
        if len(time_array) >= 500:  # Stop condition
          break
      except ValueError:
        continue

  # convert to volts
  raw_signal = np.array(A0_array, dtype=float)
  v_out = raw_signal / 204.6

  # Find the resistance of the photoresistor
  R1 = 1000
  R_p = R1 * (v_out/(5 - v_out))
  avg_rp = np.average(R_p)

  # Save individual time-series file 
  df_run = pd.DataFrame({"Time_ms": time_array, "Voltage_V": R_p})
  filename = f"with_light_{dist}cm.csv"
  df_run.to_csv(filename, index=False)
  print(f"Saved: {filename}")

  # Append this distance's result to our summary list
  summary_list.append({"Dist_cm": dist, "Avg_Rp": avg_rp})

arduino.close()

# Combine and save the summary file for all distances at the very end
df_summary = pd.DataFrame(summary_list)
df_summary.to_csv("Average_with_Light.csv", index=False)
print("Saved summary file: Average_with_Light.csv")
