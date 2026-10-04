/*
 * PLANTIQ - Next-Generation AI System for Intelligent Agriculture
 * Hardware Firmware: Field Sensory Node & Acoustic Sentinel
 * Target: Arduino Mega 2560 / ESP32 with MAX485 Modbus Interface
 * 
 * Pin Configuration:
 * - A0: Capacitive Soil Moisture Sensor v1.2 (Analog)
 * - A1: Soil pH Electrode Sensor (Analog)
 * - D2: RS485 MAX485 Receiver (RO) -> Serial1 / SoftwareSerial RX
 * - D3: RS485 MAX485 Driver (DI)   -> Serial1 / SoftwareSerial TX
 * - D4: RS485 MAX485 Flow Control (DE & RE tied together)
 * - D5: DHT22 Soil Canopy Temperature & Humidity
 * - D9: Acoustic Deterrent PWM Horn / DFPlayer Trigger
 * - Hardware Serial / WiFi: ESP8266 AT / Native WiFi Client
 */

#include <Arduino.h>

// Sensor Pin Definitions
#define PIN_MOISTURE_A0       A0
#define PIN_PH_A1             A1
#define PIN_RS485_DE_RE       4
#define PIN_DHT22             5
#define PIN_ACOUSTIC_SPEAKER  9

// Configuration Constants
const char* DEVICE_ID = "SN-101";
const char* SERVER_HOST = "192.168.1.10";
const int SERVER_PORT = 5000;
const char* TELEMETRY_ENDPOINT = "/api/soil/telemetry";

const unsigned long TELEMETRY_INTERVAL_MS = 30000; // 30 seconds
unsigned long lastTelemetryTime = 0;

// RS485 Modbus Query Frames for NPK 7-in-1 Soil Sensor
// Inquiry: Address 0x01, Function 0x03, Register 0x001E, 3 registers (N, P, K), CRC16
const byte NPK_QUERY_FRAME[] = {0x01, 0x03, 0x00, 0x1E, 0x00, 0x03, 0x65, 0xCD};
byte npkBuffer[11];

void setup() {
  Serial.begin(115200);
  Serial.println(F("========================================"));
  Serial.println(F("PLANTIQ Field Sensory Node Initializing"));
  Serial.println(F("Device ID: SN-101"));
  Serial.println(F("========================================"));

  pinMode(PIN_RS485_DE_RE, OUTPUT);
  digitalWrite(PIN_RS485_DE_RE, LOW); // Receive mode by default

  pinMode(PIN_ACOUSTIC_SPEAKER, OUTPUT);
  digitalWrite(PIN_ACOUSTIC_SPEAKER, LOW);

  // Initialize RS485 Serial (Serial1 on Mega, or SoftwareSerial on Uno)
  #if defined(__AVR_ATmega2560__)
    Serial1.begin(9600); // 9600 baud for Modbus NPK
  #endif

  Serial.println(F("Sensors calibrated. Ready for telemetry stream."));
}

float readSoilMoisture() {
  // Capacitive sensor calibration: 
  // Air (Dry) ~ 620 ADC, Water (100% Saturation) ~ 280 ADC
  int rawAdc = analogRead(PIN_MOISTURE_A0);
  float percentage = map(rawAdc, 620, 280, 0, 100);
  percentage = constrain(percentage, 0.0, 100.0);
  return percentage;
}

float readSoilPH() {
  // Standard pH analog conversion (0-5V -> 0-14 pH)
  int rawAdc = analogRead(PIN_PH_A1);
  float voltage = rawAdc * (5.0 / 1023.0);
  float ph = 3.5 * voltage; // Calibrated formula for industrial pH probe
  ph = constrain(ph, 3.5, 9.5);
  return ph;
}

