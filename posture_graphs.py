# This file makes graphs for pelvic and leg posture and also for leg movement vs sitting. 
# It uses the data in the DynamicPostureData.db database, which is created by dynamicSQL.ipynb.

#importing libraries for the SQL database
import sqlite3
import numpy as np #for maths
import pandas as pd # for tables
import matplotlib.pyplot as plt
from traitlets import This # for graphs

DATABASE_FILE = 'DynamicPostureData.db' # name of our database file


def LoadRoll(experiment_id): #loads the roll angle data from the databse for 1 recording. experiment_id is the name of the recording. 
    conn = sqlite3.connect(DATABASE_FILE) #opens database 
    cursor = conn.cursor() #cursor runs SQL commands
    cursor.execute('SELECT time_ms, roll_deg FROM roll_data WHERE experiment_id = ?;', (experiment_id,)) #get only this recording's time and roll values. ? is filled with experiment_id.
    rows = cursor.fetchall() #bring all the rows into Python
    conn.close() #close the database connection
    return pd.DataFrame(rows, columns=['Time (ms)', 'Roll (degrees)']) #turn the rows into a pandas table with column names

#This function draws the calibration graph for one body part.
#It loads the perfect, OK and bad recordings from the database, plots their roll angle over time as 3 coloured lines.And saves graph as png file.
def CalibrationGraph(perfect_id, ok_id, bad_id, body_part): #loads 3 calibration recordings from the database
    perfect = LoadRoll(perfect_id)
    ok = LoadRoll(ok_id)
    bad = LoadRoll(bad_id)

 #make an empty graph with one plot area
    fig = plt.figure(figsize=(10, 5))
    ax = fig.add_subplot(111)
    ax.plot(perfect['Time (ms)'] / 1000, perfect['Roll (degrees)'], color='green', label='Perfect')     #plot each posture as a line. Time is divided by 1000 to change milliseconds into seconds.
    ax.plot(ok['Time (ms)'] / 1000, ok['Roll (degrees)'], color='orange', label='OK')
    ax.plot(bad['Time (ms)'] / 1000, bad['Roll (degrees)'], color='red', label='Bad')
    #add axis labels and a title, e.g. 'pelvis calibration'
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Roll (degrees)')
    ax.set_title(body_part + ' calibration')
    plt.legend()
    plt.savefig(body_part + '_calibration.png', dpi=200, bbox_inches='tight')
    plt.show()

    print('Average roll - perfect:', round(perfect['Roll (degrees)'].mean(), 1),     #print the average roll angle of each posture, rounded to 1 decimal place
          ' OK:', round(ok['Roll (degrees)'].mean(), 1),
          ' bad:', round(bad['Roll (degrees)'].mean(), 1))


#This function decides which posture one angle belongs to and compares the angle to the average angle of perfect, OK and bad posture, and returns the one it is closest to.
def ClosestPosture(angle, perfect_avg, ok_avg, bad_avg):
    #it works out how far the angle is from each average. 
    distance_perfect = abs(angle - perfect_avg) #abs() makes the distance always positive.
    distance_ok = abs(angle - ok_avg)
    distance_bad = abs(angle - bad_avg)

    if distance_perfect <= distance_ok and distance_perfect <= distance_bad:     #return the posture with the smallest distance
        return 'perfect'
    elif distance_ok <= distance_bad:
        return 'ok'
    else:
        return 'bad'

#This function labels every reading of a long recording as perfect, OK or bad, and plots it.
#It uses the calibration averages as the reference, colours each reading by its posture,
def MeasurementGraph(measurement_id, perfect_id, ok_id, bad_id, body_part):
    perfect_avg = LoadRoll(perfect_id)['Roll (degrees)'].mean() #calculates the average angle of each calibration posture
    ok_avg = LoadRoll(ok_id)['Roll (degrees)'].mean()
    bad_avg = LoadRoll(bad_id)['Roll (degrees)'].mean()
    measurement = LoadRoll(measurement_id)

    postures = []     #goes through every angles and labels it with the closest posture
    for angle in measurement['Roll (degrees)']:
        postures.append(ClosestPosture(angle, perfect_avg, ok_avg, bad_avg))
    measurement['Posture'] = postures

    fig = plt.figure(figsize=(10, 5)) #makes an empty graph
    ax = fig.add_subplot(111)
    #plot the readings of each posture as dots in its own colour. Time is changed from milliseconds to minutes.
    for posture, colour in [('perfect', 'green'), ('ok', 'orange'), ('bad', 'red')]:
        points = measurement[measurement['Posture'] == posture] #keep only the readings with this posture
        ax.scatter(points['Time (ms)'] / 1000 / 60, points['Roll (degrees)'], color=colour, s=10, label=posture)
        #add labels, title and legend, then save. 
    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Roll (degrees)')
    ax.set_title(body_part + ' measurement')
    plt.legend()
    plt.savefig(body_part + '_measurement.png', dpi=200, bbox_inches='tight')
    plt.show()
    #print the % of time spent in each posture
    for posture in ['perfect', 'ok', 'bad']:
        percent = postures.count(posture) / len(postures) * 100
        print(posture, round(percent, 1), '% of the time')

# Gets the gyroscope data for one recording from the database and gives back a table with time, gyrX, gyrY and gyrZ.
def LoadGyro(experiment_id):
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT time_ms, gyrX, gyrY, gyrZ FROM gyroscope_data WHERE experiment_id = ?;', (experiment_id,)) #get the data for this recording only
    rows = cursor.fetchall()
    conn.close()
    return pd.DataFrame(rows, columns=['Time (ms)', 'gyrX', 'gyrY', 'gyrZ'])


