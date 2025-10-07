import cantools
import csv
from datetime import datetime
import json

# Paths
DBC_FILE = "mercedes_benz_e350_2010.dbc"
CSV_FILE = "simulated_can_stream.csv"
OUTPUT_FILE = "decoded_can_events_5s_statechange.json"

# Load DBC
db = cantools.database.load_file(DBC_FILE)

# To track last seen values
previous_values = {}

def get_changed_signals(frame_id, data_hex):
    """
    Return a list of signals whose values changed compared to last seen.
    """
    message = db.get_message_by_frame_id(frame_id)
    if not message:
        return []

    try:
        data_bytes = bytes(int(b, 16) for b in data_hex.split())
        decoded = message.decode(data_bytes)
        changed_signals = []

        # compare current with previous
        for sig in message.signals:
            sig_name = f"{message.name}:{sig.name}"
            val = decoded.get(sig.name)

            if sig_name not in previous_values:
                previous_values[sig_name] = val
                continue

            if val != previous_values[sig_name]:
                # state change detected
                changed_signals.append(message.name)

            previous_values[sig_name] = val

        # Return unique message names that had any signal change
        return list(set(changed_signals))

    except Exception:
        return []

# Process CSV
INTERVAL = 5  # seconds
event_groups = []
current_interval_start = None
current_events = {}

with open(CSV_FILE, newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)

    for row in reader:
        timestamp = datetime.strptime(row['Timestamp'], "%H:%M:%S.%f")
        frame_id = int(row['Message_ID'], 16)
        data_hex = row['Data']

        interval_start = timestamp.replace(second=(timestamp.second // INTERVAL) * INTERVAL, microsecond=0)
        if current_interval_start is None:
            current_interval_start = interval_start

        if interval_start != current_interval_start:
            if current_events:
                event_groups.append({
                    "interval_start": current_interval_start.strftime("%H:%M:%S"),
                    "events": current_events
                })
            current_events = {}
            current_interval_start = interval_start

        changed_signals = get_changed_signals(frame_id, data_hex)
        for msg_name in changed_signals:
            current_events[msg_name] = current_events.get(msg_name, 0) + 1

if current_events:
    event_groups.append({
        "interval_start": current_interval_start.strftime("%H:%M:%S"),
        "events": current_events
    })

with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(event_groups, f, indent=2)

print(f"✅ CAN event log (only on state change) saved to '{OUTPUT_FILE}'")
