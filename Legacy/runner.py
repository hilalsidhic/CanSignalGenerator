import cantools
import random
import csv
import time
from datetime import datetime

# === CONFIG ===
DBC_FILE = 'mercedes_benz_e350_2010.dbc'
OUTPUT_FILE = 'can_stream.csv'
STREAM_INTERVAL = 0.2  # seconds between CAN messages
PRINT_EVERY = 10  # how many messages before printing summary


# === FUNCTIONS ===

def load_dbc(dbc_file):
    """Load DBC file and return a CAN database object."""
    print(f"Loading DBC: {dbc_file} ...")
    db = cantools.database.load_file(dbc_file)
    print(f"Loaded {len(db.messages)} CAN messages.")
    return db


def generate_random_signals(message, last_values):
    """Generate realistic random values for each signal, with smooth transitions."""
    signal_data = {}
    for signal in message.signals:
        min_val = signal.minimum if signal.minimum is not None else 0
        max_val = signal.maximum if signal.maximum is not None else (min_val + 100)

        # Get last value to make transition smooth
        last_val = last_values.get(signal.name, random.uniform(min_val, max_val))
        delta = (max_val - min_val) * 0.05  # 5% smooth variation
        new_val = last_val + random.uniform(-delta, delta)
        new_val = max(min(new_val, max_val), min_val)

        signal_data[signal.name] = round(new_val, 2)
        last_values[signal.name] = new_val

    return signal_data


def write_to_csv(writer, timestamp, message, signal_data):
    """Write all signals of one message to CSV."""
    for name, value in signal_data.items():
        writer.writerow([
            timestamp,
            hex(message.frame_id),
            message.name,
            name,
            value
        ])


def stream_can_data(db, output_file, interval):
    """Continuously stream CAN signals and log them."""
    last_values = {}
    message_count = 0

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'message_id', 'message_name', 'signal_name', 'signal_value'])

        print(f"Starting CAN stream → Logging to {output_file}")
        try:
            while True:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
                message = random.choice(db.messages)
                signal_data = generate_random_signals(message, last_values)
                write_to_csv(writer, timestamp, message, signal_data)

                message_count += 1
                if message_count % PRINT_EVERY == 0:
                    print(f"[{timestamp}] Sent {message.name}: {len(signal_data)} signals")

                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n⏹️ Streaming stopped by user.")
            print(f"Total messages simulated: {message_count}")


# === MAIN EXECUTION ===
if __name__ == "__main__":
    db = load_dbc(DBC_FILE)
    stream_can_data(db, OUTPUT_FILE, STREAM_INTERVAL)