#It finds how fast the leg is moving and joins X, Y and Z into one number using Pythagoras, then divides by 16.4 to get degrees per second.
def TotalSpeed(gyro):
    return np.sqrt(gyro['gyrX']**2 + gyro['gyrY']**2 + gyro['gyrZ']**2) / 16.4 #formula for total speed.


#It hows the leg speed over time for perfect, OK and bad sitting, as 3 lines and prints how much of the time the leg was moving.
def MovementGraph(perfect_id, ok_id, bad_id, body_part, moving_limit=10):
    fig = plt.figure(figsize=(10, 5))
    ax = fig.add_subplot(111)

    for name, experiment_id, colour in [('Perfect', perfect_id, 'green'), ('OK', ok_id, 'orange'), ('Bad', bad_id, 'red')]:
        gyro = LoadGyro(experiment_id)
        speed = TotalSpeed(gyro)
        ax.plot(gyro['Time (ms)'] / 1000, speed, color=colour, label=name) #/1000 changes ms to seconds
        percent_moving = (speed > moving_limit).sum() / len(speed) * 100 #% of time faster than the limit
        print(name, 'moving', round(percent_moving, 1), '% of the time')

    ax.axhline(moving_limit, color='grey', linestyle='--', label='Moving limit') #dashed line at 10 degrees per second
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Total rotation speed (degrees/s)')
    ax.set_title(body_part + ' movement calibration')
    plt.legend()
    plt.savefig(body_part + '_movement.png', dpi=200, bbox_inches='tight')
    plt.show()


#Makes a bar chart of how much of the time the leg was moving in perfect, OK and bad sitting.
def MovementBarChart(perfect_id, ok_id, bad_id, body_part, moving_limit=10):
    names = ['Perfect', 'OK', 'Bad']
    colours = ['green', 'orange', 'red']
    percents = []

    #find the % of time moving for each sitting position
    for experiment_id in [perfect_id, ok_id, bad_id]:
        speed = TotalSpeed(LoadGyro(experiment_id))
        percent_moving = (speed > moving_limit).sum() / len(speed) * 100
        percents.append(percent_moving)

    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111)
    ax.bar(names, percents, color=colours)

    #writes the % on top of each bar
    for i in range(len(percents)):
        ax.text(i, percents[i] + 2, str(round(percents[i], 1)) + '%', ha='center', fontsize=16, fontweight='bold')

    ax.set_ylim(0, 100) #y axis from 0 to 100%
    ax.set_xlabel('Sitting posture', fontsize=14)
    ax.set_ylabel('Time leg was moving (%)', fontsize=14)
    ax.set_title(body_part + ': how much the leg moved in each posture', fontsize=16)
    ax.tick_params(labelsize=14)
    plt.savefig(body_part + '_movement_bar.png', dpi=200, bbox_inches='tight')
    plt.show()


#Compares leg speed while walking and while sitting, over 30 minutes (1800 seconds).
#It reads 2 CSV files, finds the speed for each, draws both as lines and prints the average speeds.
def LegMovementVsSitting(movement_file, sitting_file):
    movement = pd.read_csv(movement_file)
    sitting = pd.read_csv(sitting_file)

    #finds the speed using Pythagoras, the same way as TotalSpeed. 
    movement_speed = np.sqrt(movement['gyrX']**2 + movement['gyrY']**2 + movement['gyrZ']**2) / 16.4
    sitting_speed = np.sqrt(sitting['gyrX']**2 + sitting['gyrY']**2 + sitting['gyrZ']**2) / 16.4

    fig = plt.figure(figsize=(10, 5))
    ax = fig.add_subplot(111)
    ax.plot(movement['Time (ms)'] / 1000 / 60, movement_speed, color='red', linewidth=1, label='Movement') #/1000/60 changes ms to minutes
    ax.plot(sitting['Time (ms)'] / 1000 / 60, sitting_speed, color='blue', linewidth=1, label='Sitting')

    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Leg rotation speed (degrees/s)')
    ax.set_title('Leg movement vs sitting')
    plt.legend()
    plt.savefig('leg_movement_vs_sitting.png', dpi=200, bbox_inches='tight')
    plt.show()

    print('Movement average:', round(movement_speed.mean(), 1), 'degrees/s')
    print('Sitting average:', round(sitting_speed.mean(), 1), 'degrees/s')


#This part only runs when this file is run directly (python3 posture_graphs.py).
#It does not run when another file imports these functions.
if __name__ == '__main__':
    CalibrationGraph('Perfect_pelvic_position', 'OK_pelvic_position', 'BAD_pelvic_position', 'pelvis')
    MeasurementGraph('Measurement_pelvic_sitting', 'Perfect_pelvic_position', 'OK_pelvic_position', 'BAD_pelvic_position', 'pelvis')
    MovementGraph('perfect_leg', 'OK_leg', 'BAD_leg', 'leg')
    LegMovementVsSitting('CalibrationDataRoll/leg_knee_movement_2026-12-03_21-20.csv',
                         'CalibrationDataRoll/leg_knee_sitting_2026-12-03_21-57.csv')
    MovementBarChart('perfect_leg', 'OK_leg', 'BAD_leg', 'leg')

    