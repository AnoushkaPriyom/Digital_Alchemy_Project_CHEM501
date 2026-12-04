
def DynamicPostureDataCollection(filename, collection_duration):

    import numpy as np
    import pandas as pd
    import paho.mqtt.client as mqtt

    #Column headings
    column_titlesAcc = ['Time (ms)', 'accX', 'accY', 'accZ']
    column_titlesGyr = ['Time (ms)', 'gyrX', 'gyrY', 'gyrZ']

    #Number of readings (1 reading per second)
    n_readings = collection_duration

    #Create data tables to store and display the readings
    data_tableAcc = np.zeros((n_readings, len(column_titlesAcc)))
    data_tableGyr = np.zeros((n_readings, len(column_titlesGyr)))

    #Set the counters to zero, this is the beginning value.
    reading_countAcc = 0
    reading_countGyr = 0
    subscriptions_ready = False #subscriptions_ready will be false until the mqtt cliet has connected and subscribed to the topics to begin data collection.


    #Create MQTT client
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)


    #Connect to MQTT broker using the server address (Provided by Joe) and the port number.
    client.connect("pf-c0uudk9ksjw7kkm9chm5.cedalo.cloud", 1883)


    #Subscribe to topics when connected 
    def on_connect(client, userdata, flags, reason_code, properties): #creating a function using def.
        #print('Connected to MQTT broker') #this can be used to check if a connection was made to the broker.
        #some aspects of the function such as userdata, flags, reason_code and properties are not used in the code, but are required to be included in the function for it to work properly.
        client.subscribe('Accelerometer_readings') #subscribing to the topics that were defined in the Arduino code. 
        client.subscribe('Gyroscope_readings')


    #Confirm subscriptions
    def on_subscribe(client, userdata, mid, reason_code_list, properties): #creating another function using def.
        nonlocal subscriptions_ready #nonlocal means that this variable can only be used in this section of the code.
        subscriptions_ready = True #this marks that a connection has been made and subscribed to, and that the collection of data can start.
        #client, userdata, mid, reason_code_list are required for the funtion to be set up but are not used in the code.

    #Receive accelerometer readings
    def on_message(client, userdata, message):
        #client and usedata are not used in the code but are required for the function to be set up.
        nonlocal reading_countAcc, reading_countGyr #nonlocal means that these variables can only be used in this section of the code.
        #reading_coundAcc and reading_countGyr are used to count the number of readings received from the accelerometer and gyroscope respectively.

        data = message.payload.decode() #Reading the data message collected from the Arduino and decoding it into a string.

        #Split message at each comma
        data = np.fromstring(data, sep=',') #This takes the data string and splits it whenever there is a comma. Numpy is used to convert the data into numbers.

        
        if message.topic == 'Accelerometer_readings': #creating a data table for the accelerometer readings.
            if len(data) == len(column_titlesAcc) and reading_countAcc < n_readings:

                data_tableAcc[reading_countAcc, :] = data #form data table from the first to last reading.

                reading_countAcc += 1 #this keeps track of the number of readings that were received from the accelerometer. 

                print('Accelerometer reading', reading_countAcc, 'received:', data) #This helps to keep track of whats happening with the readings. Can be commented out.

        
        elif message.topic == 'Gyroscope_readings': #elif is used to separate out the gyroscope readings from accelerometer readings.
            if len(data) == len(column_titlesGyr) and reading_countGyr < n_readings: #Another data table is created.

                data_tableGyr[reading_countGyr, :] = data 

                reading_countGyr += 1 #Another reading counter is created to keep track of the number of readings received from the gyroscope.

                print('Gyroscope reading', reading_countGyr, 'received:', data) #This is again used to keep track of readings. Can be commented out.




    #the client needs to run the functions that were defined earlier. MQTT connects, subscribes and receives messages.
    client.on_connect = on_connect
    client.on_subscribe = on_subscribe
    client.on_message = on_message


    #This loop will keep running until the subscriptions_ready is set to 'True'.
    while not subscriptions_ready:
        client.loop(timeout=2.0) #A timeout is set to 2 seconds. The loop will wait for 2 seconds before checking if a subscription is available.

    print('Starting data collection:') #This is used to keep track of what's happening. Can be commented out.


    #Send START command and collection duration to Arduino
    #A message is sent to Arduino to start collecting data.
    client.publish('Readings_start', str(collection_duration))

    print('Collecting data', collection_duration, 'seconds') #can be used to montor progress. Can commend out.


    #While loop will keep collecting data until the number of readings of either sensor is equal to the required number of readings.
    while reading_countAcc < n_readings or reading_countGyr < n_readings:
        client.loop(timeout=2.0) #a timeout is used to wait for 2 seconds to check if data is available.


    #Client publishes a stop message to Arduino to stop data collection.
    client.publish('Readings_stop', 'STOP')

    #Another timeout is used to make sure the messages were sent to Arduino.
    client.loop(timeout=2.0)


    #Disconnecting from MQTT broker
    client.disconnect()


    #Putting the data into tables using pandas.
    acc_data = pd.DataFrame(data_tableAcc[:reading_countAcc, :], columns=column_titlesAcc)
    gyr_data = pd.DataFrame(data_tableGyr[:reading_countGyr, :], columns=column_titlesGyr)
    # Display the accelerometer data table
    gyr_data

    print(gyr_data.head())
    
    acc_data.to_csv(filename +'_acc_' + str(len(acc_data)) + '.csv') #used this to record the calibration readings
    gyr_data.to_csv(filename +'_gyr_' + str(len(gyr_data)) + '.csv') 
    return acc_data, gyr_data
