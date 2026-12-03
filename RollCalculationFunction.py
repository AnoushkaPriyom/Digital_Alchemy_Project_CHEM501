
#This function will calculate the roll angle from the accelerometer readings. 
def RollCalculation(acc_data, filename):
#Importing the necessary libraries.
    import pandas as pd
    import numpy as np
#Using the accelerometer data from the saved csv file of the most recent reading.
    data_accel = pd.read_csv(filename +'_acc_' + str(len(acc_data)) + '.csv') 
#defining a function for the roll calculation. 
    def roll(y,z):
        roll = ((np.arctan2(y, z) * 180 / np.pi)-90)*(-1) #Using the formula for roll calculation, and setting the starting position to 0 degrees. Roll is now defined as degrees around the x-axis.
        return roll
#calculating the roll for every value of y and z in the accelerometer data, and saving it to a list.
    roll_values_acc=[]
    for i in range(len(acc_data)):
        y = data_accel['accY'][i]
        z = data_accel['accZ'][i]
        roll_values_acc.append(roll(y, z))
#Saving the data to a new csv file and returning the roll data as a dataframe.
    roll_data = pd.DataFrame({'Time (ms)': data_accel['Time (ms)'], 'Roll (degrees)': roll_values_acc})
    roll_data.to_csv('ROLL_' + filename + '_acc_' + str(len(roll_data)) + '.csv')
    return roll_data
