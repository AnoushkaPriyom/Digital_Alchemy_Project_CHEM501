# This file makes graphs for pelvic and leg posture and also for leg movement vs sitting. 
# It uses the data in the DynamicPostureData.db database, which is created by DynamicPostureMonitor.py.

import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATABASE_FILE = 'DynamicPostureData.db'


def LoadRoll(experiment_id):
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT time_ms, roll_deg FROM roll_data WHERE experiment_id = ?;', (experiment_id,))
    rows = cursor.fetchall()
    conn.close()
    return pd.DataFrame(rows, columns=['Time (ms)', 'Roll (degrees)'])


def CalibrationGraph(perfect_id, ok_id, bad_id, body_part):
    perfect = LoadRoll(perfect_id)
    ok = LoadRoll(ok_id)
    bad = LoadRoll(bad_id)

    fig = plt.figure(figsize=(10, 5))
    ax = fig.add_subplot(111)
    ax.plot(perfect['Time (ms)'] / 1000, perfect['Roll (degrees)'], color='green', label='Perfect')
    ax.plot(ok['Time (ms)'] / 1000, ok['Roll (degrees)'], color='orange', label='OK')
    ax.plot(bad['Time (ms)'] / 1000, bad['Roll (degrees)'], color='red', label='Bad')

    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Roll (degrees)')
    ax.set_title(body_part + ' calibration')
    plt.legend()
    plt.savefig(body_part + '_calibration.png', dpi=200, bbox_inches='tight')
    plt.show()

    print('Average roll - perfect:', round(perfect['Roll (degrees)'].mean(), 1),
          ' OK:', round(ok['Roll (degrees)'].mean(), 1),
          ' bad:', round(bad['Roll (degrees)'].mean(), 1))


def ClosestPosture(angle, perfect_avg, ok_avg, bad_avg):
    distance_perfect = abs(angle - perfect_avg)
    distance_ok = abs(angle - ok_avg)
    distance_bad = abs(angle - bad_avg)

    if distance_perfect <= distance_ok and distance_perfect <= distance_bad:
        return 'perfect'
    elif distance_ok <= distance_bad:
        return 'ok'
    else:
        return 'bad'


def MeasurementGraph(measurement_id, perfect_id, ok_id, bad_id, body_part):
    perfect_avg = LoadRoll(perfect_id)['Roll (degrees)'].mean()
    ok_avg = LoadRoll(ok_id)['Roll (degrees)'].mean()
    bad_avg = LoadRoll(bad_id)['Roll (degrees)'].mean()
    measurement = LoadRoll(measurement_id)

    postures = []
    for angle in measurement['Roll (degrees)']:
        postures.append(ClosestPosture(angle, perfect_avg, ok_avg, bad_avg))
    measurement['Posture'] = postures

    fig = plt.figure(figsize=(10, 5))
    ax = fig.add_subplot(111)
    for posture, colour in [('perfect', 'green'), ('ok', 'orange'), ('bad', 'red')]:
        points = measurement[measurement['Posture'] == posture]
        ax.scatter(points['Time (ms)'] / 1000 / 60, points['Roll (degrees)'], color=colour, s=10, label=posture)

    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Roll (degrees)')
    ax.set_title(body_part + ' measurement')
    plt.legend()
    plt.savefig(body_part + '_measurement.png', dpi=200, bbox_inches='tight')
    plt.show()

    for posture in ['perfect', 'ok', 'bad']:
        percent = postures.count(posture) / len(postures) * 100
        print(posture, round(percent, 1), '% of the time')


def LoadGyro(experiment_id):
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT time_ms, gyrX, gyrY, gyrZ FROM gyroscope_data WHERE experiment_id = ?;', (experiment_id,))
    rows = cursor.fetchall()
    conn.close()
    return pd.DataFrame(rows, columns=['Time (ms)', 'gyrX', 'gyrY', 'gyrZ'])


def TotalSpeed(gyro):
    return np.sqrt(gyro['gyrX']**2 + gyro['gyrY']**2 + gyro['gyrZ']**2) / 16.4


