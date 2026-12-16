# Digital_Alchemy_Project_CHEM501
CHEM501 – Digital Alchemy Project

# CHEM501 – Dynamic Posture Monitor

**Group:** Anoushka Priyom, Laura Kownacka

A wearable posture monitor. A Nicla Sense ME sensor on the neck, pelvis or leg measures tilt (accelerometer) and rotation speed (gyroscope). An Arduino MKR WiFi 1010 sends the readings to Python over MQTT. Python saves them as CSV files, stores them in an SQLite database, and plots the results.

////
Sensor → Arduino → MQTT → Python → CSV → SQLite database → graphs
////

# Setup

**Required Arduino boards and libraries**
Arduino Mbed OS Nicla Board
Arduino SAMD Boards
Arduino_BHY2
Arduino_BHY2Host
WiFiNINA
ArduinoMqttClient

**Required Python libraries**
matplotlib.pyplot
ipython-sql
sqlite
pandas
openpyxl
paho-mqtt

## Files

| File | What it does |
|---|---|
| `DynamicPostureMonitor/DynamicPostureMonitor.ino` | Arduino code: reads the sensors and sends the data |
| `DynamicPostureMonitor.py` | **Main file.** Records data and makes the neck and gyro graphs |
| `DynamicPostureDataCollectionFunction.py` | Collects data over MQTT and saves CSV files |
| `RollCalculationFunction.py` | Turns accelerometer data into a tilt angle |
| `DisplayPosture...Function.py`, `gyro_graph.py` | Neck and gyroscope graphs |
| `dynamicSQL.ipynb` | Builds the SQLite database from the CSV files |
| `posture_graphs.py` | Leg and pelvis graphs from the database |
| `CalibrationDataRoll/`, `data_recorded/` | Recorded data |

## Setup

- **Arduino libraries:** Arduino_BHY2, Arduino_BHY2Host, WiFiNINA, ArduinoMqttClient
- **Python:** `pip install numpy pandas matplotlib paho-mqtt jupyter`
- Create `DynamicPostureMonitor/arduino_secrets.h` with `SECRET_SSID`, `SECRET_PASS` and `SECRET_SERVER` (WiFi name, password, MQTT broker). Don't upload it to GitHub.

## Instructions

1. **Upload** `DynamicPostureMonitor.ino` to the MKR, then connect it to a battery.
2. **Attach** the box firmly to the neck, pelvis or leg (vertical, wire pointing up).
3. **Record:** set `filename` and `collection_duration` (readings, 1 per second) in `DynamicPostureMonitor.py`, then run `python3 DynamicPostureMonitor.py`.
4. **Database:** add the new recording to `dynamicSQL.ipynb` and click **Run All**. This makes `DynamicPostureData.db` (a metadata table plus accelerometer, gyroscope and roll tables, linked by `experiment_id`).
5. **Graphs:** run `python3 posture_graphs.py`.

## Results

- **Neck:** perfect, OK and bad posture gave clearly different tilt angles.
- **Leg:** moving 2.5% of the time in perfect posture, 35.5% in OK and 80% in bad (moving = faster than 10°/s). Walking and sitting were easy to tell apart.
- **Pelvis:** the sensor slipped, so the data was unreliable.
