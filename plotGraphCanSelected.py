import json
import matplotlib.pyplot as plt

# Config
INPUT_JSON = "decoded_can_events_5s_statechange.json"
OUTPUT_PLOT = "can_utilization_selected.png"
BUS_SPEED_BPS = 500_000  # 500 kbps
BITS_PER_MESSAGE = 8 * 8  # 8 bytes per message
INTERVAL = 5  # seconds

# List of CAN message names to monitor
SELECTED_MESSAGES = ["STEER_TORQUE", "GAS_PEDAL", "GEAR_PACKET"]

# Load JSON
with open(INPUT_JSON, 'r', encoding='utf-8') as f:
    event_groups = json.load(f)

utilization = []
intervals = []

for idx, interval in enumerate(event_groups):
    events = interval.get("events", {})
    
    # Sum counts for selected messages
    active_count = sum(count for msg, count in events.items() if msg in SELECTED_MESSAGES)
    
    # Total bits sent in this interval
    total_bits = active_count * BITS_PER_MESSAGE
    
    # Utilization %
    util_percent = (total_bits / (BUS_SPEED_BPS * INTERVAL)) * 100
    utilization.append(util_percent)
    
    # Use interval start as x-axis label (optional)
    intervals.append(interval.get("interval_start", f"{idx*INTERVAL}s"))

# Plot
plt.figure(figsize=(12,5))
plt.plot(intervals, utilization, marker='o')
plt.xlabel("Time (HH:MM:SS)")
plt.ylabel("CAN Utilization (%)")
plt.title(f"CAN Utilization for Selected Messages per {INTERVAL}-second Interval")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT_PLOT)