def MovementGraph(perfect_id, ok_id, bad_id, body_part, moving_limit=10):
    fig = plt.figure(figsize=(10, 5))
    ax = fig.add_subplot(111)

    for name, experiment_id, colour in [('Perfect', perfect_id, 'green'), ('OK', ok_id, 'orange'), ('Bad', bad_id, 'red')]:
        gyro = LoadGyro(experiment_id)
        speed = TotalSpeed(gyro)
        ax.plot(gyro['Time (ms)'] / 1000, speed, color=colour, label=name)
        percent_moving = (speed > moving_limit).sum() / len(speed) * 100
        print(name, 'moving', round(percent_moving, 1), '% of the time')

    ax.axhline(moving_limit, color='grey', linestyle='--', label='Moving limit')
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Total rotation speed (degrees/s)')
    ax.set_title(body_part + ' movement calibration')
    plt.legend()
    plt.savefig(body_part + '_movement.png', dpi=200, bbox_inches='tight')
    plt.show()


def MovementBarChart(perfect_id, ok_id, bad_id, body_part, moving_limit=10):
    names = ['Perfect', 'OK', 'Bad']
    colours = ['green', 'orange', 'red']
    percents = []

    for experiment_id in [perfect_id, ok_id, bad_id]:
        speed = TotalSpeed(LoadGyro(experiment_id))
        percent_moving = (speed > moving_limit).sum() / len(speed) * 100
        percents.append(percent_moving)

    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111)
    ax.bar(names, percents, color=colours)

    for i in range(len(percents)):
        ax.text(i, percents[i] + 2, str(round(percents[i], 1)) + '%', ha='center', fontsize=16, fontweight='bold')

    ax.set_ylim(0, 100)
    ax.set_xlabel('Sitting posture', fontsize=14)
    ax.set_ylabel('Time leg was moving (%)', fontsize=14)
    ax.set_title(body_part + ': how much the leg moved in each posture', fontsize=16)
    ax.tick_params(labelsize=14)
    plt.savefig(body_part + '_movement_bar.png', dpi=200, bbox_inches='tight')
    plt.show()


def LegMovementVsSitting(movement_file, sitting_file):
    movement = pd.read_csv(movement_file)
    sitting = pd.read_csv(sitting_file)

    movement_speed = np.sqrt(movement['gyrX']**2 + movement['gyrY']**2 + movement['gyrZ']**2) / 16.4
    sitting_speed = np.sqrt(sitting['gyrX']**2 + sitting['gyrY']**2 + sitting['gyrZ']**2) / 16.4

    fig = plt.figure(figsize=(10, 5))
    ax = fig.add_subplot(111)
    ax.plot(movement['Time (ms)'] / 1000 / 60, movement_speed, color='red', linewidth=1, label='Movement')
    ax.plot(sitting['Time (ms)'] / 1000 / 60, sitting_speed, color='blue', linewidth=1, label='Sitting')

    ax.set_xlabel('Time (minutes)')
    ax.set_ylabel('Leg rotation speed (degrees/s)')
    ax.set_title('Leg movement vs sitting')
    plt.legend()
    plt.savefig('leg_movement_vs_sitting.png', dpi=200, bbox_inches='tight')
    plt.show()

    print('Movement average:', round(movement_speed.mean(), 1), 'degrees/s')
    print('Sitting average:', round(sitting_speed.mean(), 1), 'degrees/s')


if __name__ == '__main__':
    CalibrationGraph('Perfect_pelvic_position', 'OK_pelvic_position', 'BAD_pelvic_position', 'pelvis')
    MeasurementGraph('Measurement_pelvic_sitting', 'Perfect_pelvic_position', 'OK_pelvic_position', 'BAD_pelvic_position', 'pelvis')
    MovementGraph('perfect_leg', 'OK_leg', 'BAD_leg', 'leg')
    LegMovementVsSitting('CalibrationDataRoll/leg_knee_movement_2026-12-03_21-20.csv',
                         'CalibrationDataRoll/leg_knee_sitting_2026-12-03_21-57.csv')
    MovementBarChart('perfect_leg', 'OK_leg', 'BAD_leg', 'leg')