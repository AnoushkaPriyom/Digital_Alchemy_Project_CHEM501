//Including all the necessary libraries.
#include "ArduinoMqttClient.h" //enables wireless connection.
#include "Arduino.h" //provides standard arduino functions.
#include "Arduino_BHY2Host.h" //enables communication with sensor systems.
#include "WiFiNINA.h" //enables wifi connection.
#include "arduino_secrets.h" //includes private wifi information.

//set up the sensors.
SensorXYZ accelerometer(SENSOR_ID_ACC);
SensorXYZ gyroscope(SENSOR_ID_GYRO);

//wifi information must be stored in the Secret tab/arduino_secrets.h
char ssid[] = SECRET_SSID; // your network SSID (name)
char pass[] = SECRET_PASS; // your network password (use for WPA, or use as key for WEP)

//wifi client object is created and MQTT client objects are created. (MQTT is used for machine-to-machine) communication.
WiFiClient wifiClient;
MqttClient mqttClient(wifiClient);

//setting up the MQTT broker (routes messages between the devices)
const char broker[] = SECRET_SERVER;
int port = 1883; //standard unencrypted MQTT.

//define all topics that will be used for communication.
const char dataTopic[] = "Accelerometer_readings"; //send accelerometer data to python
const char startTopic[] = "Readings_start"; //receive the 'start' command from python.
const char stopTopic[] = "Readings_stop"; //receives the 'end commands from python.
const char dataTopic2[] = "Gyroscope_readings"; //send gyrocsope data to python.



//setting up the variables
const unsigned long interval = 1000; // will take 1 reading per second (1000milliseconds)

unsigned long requestedReadings = 0; //set up for number of readings to be taken.
unsigned long readingsRead = 0; //set up for number of readings that have been taken.
unsigned long previousMillis = 0; // and up and store the time at which the previous reading was taken.
unsigned long startTime = 0; //set up and store the time at which data collection started.

//indicate if data collection should be running.
bool collectionActive = false; //bool=Boolean data type, can be set to true or false. Data collection will no occur if it is set to false.


//receive commands from Python - e.g. - the number of required readings will be sent from python, which tells the arduino start to run that many readings.
void onMqttMessage(int messageSize) {

  String receivedTopic = mqttClient.messageTopic(); //receives the topic from the incoming MQTT message. (e.g. - startTopic)
  String command = ""; //empty command sting where incoming messages will be stored.

  while (mqttClient.available()) { //checks if data is available for reading as long as data is available.
    command += (char)mqttClient.read(); //reads the incoming message (e.g. -number of readings to be taken)
  }

//start data collection
if (receivedTopic == startTopic) { //if the message reveived was the startTopic, readinsg will be taken.

    requestedReadings = command.toInt(); //convert the string to an integer value.

    if (requestedReadings > 0) {
        //if the number of readings is greater than 0, reset the startingvalue (readingsRead) to 0.
        readingsRead = 0;

        startTime = millis();
        //record the time at which data collection started.
        previousMillis = startTime - interval;

        collectionActive = true; //bool collectionActiv has been set to true, so now data can start being collected.

        Serial.println("Starting data collection"); //this can be used to monitor progess. can be commented out.
    }
}

  // stop data collection once the stopTopic has been received and set bool connectionActive back to flase to stop data collection.
  if (receivedTopic == stopTopic) {

    collectionActive = false;

    Serial.println("Data collection stopped."); //used to monitor progress. can be commented out.
  }
}

//set up the functions and tell the sensors to prepare for data collection.
void setup() {
  Serial.begin(115200);
  BHY2Host.begin();
  accelerometer.begin();
  gyroscope.begin();

  // Connect to WiFi
  Serial.print("Attempting to connect to WPA SSID: "); //any printed lines can be commented out, but they help track whats happening.
  Serial.println(ssid);

  while (WiFi.begin(ssid, pass) != WL_CONNECTED) { //connects to the wifi specified in ardiono_secrets.h.
    Serial.print("."); //helps to keep track whats happening, like a loading screen.
    delay(5000);
  }

  Serial.println("You're connected to the network"); //can be commented out. Used for tracking progress.

  //Connecting to MQTT
  Serial.print("Attempting to connect to the MQTT broker:: ");
  Serial.println(broker); //displays the broker

  if (!mqttClient.connect(broker, port)) { //if the mqttClient does not connect to the broker server address and the port number, the error message will print.

    Serial.print("MQTT connection failed! Error code = ");
    Serial.println(mqttClient.connectError());

    while (1); //while true (1), the loop will loop forever.
  }

  Serial.println("You're Connected to MQTT broker!"); //keeps track of progress, can be commented out.

  //set up MQTT message callback
  mqttClient.onMessage(onMqttMessage); //tells MQTT client to run the function stated in lines 45-52.

  // subscribe to Python commands, i.e. receive the messages to startReading and stopReading.
  mqttClient.subscribe(startTopic);
  mqttClient.subscribe(stopTopic);

  Serial.println("Waiting for Python to start collection"); //can be commented out, keeps track of progress.
}



void loop() {

    //update sensor and MQTT, updating measurements and check for incoming MQTT messages.
    BHY2Host.update();
    mqttClient.poll();

    if (!collectionActive) { //check if data collection is active, if its not then exit the loop.
        return;
    }

    unsigned long currentMillis = millis(); //store the time

    // Take a reading every second
    if (currentMillis - previousMillis >= interval) { //check if one second has passed since the last reading.

        previousMillis = currentMillis; //update the time

        //read the accelerometer
        float accX = accelerometer.x();
        float accY = accelerometer.y();
        float accZ = accelerometer.z();

        //read the gyroscope
        float gyrX = gyroscope.x();
        float gyrY = gyroscope.y();
        float gyrZ = gyroscope.z();

        //collect the timestamp of the measurement
        unsigned long timeValue = currentMillis - startTime;

        //send the accelerometer data to python.
        mqttClient.beginMessage(dataTopic);

        mqttClient.print(timeValue);
        mqttClient.print(',');
        mqttClient.print(accX);
        mqttClient.print(',');
        mqttClient.print(accY);
        mqttClient.print(',');
        mqttClient.print(accZ);

        mqttClient.endMessage();

        //send the gyroscope data to python
        mqttClient.beginMessage(dataTopic2);

        mqttClient.print(timeValue);
        mqttClient.print(',');
        mqttClient.print(gyrX);
        mqttClient.print(',');
        mqttClient.print(gyrY);
        mqttClient.print(',');
        mqttClient.print(gyrZ);

        mqttClient.endMessage();

        //increase the readingsRead counter by 1 each time.
        readingsRead++;

        //Lines 187-190 can be used to keep track of what readings are being taken.

        //  Serial.print('Reading ');
        //  Serial.print(readingsRead);
        //  Serial.print(' of ');
        //  Serial.println(requestedReadings);

        //stop reading only after all requested readings have been sent
        if (readingsRead >= requestedReadings) {

            collectionActive = false; //setting bool collectionActive back to false to stop collection.

            Serial.println('Collection completed.'); //Helps keep track of when all readings have been collected, can be commented out.
        }
    }
}
