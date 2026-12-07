#Saves the collected data and metadata in an SQLite database (method from Workshop 4).
#All tables are linked by experiment_id (the recording's filename).

import sqlite3
import pandas as pd

DATABASE_FILE = 'DynamicPosture.db'

#Which columns each data table takes from a csv file, in the same order as the table's columns.
TABLE_COLUMNS = {'accelerometer_data': ['Time (ms)', 'accX', 'accY', 'accZ'],
                 'gyroscope_data': ['Time (ms)', 'gyrX', 'gyrY', 'gyrZ'],
                 'roll_data': ['Time (ms)', 'Roll (degrees)']}


def CreateDatabase():
    #Open the database (it is created if it doesn't exist) and get a cursor to send SQL.
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()     #the cursor sends SQL commands and brings back the answers

    #Makes the 4 tables, only if they are not already there.
    cursor.execute('CREATE TABLE IF NOT EXISTS metadata (experiment_id TEXT, body_part TEXT, '
                   'posture TEXT, n_readings INTEGER);')
    cursor.execute('CREATE TABLE IF NOT EXISTS accelerometer_data (experiment_id TEXT, time_ms REAL, '
                   'accX REAL, accY REAL, accZ REAL);')
    cursor.execute('CREATE TABLE IF NOT EXISTS gyroscope_data (experiment_id TEXT, time_ms REAL, '
                   'gyrX REAL, gyrY REAL, gyrZ REAL);')
    cursor.execute('CREATE TABLE IF NOT EXISTS roll_data (experiment_id TEXT, time_ms REAL, roll_deg REAL);')

    #Save the changes and close.
    conn.commit()
    conn.close()


def AddMetadata(experiment_id, body_part, posture, n_readings, notes=''):
    #Adds one row to the metadata table, unless this experiment_id is already there.
    CreateDatabase()     #make sure the tables exist first
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()

    #1. Check: is this recording already in the metadata table?
    cursor.execute('SELECT experiment_id FROM metadata WHERE experiment_id = ?;', (experiment_id,))
    if len(cursor.fetchall()) == 0:
        #2. Not there yet - add one row. 5 named columns, 5 blanks, 5 values, all in the same order.
        cursor.execute('INSERT INTO metadata (experiment_id, body_part, posture, n_readings) VALUES (?, ?, ?, ?);',
                       (experiment_id, body_part, posture, n_readings))
        conn.commit()
        print('Metadata saved for', experiment_id)
    else:
        #3. Already there - don't save it twice.
        print('Metadata for', experiment_id, 'is already in the database')

    conn.close()


def AddCSV(experiment_id, file_path, table):
    #Saves the columns one table needs from one csv file, unless already saved.
    CreateDatabase()     #make sure the tables exist first
    data = pd.read_csv(file_path)          #open the csv file
    columns = TABLE_COLUMNS[table]         #look up which columns this table needs

    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()

    #1. Check: is this recording already in this table?
    cursor.execute('SELECT experiment_id FROM ' + table + ' WHERE experiment_id = ? LIMIT 1;', (experiment_id,))
    if len(cursor.fetchall()) == 0:
        #2. Make the right number of ? blanks: one per column, plus one for experiment_id
        placeholders = ', '.join(['?'] * (len(columns) + 1))

        #3. Save every row of the csv, one at a time
        for index, row in data.iterrows():
            values = [experiment_id] + [row[c] for c in columns]
            cursor.execute('INSERT INTO ' + table + ' VALUES (' + placeholders + ');', values)

        conn.commit()
        print('Saved', len(data), 'rows of', file_path, 'into', table)
    else:
        print(experiment_id, 'is already in', table)

    conn.close()


def SaveToDatabase(filename, collection_duration, body_part, posture, folder='data_recorded/'):
    #Saves one whole recording made by DynamicPostureMonitor.py: its metadata and its 3 csv files.

    #1. Build the 3 file names, the same way the group code names them
    acc_file = folder + filename + '_acc_' + str(collection_duration) + '.csv'
    gyr_file = folder + filename + '_gyr_' + str(collection_duration) + '.csv'
    roll_file = folder + 'ROLL_' + filename + '_acc_' + str(collection_duration) + '.csv'

    #2. Save the label (metadata) and the 3 data files, using the functions above
    AddMetadata(filename, body_part, posture, collection_duration)
    AddCSV(filename, acc_file, 'accelerometer_data')
    AddCSV(filename, gyr_file, 'gyroscope_data')
    AddCSV(filename, roll_file, 'roll_data')


def ShowDatabase():
    #Prints every recording in the database and how many readings each has.
    conn = sqlite3.connect(DATABASE_FILE)

    #1. The metadata table - one row per recording
    metadata = pd.read_sql_query('SELECT * FROM metadata;', conn)
    print(metadata)

    #2. How many readings each recording has in each data table
    for table in ['accelerometer_data', 'gyroscope_data', 'roll_data']:
        counts = pd.read_sql_query('SELECT experiment_id, COUNT(*) AS readings FROM ' + table +
                                   ' GROUP BY experiment_id;', conn)
        print(table)
        print(counts)

    conn.close()


#---- Running this file directly builds the whole database from the csv files ----
if __name__ == '__main__':

    #PART A: older recordings in CalibrationDataRoll/ (each with its own file layout)
    folder = 'CalibrationDataRoll/'
    #(experiment_id, body_part, posture, n_readings, acc_file, gyr_file, roll_file) - None = no file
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

    #PART B: new recordings in data_recorded/
    #(filename, collection_duration, body_part, posture)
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
    