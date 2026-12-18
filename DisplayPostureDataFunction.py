#This function will use the accelerometer data and display it in a scatter plot, colour coded by posture category.
import matplotlib.pyplot as plt 
import pandas as pd

#This function will take pre-recorded roll data stored in csv files based on one individual's posture. These act as the calibration data for the posture categories. These can be modified to fit different individual's posture habits.
def DisplayPostureData(roll_values_acc, roll_data, filename):
    perfect = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_PERFECT_200.csv')
    ok = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_OK_200.csv')
    bad = pd.read_csv('./CalibrationDataRoll/ROLL_CALIBRATION_BAD_200.csv')

#this section of the code finds the minimum and maximum values of each roll category. These are used to categorise all the incoming roll data.
    perfect_min = perfect['Roll (degrees)'].min()
    perfect_max = perfect['Roll (degrees)'].max()
    ok_min = ok['Roll (degrees)'].min()
    ok_max = ok['Roll (degrees)'].max()
    bad_min = bad['Roll (degrees)'].min()
    bad_max = bad['Roll (degrees)'].max()

#This function uses the minimum and maximum values to sort the incoming data into categories. 
    def categorise_roll(roll_values_acc):

        if roll_values_acc <0: # 0 degrees denotes that the Arduino is perfectly upright. Anything below 0 classifies as leaning back.
            return "leaning_back"
        
        elif roll_values_acc < perfect_min: #The greater the roll angle, the further the Arduino is tilted forward from an upright position, showing worse posture.
            return "extra_perfect"

        elif roll_values_acc <= perfect_max:
            return "perfect"

        elif roll_values_acc <= ok_max:
            return "ok"

        elif roll_values_acc <= bad_max:
            return "bad"

        else:
            return "extra_bad"

    #Empty lists are created to store all the time and roll values for each posture category.
    perfect_time = []
    perfect_roll = []

    ok_time = []
    ok_roll = []

    bad_time = []
    bad_roll = []

    leaning_back_time = []
    leaning_back_roll = []

    extra_perfect_time = []
    extra_perfect_roll = []

    extra_bad_time = []
    extra_bad_roll = []


    #This section of the code will loop through all the recorded values generated from the accelerometer data and sort them into each previously defined category.
    for i in range(len(roll_values_acc)):
        #calling the previously defined function and appending the lists to hold the results.
        posture = categorise_roll(roll_values_acc[i])

        if posture == "leaning_back":
            leaning_back_time.append(roll_data['Time (ms)'].iloc[i]) #iloc[i] denotes the time value at the current position [i].
            leaning_back_roll.append(roll_values_acc[i]) #[i] denotes the current positon in the list

        elif posture == "extra_perfect":
            extra_perfect_time.append(roll_data['Time (ms)'].iloc[i])
            extra_perfect_roll.append(roll_values_acc[i])

        elif posture == "perfect":
            perfect_time.append(roll_data['Time (ms)'].iloc[i])
            perfect_roll.append(roll_values_acc[i])

        elif posture == "ok":
            ok_time.append(roll_data['Time (ms)'].iloc[i])
            ok_roll.append(roll_values_acc[i])

        elif posture == "bad":
            bad_time.append(roll_data['Time (ms)'].iloc[i])
            bad_roll.append(roll_values_acc[i])

        elif posture == "extra_bad":
            extra_bad_time.append(roll_data['Time (ms)'].iloc[i])
            extra_bad_roll.append(roll_values_acc[i])

    #calculate the amount of readings in each category as a percentage.
    total = len(roll_values_acc) #set the total to equal the length of the entire reading
    percentage_leaning_back = (len(leaning_back_roll) / total) * 100
    percentage_extra_perfect = (len(extra_perfect_roll) / total) * 100
    percentage_perfect = (len(perfect_roll) / total) * 100
    percentage_ok = (len(ok_roll) / total) * 100
    percentage_bad = (len(bad_roll) / total) * 100
    percentage_extra_bad = (len(extra_bad_roll) / total) * 100
    
    #plotting the data in a scatter plot to display the data.
    fig = plt.figure(figsize=(12, 6))
    ax = fig.add_subplot(111)

    ax.scatter(leaning_back_time, leaning_back_roll, c='lightblue', label='Leaning Back') #time on the X axis, roll on the Y axis. Y axis value determines the colour of the point based on posture category.
    ax.scatter(extra_perfect_time, extra_perfect_roll, c='green', label='Extra perfect')
    ax.scatter(perfect_time, perfect_roll, c='yellowgreen', label='Perfect')
    ax.scatter(ok_time, ok_roll, c='orange', label='OK')
    ax.scatter(bad_time, bad_roll, c='magenta', label='Bad')
    ax.scatter(extra_bad_time, extra_bad_roll, c='purple', label='Extra bad')

    #display the percentage of data in each posture category by adding text to the figure. 0.5,0.01 determine the placement of the message. 'f"Leaning back...etc' plots a string of text. '.1F' adds percentage value to 1 decimal point. 'ha=' is the horizontal alignment. 
    plt.figtext(0.5, -0.01,f"Leaning Back: {percentage_leaning_back:.1f}%  Extra Perfect: {percentage_extra_perfect:.1f}%  Perfect: {percentage_perfect:.1f}%  OK: {percentage_ok:.1f}%  Bad: {percentage_bad:.1f}%  Extra Bad: {percentage_extra_bad:.1f}%",ha='center', fontsize=15)
    
    #adding the axis labels and legend.
    plt.xlabel('Time (ms)',fontsize=15)
    plt.ylabel('Roll (degrees)',fontsize=15)
    plt.legend(loc='upper left',fontsize=11)
    plt.savefig(filename + '_acc_' + str(len(roll_data)) + '.png', dpi=200, bbox_inches='tight') #saving the plot to store it safely in the file for viewing.
    #plt.show() #this can be uncommented to display the plot, but will affect which data is displayed after the main code is run.
    return
