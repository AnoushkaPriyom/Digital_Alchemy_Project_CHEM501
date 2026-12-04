# Digital_Alchemy_Project_CHEM501
CHEM501 – Digital Alchemy Project

Group members names:
Anoushka Priyom,
Laura Kownacka
### Introduction
This code is designed to collect accelerometer and gyroscope data from a Nicla Sense ME and communicate this data through Arduino MKR WiFi 1010 and MQTT to be processed and displayed in Python. This data is processed to display patterns in posture and movement. Data is visualised using plots, stored in .csv files and metadata stored in SQL databases. This project aims to achieve FAIR practice.

 ### Setup
 #### Required Arduino boards and libraries
1. Arduino Mbed OS Nicla Board
2. Arduino SAMD Boards
3. Arduino_BHY2
4. Arduino_BHY2Host
5. WiFiNINA
6. ArduinoMqttClient

#### Required Python libraries
1. matplotlib.pyplot
2. ipython-sql
3. sqlite
4. pandas
5. openpyxl
6. paho-mqtt

## INSTRUCTIONS
1. Use the DynamicPostureMonitor.py file to run the code. This code uses all the other functions found in the other files. 

2. Upload the DynamicPostureMonitor.ino code to the Arduino and ensure the arduino_secrets.h file is updated with the relevant details for WiFi connection.
3. Connect the Arduino to a battery.
4. Before running the code, attach the Arduino box to the top of the spine (back of the neck), the pelvis (lower back) or the leg with strong tape before running the Python code from the DynamicPostureMonitor.py code. Ensure the Arduino box is vertical and that the wire is pointing upwards.

5. Before running the code in DynamicPostureMonitor.py, update the filename and the collection duration and all other suggested metadata.
6. Run the code.

All the collected data will be stored in accordingly named .csv files, plots saved as .png files and data and metadata stored in the SQL database.
