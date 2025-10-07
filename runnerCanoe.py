import cantools
import random
import time
import csv
from datetime import datetime

DBC_FILE = "mercedes_benz_e350_2010.dbc"
STREAM_INTERVAL = 0.2  # seconds between messages
CSV_FILE = "simulated_can_stream.csv"


def load_dbc(dbc_file):
    """Load DBC file."""
    db = cantools.database.load_file(dbc_file)
    print(f"✅ Loaded {len(db.messages)} messages from {dbc_file}")
    return db


def generate_random_signal_values(message, last_values):
    """Generate random realistic signal values."""
    values = {}
    for signal in message.signals:
        min_val = signal.minimum if signal.minimum is not None else 0
        max_val = signal.maximum if signal.maximum is not None else (min_val + 100)
        last_val = last_values.get(signal.name, random.uniform(min_val, max_val))
        delta = (max_val - min_val) * 0.05  # small variation
        new_val = last_val + random.uniform(-delta, delta)
        new_val = max(min(new_val, max_val), min_val)
        values[signal.name] = round(new_val, 2)
        last_values[signal.name] = new_val
    return values


def encode_message(message, signal_values):
    """Encode signal values into CAN data bytes; fallback to blank filler."""
    try:
        return message.encode(signal_values)
    except Exception as e:
        print(f"⚠️ Encoding failed for {message.name}: {e}")
        # Create a filler frame with length = message.length bytes
        filler_length = message.length if message.length else 8
        return bytes([0x00] * filler_length)


def format_can_frame(timestamp, message, data):
    """Return a formatted CANoe-like frame string."""
    time_str = timestamp.strftime("%H:%M:%S.%f")[:-3]
    can_id = f"0x{message.frame_id:X}"
    dlc = len(data)
    data_str = " ".join(f"{b:02X}" for b in data)
    return f"{time_str:<15} {can_id:<8} {message.name:<20} {dlc:<3} {data_str}"


def stream_and_log_can_frames(db):
    """Simulate and log CAN frames to console + CSV."""
    last_values = {}

    with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Timestamp", "Message_ID", "Message_Name", "DLC", "Data"])

        print("Timestamp        ID       Name                 DLC Data")
        print("-" * 70)

        try:
            while True:
                message = random.choice(db.messages)
                values = generate_random_signal_values(message, last_values)
                data = encode_message(message, values)
                timestamp = datetime.now()
                line = format_can_frame(timestamp, message, data)

                # Print to console
                print(line)

                # Write to CSV
                writer.writerow([
                    timestamp.strftime("%H:%M:%S.%f")[:-3],
                    f"0x{message.frame_id:X}",
                    message.name,
                    len(data),
                    " ".join(f"{b:02X}" for b in data)
                ])

                time.sleep(STREAM_INTERVAL)

        except KeyboardInterrupt:
            print(f"\n📁 Simulation stopped. Data saved to '{CSV_FILE}'.")


if __name__ == "__main__":
    db = load_dbc(DBC_FILE)
    stream_and_log_can_frames(db)
