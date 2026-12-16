# PCB Inspection Test Plan

## Objective
Verify that the PCB under test operates within specified voltage, current, and temperature limits during the defined test period.

## Before testing
- Record PCB name, revision, serial number, and test date.
- Obtain the approved electrical limits from the schematic or design specification.
- Verify sensor calibration and wiring.
- Inspect the PCB visually for solder bridges, missing parts, reversed components, and physical damage.
- Use a current-limited power supply where practical.

## Test sequence

| Step | Test | Method | Acceptance |
|---|---|---|---|
| 1 | Visual inspection | Inspect PCB under suitable lighting | No visible assembly defects |
| 2 | Supply voltage | INA219 measurement | Within configured voltage limits |
| 3 | Current consumption | INA219 measurement | Within configured current limits |
| 4 | Temperature | DS18B20 measurement at defined location | Within configured temperature limits |
| 5 | Stability | Log readings for selected duration | Every sample passes |
| 6 | Report | Review CSV and summary | Complete traceable record |

## Result interpretation
- `PASS`: all monitored values for that sample are inside configured limits and sensor data is valid.
- `FAIL`: one or more values are outside limits or temperature sensor data is invalid.
- Overall report: `PASS` only when every captured sample passes.

## Record in the project report
- PCB identification and revision
- Supply voltage and current limits
- Temperature limit and sensor placement
- Test duration and sample interval
- Instrument calibration details
- CSV output and summary
- Photos of setup and PCB
- Defects observed and corrective action

## Safety
Do not probe exposed high-voltage circuits with this low-voltage prototype. Disconnect power before changing wiring. Ensure sensor and breakout-board ratings are not exceeded.
