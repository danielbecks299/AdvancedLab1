void setup() {
  Serial.begin(115200);
}

void loop() {
  // Get the current time in milliseconds
  unsigned long int currentTime = millis();
  
  int sensorValue = analogRead(A0);
    
  // Prints time in milliseconds, then the sensor data
  Serial.print(currentTime); 
  Serial.print(',');
  Serial.println(sensorValue);
  delay(10);
}
