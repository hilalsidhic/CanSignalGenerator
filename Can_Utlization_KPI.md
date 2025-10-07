# CAN Bus Utilization & Event Counting – Summary

## 1. Overview

We are monitoring CAN bus activity by decoding CAN messages from a `.dbc` file and counting **state-change events** in selected signals. The data is grouped in **5-second intervals**, and utilization is calculated based on the number of bits transmitted versus the bus capacity.

This approach mimics a **Centralized Test Manager (CTM)** KPI dashboard where functional signals (like `STEER_TORQUE`, `GEAR_LEVER`) are used to measure actual rig activity instead of hardware metrics like CPU usage.

---

## 2. Data Flow

1. **CAN messages → CSV**
   Raw CAN frames are logged to a CSV with the following fields:

   * Timestamp
   * Message_ID
   * Message_Name
   * DLC (Data Length Code)
   * Data (hex bytes)

2. **CSV → Decoded JSON (5-second intervals)**
   Using `cantools`:

   * Messages are decoded based on the `.dbc`.
   * Each signal is monitored for changes from its previous state.
   * If a signal changes its value, it is counted as **1 event** for that interval.

3. **JSON structure**

```json
[
  {
    "interval_start": "HH:MM:SS",
    "events": {
      "SIGNAL_NAME_1": count,
      "SIGNAL_NAME_2": count
    }
  }
]
```

* Only signals with events are listed.
* Signals that do not change are ignored.

---

## 3. Utilization Formula

For each interval:

```
Active Bits = sum(selected message events * BITS_PER_MESSAGE)
```

```
CAN Utilization (%) = (Active Bits / (Bus Speed (bps) * Interval (s))) * 100
```

Where:

* **BITS_PER_MESSAGE** = 8 bytes × 8 bits = 64 bits (per CAN frame)
* **Bus Speed** = 500,000 bps (for a 500 kbps bus)
* **Interval** = 5 seconds

Example:

```
If in a 5-second interval:
- STEER_TORQUE = 2 events
- GEAR_LEVER = 1 event

Total active bits = (2 + 1) × 64 = 192 bits
Utilization (%) = 192 / (500,000 × 5) * 100 ≈ 0.0077%
```

---

## 4. Event Counting Logic

* Count only **selected signals/messages** for utilization.
* Count **state-change events**: a message is counted only if its signal changes compared to the previous interval.
* Ignore repeated or blank signals (no change).
* Group events into **fixed intervals** (5 seconds in our case).

---

## 5. Observations with Dummy Data

* With simulated data, utilization is extremely low (~0.002–0.01%).
* This is expected because:

  * Only a few signals change per interval.
  * Dummy data may not represent realistic CAN activity frequency.
* For meaningful utilization metrics:

  * Use **real vehicle test data**.
  * Include more frequently updating signals (like wheel speed, pedal position, steering torque).

---

## 6. Recommendations / Possible Improvements

1. **Higher granularity intervals**

   * If signal changes are sparse, 5 seconds may average out events. Try 1-second intervals for more detail.

2. **Include multi-byte signals**

   * Some signals represent multiple sub-values. Decoding all sub-signals can increase event counts.

3. **Weighted utilization**

   * Consider weighting signals by importance or typical payload size for a more accurate functional utilization metric.

4. **Stacked per-signal plots**

   * Visualize utilization per selected signal to identify which components are contributing most.

5. **Compare to bus capacity**

   * Current utilization is very low because not all frames are included. For real data, you might also consider **all periodic frames**, not just state-change events.

---

## 7. Summary

* **Event counting per signal** gives a domain-relevant KPI for test rigs.
* **CAN utilization** based on event counts provides an estimate of bus activity per interval.
* Dummy data gives near-zero utilization; real test data will give actionable insights.