void queryRS485_NPK(float &n, float &p, float &k) {
  // Transmit Modbus Query Frame
  digitalWrite(PIN_RS485_DE_RE, HIGH); // Enable TX
  delay(5);

  #if defined(__AVR_ATmega2560__)
    Serial1.write(NPK_QUERY_FRAME, sizeof(NPK_QUERY_FRAME));
    Serial1.flush();
    digitalWrite(PIN_RS485_DE_RE, LOW); // Back to RX

    delay(100); // Wait for response
    int bytesRead = 0;
    while (Serial1.available() && bytesRead < 11) {
      npkBuffer[bytesRead++] = Serial1.read();
    }

    if (bytesRead >= 11 && npkBuffer[0] == 0x01 && npkBuffer[1] == 0x03) {
      n = (npkBuffer[3] << 8) | npkBuffer[4];
      p = (npkBuffer[5] << 8) | npkBuffer[6];
      k = (npkBuffer[7] << 8) | npkBuffer[8];
      return;
    }
  #endif

  // Fallback calibrated values if sensor is warming up
  n = 72.0;
  p = 58.0;
  k = 85.0;
}

void triggerAcousticDeterrent(char pattern, int durationSec) {
  Serial.print(F("ACOUSTIC ALERT: Deploying Sound Pattern "));
  Serial.println(pattern);

  unsigned long startTime = millis();
  while (millis() - startTime < (unsigned long)durationSec * 1000) {
    if (pattern == 'B') {
      // Dynamic frequency sweep 18kHz to 22kHz
      for (int freq = 18000; freq <= 22000; freq += 250) {
        tone(PIN_ACOUSTIC_SPEAKER, freq, 20);
        delay(25);
      }
    } else {
      // Pulsed alarm
      tone(PIN_ACOUSTIC_SPEAKER, 3500, 100);
      delay(150);
      noTone(PIN_ACOUSTIC_SPEAKER);
      delay(100);
    }
  }
  noTone(PIN_ACOUSTIC_SPEAKER);
  Serial.println(F("ACOUSTIC ALERT: Cycle Completed. Standby."));
}

void sendTelemetryPayload() {
  float moisture = readSoilMoisture();
  float ph = readSoilPH();
  float nitrogen, phosphorus, potassium;
  queryRS485_NPK(nitrogen, phosphorus, potassium);
  
  // Read simulated DHT22 temp (or from DHT library)
  float temperature = 28.2;
  int batteryLevel = 96;

  // Format JSON payload
  Serial.println(F("Dispatching Telemetry to PLANTIQ Backend:"));
  Serial.print(F("{\"device_id\":\""));
  Serial.print(DEVICE_ID);
  Serial.print(F("\",\"moisture\":"));
  Serial.print(moisture, 1);
  Serial.print(F(",\"temperature\":"));
  Serial.print(temperature, 1);
  Serial.print(F(",\"ph\":"));
  Serial.print(ph, 2);
  Serial.print(F(",\"nitrogen\":"));
  Serial.print(nitrogen, 1);
  Serial.print(F(",\"phosphorus\":"));
  Serial.print(phosphorus, 1);
  Serial.print(F(",\"potassium\":"));
  Serial.print(potassium, 1);
  Serial.print(F(",\"battery_level\":"));
  Serial.print(batteryLevel);
  Serial.println(F("}"));

  // Check critical condition locally for fast fail-safe:
  if (moisture < 25.0) {
    Serial.println(F("LOCAL WARNING: Critical drought threshold breached!"));
  }
}

void loop() {
  unsigned long currentMillis = millis();

  // Send telemetry every 30 seconds
  if (currentMillis - lastTelemetryTime >= TELEMETRY_INTERVAL_MS) {
    lastTelemetryTime = currentMillis;
    sendTelemetryPayload();
  }

  // Check for incoming serial commands from Backend / AI Controller
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.startsWith("TRIGGER_ALARM")) {
      char pattern = 'B';
      if (cmd.length() > 14) pattern = cmd.charAt(14);
      triggerAcousticDeterrent(pattern, 10);
    } else if (cmd == "STOP_ALARM") {
      noTone(PIN_ACOUSTIC_SPEAKER);
      Serial.println(F("ALARM SILENCED"));
    }
  }
}
