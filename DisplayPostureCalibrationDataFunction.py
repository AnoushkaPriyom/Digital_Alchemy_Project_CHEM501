#This code can be used to display the calibration data which creates categories for posture monitoring. Previosuly collected accelerometer data stored in csv files is used. Files can be swapped to accomodate the individual who's posture is being monitored.
#This code is a bonus feature and not neccesary for the main code to run.
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def DisplayPostureCalibrationData(): #Displays the NECK calibration data (perfect, ok and bad posture).

    #Reading the csv files that contain the already calculated roll values.
    perfect_posture_data = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_PERFECT_200.csv', index_col=0) 
    ok_posture_data = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_OK_200.csv', index_col=0) 
    bad_posture_data = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_BAD_200.csv', index_col=0) 

    #Creating and empty plot to later plot the data in a scatter plot to show the differences in roll values for perfect, ok and bad posture. Colour coding will be used for clarity.
    fig = plt.figure(figsize=(12, 6))

    #calculating the slope and intercept for all 3 sets of data using np.polyfit. '1' is used to plot a straight linear line. 
    perfect_slope,perfect_intercept = np.polyfit(perfect_posture_data['Time (ms)'], perfect_posture_data['Roll (degrees)'],1)
    ok_slope, ok_intercept = np.polyfit(ok_posture_data['Time (ms)'], ok_posture_data['Roll (degrees)'],1)
    bad_slope, bad_intercept = np.polyfit(bad_posture_data['Time (ms)'], bad_posture_data['Roll (degrees)'],1)

    #Adding the data to the plot and colour coding. '['Time (ms)']' goes on the x axis and '['Roll (degrees)']' on the y axis.
    ax2 = fig.add_subplot(111)
    ax2.scatter(perfect_posture_data['Time (ms)'], perfect_posture_data['Roll (degrees)'], c='green')
    ax2.scatter(ok_posture_data['Time (ms)'], ok_posture_data['Roll (degrees)'], c='orange')
    ax2.scatter(bad_posture_data['Time (ms)'], bad_posture_data['Roll (degrees)'], c='magenta')
    
    #plot the lines of best fit using y=mx+c.
    ax2.plot(perfect_posture_data['Time (ms)'], perfect_slope * perfect_posture_data['Time (ms)'] + perfect_intercept, c='green')
    ax2.plot(ok_posture_data['Time (ms)'],ok_slope * ok_posture_data['Time (ms)']+ ok_intercept, c='orange')
    ax2.plot(bad_posture_data['Time (ms)'],bad_slope * bad_posture_data['Time (ms)']+ bad_intercept, c='magenta')

    #use the numpy corrcoef to calculate the correlation coefficent, then square it (**2) to get R squared (coefficient of determination) value.
    perfect_r_squared = np.corrcoef(perfect_posture_data['Time (ms)'], perfect_posture_data['Roll (degrees)'])[0,1]**2
    ok_r_squared = np.corrcoef(ok_posture_data['Time (ms)'], ok_posture_data['Roll (degrees)'])[0,1]**2
    bad_r_squared = np.corrcoef(bad_posture_data['Time (ms)'], bad_posture_data['Roll (degrees)'])[0,1]**2

    #use numpy to calculate standard deviation (std) to show fluctuation between readings and therefore "how easy each posture can be to maintain"
    standard_deviation_perfect=np.std(perfect_posture_data['Roll (degrees)'])
    standard_deviation_ok=np.std(ok_posture_data['Roll (degrees)'])
    standard_deviation_bad=np.std(bad_posture_data['Roll (degrees)'])
    
    
    #Plot the equations of each line on the plot. 'f'' is used to plot as a string of text. '.2e', '.4f' are used to show number of decimal points. transform=ax2.transAxes plots the equations on the actual plot. Colour is also set.
    plt.text(0.02, 0.20, f'Perfect: y = {perfect_slope:.2e}x + {perfect_intercept:.2f}, R² = {perfect_r_squared:.4f}', transform=ax2.transAxes, color='green', fontsize=15)
    plt.text(0.02, 0.35, f'OK: y = {ok_slope:.2e}x + {ok_intercept:.4f}, R² = {ok_r_squared:.4f}', transform=ax2.transAxes, color='orange', fontsize=15)
    plt.text(0.02, 0.75, f'Bad: y = {bad_slope:.2e}x + {bad_intercept:.4f}, R² = {bad_r_squared:.4f}', transform=ax2.transAxes, color='magenta', fontsize=15)

    #add the standard deviation values under the plot. 'ha' stands for horizontal axis i.e. where the text will be. :.4f is the number of decimal points. Numbers at the start determine location of text.
    plt.figtext(0.5, -0.01,f'Standard deviation Perfect:{standard_deviation_perfect:.4f}, Standard deviation OK:{standard_deviation_ok:.4f}, Standard deviation Bad:{standard_deviation_bad:.4f}',ha='center', fontsize=15)
    
    #Add labels and legend to the plot, and save it as a .png file.
    plt.xlabel('Time (ms)', fontsize=15)
    plt.ylabel('Roll (degrees)', fontsize=15)
    plt.legend(['Perfect Posture', 'Ok Posture', 'Bad Posture'],fontsize=15, loc='lower right', bbox_to_anchor=(1, 0.20)) #bbox_to_anchor is used to fine-tune the location of the legend to not block the plotted points.
    plt.savefig('PostureCalibrationData.png', dpi=200, bbox_inches='tight')

