# PCB Quality Inspection and Functional Testing System

An ESP32-based prototype for monitoring PCB supply voltage, current, and temperature, checking measurements against configurable limits, logging results, and generating a CSV inspection report.

> **Prototype note:** This repository is a practical starter implementation. It assumes an ESP32 development board, INA219 voltage/current sensor, and DS18B20 temperature sensor. Confirm the sensor ratings, wiring, and test limits for the PCB under test before connecting real hardware. This is not certified production test equipment.

## Features

- Live voltage, current, and temperature measurement
- Configurable minimum/maximum test limits
- Automatic `PASS` / `FAIL` result
- Serial output in a machine-readable CSV format
- Python data logger that saves timestamped measurements
- Automatic inspection summary (`PASS` only if every recorded sample passes)
- CSV report suitable for review and GitHub portfolio demonstration

## Hardware

| Component | Purpose |
|---|---|
| ESP32 DevKit | Main controller |
| INA219 module | DC bus voltage and current measurement |
| DS18B20 temperature sensor | PCB/component temperature measurement |
| 4.7 kΩ resistor | DS18B20 data-line pull-up |
| Jumper wires and breadboard | Prototype connections |
| Suitable DC supply / PCB under test | Test source |

### Wiring (default pins)

| Module | Pin | ESP32 |
|---|---|---|
| INA219 | VCC | 3V3 |
| INA219 | GND | GND |
| INA219 | SDA | GPIO 21 |
| INA219 | SCL | GPIO 22 |
| DS18B20 | VDD | 3V3 |
| DS18B20 | GND | GND |
| DS18B20 | DATA | GPIO 4 |

Connect a 4.7 kΩ resistor between DS18B20 DATA and 3V3.

**INA219 measurement path:** connect the supply positive through `VIN+` and `VIN-` in series with the load, following the INA219 breakout's documentation. Connect grounds in common. Do not connect the PCB supply directly to ESP32 3V3. Check the INA219 board's maximum bus voltage and current rating; the common INA219 chip supports bus voltage up to 26 V, but breakout ratings and shunt limits vary.

## Software requirements

- Arduino IDE 2.x
- ESP32 board support package
- Arduino libraries: **Adafruit INA219**, **OneWire**, **DallasTemperature**
- Python 3.9+
- Python packages in `requirements.txt`

## 1. Upload ESP32 firmware

1. Install the libraries listed above from Arduino Library Manager.
2. Open `firmware/pcb_inspection.ino`.
3. Select your ESP32 board and COM port.
4. Review and edit the limits at the top of the sketch.
5. Upload the sketch.
6. Open Serial Monitor at **115200 baud**. The first line is a CSV header; subsequent lines contain measurements and the result.

Default limits are examples only:
- Voltage: 4.5–5.5 V
- Current: 0–1.5 A
- Temperature: 0–70 °C

Set these to the design specifications of the PCB under test. A current limit of 1.5 A is not appropriate for every circuit.

## 2. Run the PC logger

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Find the ESP32 serial port, then run:

```bash
python host/inspection_logger.py --port COM5 --baud 115200 --duration 60
```

Linux example:

```bash
python host/inspection_logger.py --port /dev/ttyUSB0 --baud 115200 --duration 60
```

The program creates a `reports/` folder containing:
- `inspection_YYYYMMDD_HHMMSS.csv` — raw measurement log
- `summary_YYYYMMDD_HHMMSS.txt` — inspection summary

Close Arduino Serial Monitor before starting the Python logger because a serial port can normally be opened by only one program at a time.

## CSV format

```text
timestamp_ms,voltage_V,current_mA,power_mW,temperature_C,result
```

## Test procedure

1. Verify wiring and sensor orientation with the supply switched off.
2. Confirm the PCB's expected input voltage and safe current range.
3. Set limits in the firmware to match the PCB specification.
4. Power the test setup using a current-limited bench supply where possible.
5. Start the logger and allow the board to stabilize.
6. Review the generated CSV and summary.
7. Investigate every failed sample before approving the PCB.

## Limitations and possible extensions

- This prototype checks measured electrical/thermal parameters; it does not automatically test every PCB function or component.
- Add test points, relay-controlled test sequences, digital I/O checks, or communication tests for the specific PCB.
- Calibrate the voltage/current readings against a trusted meter before using results for engineering decisions.
- Add operator ID, PCB serial number, fixture ID, calibration date, and acceptance criteria for a production workflow.

## Repository structure

```text
PCB_Quality_Inspection_System/
├── firmware/
│   └── pcb_inspection.ino
├── host/
│   └── inspection_logger.py
├── docs/
│   └── test_plan.md
├── reports/
│   └── .gitkeep
├── .gitignore
├── requirements.txt
└── README.md
```

## Portfolio description

**PCB Quality Inspection and Functional Testing System** — Developed an ESP32-based prototype to monitor PCB supply voltage, current, and temperature using INA219 and DS18B20 sensors. Implemented configurable acceptance limits, automated pass/fail evaluation, serial data acquisition, and timestamped CSV inspection reports. Applied systematic hardware troubleshooting and measurement validation.

Use this description only after you have assembled and tested the prototype. Update the repository with your actual photos, circuit diagram, test data, and measured results.
