#This code can be used to display the calibration data which creates categories for posture monitoring. Previosuly collected accelerometer data stored in csv files is used. Files can be swapped to accomodate the individual who's posture is being monitored.
#This code is a bonus feature and not neccesary for the main code to run.
import pandas as pd
import matplotlib.pyplot as plt

def DisplayPostureCalibrationData(): #Displays the NECK calibration data (perfect, ok and bad posture).

    #Reading the csv files that contain the already calculated roll values.
    perfect_posture_data = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_PERFECT_200.csv', index_col=0) 
    ok_posture_data = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_OK_200.csv', index_col=0) 
    bad_posture_data = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_BAD_200.csv', index_col=0) 

    #Plotting the data in a scatter plot to show the differences in roll values for perfect, ok and bad posture. Colour coding is used for clarity.
    fig = plt.figure(figsize=(12, 6))

    ax2 = fig.add_subplot(111)
    ax2.scatter(perfect_posture_data['Time (ms)'], perfect_posture_data['Roll (degrees)'], c='green')
    ax2.scatter(ok_posture_data['Time (ms)'], ok_posture_data['Roll (degrees)'], c='orange')
    ax2.scatter(bad_posture_data['Time (ms)'], bad_posture_data['Roll (degrees)'], c='magenta')
    plt.xlabel('Time (ms)')
    plt.ylabel('Roll (degrees)')
    plt.legend(['Perfect Posture', 'Ok Posture', 'Bad Posture'])
    plt.savefig('PostureCalibrationData.png', dpi=200, bbox_inches='tight')

