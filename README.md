Digital_Alchemy_Project_CHEM501

# CHEM501 – Dynamic Posture Monitor

**Group:** Anoushka Priyom, Laura Kownacka

A wearable posture monitor. A Nicla Sense ME sensor on the neck, pelvis or leg measures roll (accelerometer) and rotation speed (gyroscope). An Arduino MKR WiFi 1010 sends the readings to Python over MQTT. Python saves them as CSV files, stores them in an SQLite database, and plots the results.

////
Sensor → Arduino → MQTT → Python → CSV → SQLite database → graphs
////

# Setup

**Required Arduino boards and libraries**
- Arduino Mbed OS Nicla Board
- Arduino SAMD Boards
- Arduino_BHY2
- Arduino_BHY2Host
- WiFiNINA
- ArduinoMqttClient

**Required Python libraries**
- matplotlib
- numpy
- SQlite
- pandas
- paho-mqtt

**Create a new conda environment using the following commands in Anaconda Prompt:**
```bash
conda create -n Dynamic_posture_monitor

conda activate Dynamic_posture_monitor

conda install python pandas matplotlib numpy SQLite

conda install conda-forge::paho-mqtt

```

**Downloading the code:** <br />
The code can either be downloaded from the GitHub page as a ZIP, or the repository cloned.
To clone the repository:
1. Within GitHub Desktop, select File>Clone Repository
2. Select URL
3. Copy and paste the link to the GitHub repository (https://github.com/AnoushkaPriyom/Digital_Alchemy_Project_CHEM501.git) and select a folder to store it in.
4. Press Clone

## How to run each file

Run the files in this order. The database must be built first.

| Order | Command | What happens | Needs Arduino? |
|---|---|---|---|
| 1 | `pip install -r requirements.txt` | Installs the Python packages (only the first time) | No |
| 2 | Open `dynamicSQL.ipynb` → **Run All** | Builds the database `DynamicPostureData.db` from the CSV files | No |
| 3 | `python3 posture_graphs.py` | Makes the leg and pelvis graphs | No |
| 4 | `python3 DynamicPostureMonitor.py` | Records new data, then makes the neck and gyroscope graphs | **Yes** |

**Without the Arduino**, `DynamicPostureMonitor.py` will show "Collecting data" and wait. Press `Ctrl+C` to stop it.

**These files only contain functions** and do nothing when run on their own. They are used by `DynamicPostureMonitor.py`:
- `DynamicPostureDataCollectionFunction.py`
- `RollCalculationFunction.py`
- `DisplayPostureDataFunction.py`
- `DisplayPostureCalibrationDataFunction.py`
- `gyro_graph.py`


## Testing each function without the Arduino

Run these in the Terminal from the project folder. They use data already saved in the repo.

| Function | What it does | What you will see |
|---|---|---|
| Neck calibration graph | Plots perfect, OK and bad neck posture | A graph window |
| Neck posture graph | Sorts a 30-minute neck recording into postures | A PNG file in the folder |
| Gyroscope graph | Plots the leg's rotation speed | A graph window |
| Roll calculation | Turns accelerometer data into an angle | A new `ROLL_` CSV file |

**Commands:**

```bash
# Neck calibration graph
python3 -c "from DisplayPostureCalibrationDataFunction import DisplayPostureCalibrationData; DisplayPostureCalibrationData()"

# Neck posture graph
python3 -c "import pandas as pd; from DisplayPostureDataFunction import DisplayPostureData; r = pd.read_csv('CalibrationDataRoll/ROLL_MEASUREMENT_1_1800.csv'); DisplayPostureData(r['Roll (degrees)'].values, r, 'test_neck')"

# Gyroscope graph
python3 -c "import pandas as pd; from gyro_graph import GyroscopeGraph; GyroscopeGraph(pd.read_csv('data_recorded/BAD_leg_gyr_200.csv'))"

# Roll calculation (copy the CSV into the main folder first)
cp data_recorded/perfect_leg_acc_200.csv .
python3 -c "import pandas as pd; from RollCalculationFunction import RollCalculation; RollCalculation(pd.read_csv('perfect_leg_acc_200.csv'), 'perfect_leg')"
```

`DynamicPostureDataCollectionFunction.py` needs live data from the Arduino, so it cannot be tested this way.
## Files

| File | What it does |
|---|---|
| DynamicPostureMonitor/DynamicPostureMonitor.ino | Arduino code: reads the sensors and sends the data |
| DynamicPostureMonitor.py | Main file. Records data and makes the neck and gyro graphs |
| DynamicPostureDataCollectionFunction.py | Collects data over MQTT and saves CSV files |
| RollCalculationFunction.py | Turns accelerometer data into a roll angle |
| DisplayPosture...Function.py, gyro_graph.py | Neck and gyroscope graphs |
| dynamicSQL.ipynb | Builds the SQLite database from the CSV files |
| posture_graphs.py | Leg and pelvis graphs from the database |
| CalibrationDataRoll/, data_recorded/ | Recorded data |


## Instructions

1. **Upload** `DynamicPostureMonitor.ino` to the MKR, then connect it to a battery and make sure a WiFi source is available. WiFi details will need to be added to an arduino_secrets.h file and stored in the same folder as the DynamicPostureMonitor.ino file.
2. **Attach** the box firmly to the neck, pelvis or leg (vertical, wire pointing up). Tape may be used.
3. **Setup** the SQL Database by running the `dynamicSQL.ipynb` file. 
4. **Record:** set `filename` and `collection_duration` (readings, 1 per second) in `DynamicPostureMonitor.py`, then run `python3 DynamicPostureMonitor.py` in the terminal. Alternatively, a Jupyter notebook can be used to run the code.
5. **Database:** add the new recording to `dynamicSQL.ipynb` and click **Run All**. This makes `DynamicPostureData.db` (a metadata table plus accelerometer, gyroscope and roll tables, linked by `experiment_id`).
6. **Adding a new recording**
- Move the new CSV files (`_acc_`, `_gyr_` and `ROLL_`) into `data_recorded/`.
- In `dynamicSQL.ipynb`, add the recording to the `metadata` list, e.g. `('new_legposition', 'leg', 'perfect', 200)`.
- Add each CSV file to the `data_files` list, e.g. `('new_legposition', 'data_recorded/new_legposition_gyr_200.csv', 'gyroscope_data')`.
- Click Run All. New recordings are added, and existing ones are skipped.
7. **Graphs:** run `python3 posture_graphs.py`, `python3 gyro_graph.py`, `python3 DisplayPostureDataFunction.py` .
   
## Results

- **Neck:** Perfect, OK and bad posture gave clearly different tilt angles.
- **Leg:** Moving 2.5% of the time in perfect posture, 35.5% in OK and 80% in bad (moving = faster than 10°/s). Walking and sitting were easy to tell apart.
- **Pelvis:** The angle jumps whenever the position was shifted or adjusted.

## If it doesn't work

| Problem | What to do |
|---|---|
| `ModuleNotFoundError: No module named ...` | Install the missing package, e.g. `pip install pandas` |
| `FileNotFoundError` | Run the command from the project folder (`cd Digital_Alchemy_Project_CHEM501`) and check the file is in the right folder |
| `no such table` | The database hasn't been built yet. Run `dynamicSQL.ipynb` first |
| `ImportError: cannot import name ...` | Your files are out of date. Run `git pull` to get the latest versions |
| Arduino Serial Monitor shows only dots `....` | It can't connect to WiFi. Check the name and password in `arduino_secrets.h`, and use a 2.4 GHz network or hotspot |
| `MQTT connection failed` | Check the broker address in `arduino_secrets.h` and that port `1883` is not blocked |
| Python waits but no data arrives | Press the reset button on the MKR, wait for "Waiting for Python to start collection" in the Serial Monitor, then run again |
| Data looks mixed up or random | Another device may be using the same MQTT topics. Give the topics unique names in both the `.ino` file and the Python collection file |
| Lots of zeros at the start | The sensor started before WiFi was ready. Wait a few seconds after connecting before recording |
| A graph window opens and the code stops | Close the graph window and the next one will appear |
| `MISSING` in `dynamicSQL.ipynb` | A file name in the `data_files` list is spelt wrong (capital letters count) |

## Frequently Asked Questions

1. **The DynamicPostureMonitor.py code is running, but data is not being collected. Why?** <br />

- If one sees:
```
Starting data collection:
Collecting data 20 seconds
```
- but no data is being collected, check that the Arduino is connected to the WiFi source. Once connected to WiFi, data collection should proceed:
```
Starting data collection:
Collecting data 20 seconds
Accelerometer reading 1 received: [   0.  -19. 4092.  134.]
Gyroscope reading 1 received: [0. 0. 0. 1.]
Accelerometer reading 2 received: [1019.  -16. 4093.  136.]
Gyroscope reading 2 received: [1.019e+03 0.000e+00 0.000e+00 1.000e+00]
```
2. **Will running the database notebook twice save everything twice?**
- No. It checks each recording first and skips any that are already saved.

3. **Where do I put my WiFi details?**
- In `DynamicPostureMonitor/arduino_secrets.h`. This file is not on GitHub, so you need to create it yourself.

4. **Why was the gyroscope used for the leg, and the accelerometer for the neck and pelvis?**
- The accelerometer measures tilt, which changes when the neck or back leans. The leg's tilt barely changed between postures, but how much it moved did, and that is what the gyroscope measures.

5. **How do I change how long a recording lasts?**
- Change `collection_duration` in `DynamicPostureMonitor.py`. The Arduino takes 1 reading per second, so `200` = 200 seconds.

6. **Do I need the Arduino to see the graphs?**
- No. The recorded data is already in the repo. Run `dynamicSQL.ipynb`, then `python3 posture_graphs.py`.

