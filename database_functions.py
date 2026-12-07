#This is for SQL Database, it saves it all.

import sqlite3
import pandas as pd

DATABASE_FILE = 'DynamicPosture.db'

TABLE_COLUMNS = {'accelerometer_data': ['Time (ms)', 'accX', 'accY', 'accZ'],
                 'gyroscope_data': ['Time (ms)', 'gyrX', 'gyrY', 'gyrZ'],
                 'roll_data': ['Time (ms)', 'Roll (degrees)']}


def CreateDatabase():
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()

    cursor.execute('CREATE TABLE IF NOT EXISTS metadata (experiment_id TEXT, body_part TEXT, '
                   'posture TEXT, n_readings INTEGER);')
    cursor.execute('CREATE TABLE IF NOT EXISTS accelerometer_data (experiment_id TEXT, time_ms REAL, '
                   'accX REAL, accY REAL, accZ REAL);')
    cursor.execute('CREATE TABLE IF NOT EXISTS gyroscope_data (experiment_id TEXT, time_ms REAL, '
                   'gyrX REAL, gyrY REAL, gyrZ REAL);')
    cursor.execute('CREATE TABLE IF NOT EXISTS roll_data (experiment_id TEXT, time_ms REAL, roll_deg REAL);')

    conn.commit()
    conn.close()


def AddMetadata(experiment_id, body_part, posture, n_readings):
    CreateDatabase()
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()

    cursor.execute('SELECT experiment_id FROM metadata WHERE experiment_id = ?;', (experiment_id,))
    if len(cursor.fetchall()) == 0:
        cursor.execute('INSERT INTO metadata (experiment_id, body_part, posture, n_readings) VALUES (?, ?, ?, ?);',
                       (experiment_id, body_part, posture, n_readings))
        conn.commit()
        print('Metadata saved for', experiment_id)
    else:
        print('Metadata for', experiment_id, 'is already in the database')

    conn.close()


def AddCSV(experiment_id, file_path, table):
    CreateDatabase()
    data = pd.read_csv(file_path)
    columns = TABLE_COLUMNS[table]

    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()

    cursor.execute('SELECT experiment_id FROM ' + table + ' WHERE experiment_id = ? LIMIT 1;', (experiment_id,))
    if len(cursor.fetchall()) == 0:
        placeholders = ', '.join(['?'] * (len(columns) + 1))

        for index, row in data.iterrows():
            values = [experiment_id] + [row[c] for c in columns]
            cursor.execute('INSERT INTO ' + table + ' VALUES (' + placeholders + ');', values)

        conn.commit()
        print('Saved', len(data), 'rows of', file_path, 'into', table)
    else:
        print(experiment_id, 'is already in', table)

    conn.close()


def SaveToDatabase(filename, collection_duration, body_part, posture, folder='data_recorded/'):
    acc_file = folder + filename + '_acc_' + str(collection_duration) + '.csv'
    gyr_file = folder + filename + '_gyr_' + str(collection_duration) + '.csv'
    roll_file = folder + 'ROLL_' + filename + '_acc_' + str(collection_duration) + '.csv'

    AddMetadata(filename, body_part, posture, collection_duration)
    AddCSV(filename, acc_file, 'accelerometer_data')
    AddCSV(filename, gyr_file, 'gyroscope_data')
    AddCSV(filename, roll_file, 'roll_data')


def ShowDatabase():
    conn = sqlite3.connect(DATABASE_FILE)

    metadata = pd.read_sql_query('SELECT * FROM metadata;', conn)
    print(metadata)

    for table in ['accelerometer_data', 'gyroscope_data', 'roll_data']:
        counts = pd.read_sql_query('SELECT experiment_id, COUNT(*) AS readings FROM ' + table +
                                   ' GROUP BY experiment_id;', conn)
        print(table)
        print(counts)

    conn.close()


if __name__ == '__main__':

    folder = 'CalibrationDataRoll/'
    old_recordings = [
        ('CALIBRATION_PERFECT_200', 'neck', 'perfect', 200, 'CALIBRATION_PERFECT_200.csv', None, 'ROLL_CALIBRATION_PERFECT_200.csv'),
        ('CALIBRATION_OK_200', 'neck', 'ok', 200, 'CALIBRATION_OK_200.csv', None, 'ROLL_CALIBRATION_OK_200.csv'),
        ('CALIBRATION_BAD_200', 'neck', 'bad', 200, 'CALIBRATION_BAD_200.csv', None, 'ROLL_CALIBRATION_BAD_200.csv'),
        ('MEASUREMENT_1_1800', 'neck', 'measurement', 1800, 'MEASUREMENT_1_1800.csv', None, 'ROLL_MEASUREMENT_1_1800.csv'),
        ('leg_knee_movement_2026-12-03_21-20', 'leg', 'movement', 1800, None, 'leg_knee_movement_2026-12-03_21-20.csv', None),
        ('leg_knee_sitting_2026-12-03_21-57', 'leg', 'sitting', 1800, None, 'leg_knee_sitting_2026-12-03_21-57.csv', None),
        ('test_7_legmovement', 'leg', 'movement', 1800, None, 'test_7_legmovement_gyr_1800.csv', None),
    ]
    for experiment_id, body_part, posture, n_readings, acc_file, gyr_file, roll_file in old_recordings:
        AddMetadata(experiment_id, body_part, posture, n_readings)
        if acc_file is not None:
            AddCSV(experiment_id, folder + acc_file, 'accelerometer_data')
        if gyr_file is not None:
            AddCSV(experiment_id, folder + gyr_file, 'gyroscope_data')
        if roll_file is not None:
            AddCSV(experiment_id, folder + roll_file, 'roll_data')

    new_recordings = [
        ('perfect_leg',                200,  'leg',    'perfect'),
        ('OK_leg',                     200,  'leg',    'ok'),
        ('BAD_leg',                    200,  'leg',    'bad'),
        ('Perfect_pelvic_position',    200,  'pelvis', 'perfect'),
        ('OK_pelvic_position',         200,  'pelvis', 'ok'),
        ('BAD_pelvic_position',        200,  'pelvis', 'bad'),
        ('Measurement_pelvic_sitting', 1800, 'pelvis', 'measurement'),
    ]
    for filename, collection_duration, body_part, posture in new_recordings:
        SaveToDatabase(filename, collection_duration, body_part, posture)

    ShowDatabase()

