#This code collects accelerometer and gyroscope measurements from the Nicla Sense ME and sends the measurements from the Arduino MKR WiFi 1010 using MQTT. 

#Install paho-mqtt if not installed already.
#pip install paho-mqtt

#SET FILENAME AND COLLECTION DURATION BEFORE RUNNING THE CODE! Add 'body_part' and 'posture' for additional detail about the data.

#This is the main function with code that will request and collect the accelerometer and gyroscope data from Arduino. 
from DynamicPostureDataCollectionFunction import DynamicPostureDataCollection

#Set the filename. This will be used to save the raw accelerometer and gyroscope data in a csv file.
filename = 'test_10'
#Set how many readings to collect (1 reading per second).
collection_duration = 10
# Set the body part that the Arduino is attached to. 'neck', 'leg' or 'pelvis'.
body_part = 'neck' 
#Add the posture category. 'measurement' for measured data, 'perfect', 'ok' or 'bad' for calibration data.
posture = 'measurement' 
#Run function and collect accelerometer and gyroscope data. 
acc_data, gyr_data = DynamicPostureDataCollection(filename, collection_duration)

#From the collected accelerometer data, the roll angle in degrees will be calculated using RollCalculationFunction. Output is saved in a csv file.
from RollCalculationFunction import RollCalculation
roll_data = RollCalculation(acc_data, filename)
roll_values_acc = roll_data['Roll (degrees)'].values

#This function will display the roll values in a scatter plot, with time on the x axis and roll ange on the y axis. Posture category is determined by previously calculated roll values in the calibration data.
from DisplayPostureDataFunction import DisplayPostureData
DisplayPostureData(roll_values_acc, roll_data, filename)

#This function can be used to display the calibration data. Running this code is not necessary for the main code to run, can be commented out.
from DisplayPostureCalibrationDataFunction import DisplayPostureCalibrationData
DisplayPostureCalibrationData()

#This reads the gyroscope data and makes a graph
from gyro_graph import GyroscopeGraph
GyroscopeGraph(gyr_data)

#This makes the leg and pelvis graphs from the data saved in the SQL database.
from posture_graphs import CalibrationGraph, MovementBarChart, LegMovementVsSitting
CalibrationGraph('Perfect_pelvic_position', 'OK_pelvic_position', 'BAD_pelvic_position', 'pelvis')
MovementBarChart('perfect_leg', 'OK_leg', 'BAD_leg', 'leg')
LegMovementVsSitting('CalibrationDataRoll/leg_knee_movement_2026-12-03_21-20.csv',
                     'CalibrationDataRoll/leg_knee_sitting_2026-12-03_21-57.csv')
