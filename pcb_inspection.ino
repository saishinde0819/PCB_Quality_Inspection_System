/*
  PCB Quality Inspection and Functional Testing System
  Hardware: ESP32 + INA219 + DS18B20
  Serial output: CSV at 115200 baud

  IMPORTANT:
  - Adjust acceptance limits to the PCB's actual specification.
  - INA219 must be wired in series with the load on the positive rail.
  - DS18B20 DATA requires a 4.7k pull-up to 3V3.
*/

#include <Wire.h>
#include <Adafruit_INA219.h>
#include <OneWire.h>
#include <DallasTemperature.h>

#define I2C_SDA 21
#define I2C_SCL 22
#define ONE_WIRE_BUS 4

// EXAMPLE limits only — replace with the PCB design specifications.
const float MIN_VOLTAGE_V = 4.50;
const float MAX_VOLTAGE_V = 5.50;
const float MIN_CURRENT_MA = 0.0;
const float MAX_CURRENT_MA = 1500.0;
const float MIN_TEMPERATURE_C = 0.0;
const float MAX_TEMPERATURE_C = 70.0;

const unsigned long SAMPLE_INTERVAL_MS = 1000;

Adafruit_INA219 ina219;
OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature tempSensor(&oneWire);

bool inaReady = false;
unsigned long lastSample = 0;

void setup() {
  Serial.begin(115200);
  delay(500);

  Wire.begin(I2C_SDA, I2C_SCL);
  inaReady = ina219.begin();
  tempSensor.begin();

  Serial.println("timestamp_ms,voltage_V,current_mA,power_mW,temperature_C,result");

  if (!inaReady) {
    Serial.println("ERROR:INA219_NOT_FOUND");
  }
}

void loop() {
  if (millis() - lastSample < SAMPLE_INTERVAL_MS) return;
  lastSample = millis();

  if (!inaReady) {
    Serial.println("ERROR,INA219_NOT_FOUND");
    return;
  }

  float busVoltage = ina219.getBusVoltage_V();
  float shuntVoltage = ina219.getShuntVoltage_mV();
  float voltage = busVoltage + (shuntVoltage / 1000.0);
  float current = ina219.getCurrent_mA();
  float power = ina219.getPower_mW();

  tempSensor.requestTemperatures();
  float temperature = tempSensor.getTempCByIndex(0);

  bool sensorValid = !isnan(voltage) && !isnan(current) &&
                     !isnan(power) && temperature != DEVICE_DISCONNECTED_C;

  bool pass = sensorValid &&
              voltage >= MIN_VOLTAGE_V && voltage <= MAX_VOLTAGE_V &&
              current >= MIN_CURRENT_MA && current <= MAX_CURRENT_MA &&
              temperature >= MIN_TEMPERATURE_C && temperature <= MAX_TEMPERATURE_C;

  Serial.print(millis());
  Serial.print(",");
  Serial.print(voltage, 3);
  Serial.print(",");
  Serial.print(current, 2);
  Serial.print(",");
  Serial.print(power, 2);
  Serial.print(",");
  if (temperature == DEVICE_DISCONNECTED_C) {
    Serial.print("nan");
  } else {
    Serial.print(temperature, 2);
  }
  Serial.print(",");
  Serial.println(pass ? "PASS" : "FAIL");
}
