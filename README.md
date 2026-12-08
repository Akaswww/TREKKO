# 🏔️ TREKKO

### AI-Based Offline Trekking Safety and Emergency Guide System


## Project Showcase

### Application Design Concept

![TREKKO Application](docs/images/01_App_design_concept.jpg)

### Physical Hardware Prototype

![Hardware](docs/images/02_Actual_hardware.jpg)

### Hardware Components

![Components](docs/images/03_Hardware_components.jpg)

### Real GPS and Bluetooth Testing

![Bluetooth](docs/images/04_Bluetooth_test.jpg)

### Navigation Interface

![Navigation](docs/images/05_Route_import.jpg)

### Mesh Network Interface

![Mesh](docs/images/06_Mesh_interface.jpg)


**Beyond the trail. Beyond connectivity.**

![Python](https://img.shields.io/badge/Python-Machine%20Learning-blue)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-Mobile-blue)
![ESP32](https://img.shields.io/badge/ESP32-Embedded-red)
![LoRa](https://img.shields.io/badge/LoRa-Communication-green)
![Android](https://img.shields.io/badge/Android-Capacitor-green)
![Status](https://img.shields.io/badge/Status-Research%20Prototype-orange)

---

## Table of Contents

- Project Overview
- Problem Statement
- Proposed Solution
- Key Features
- System Architecture
- Technology Stack
- Hardware Requirements
- Circuit Connections
- Hardware Assembly
- Firmware Installation
- Software Installation
- Backend Setup
- Android APK Installation
- Operating Instructions
- Machine Learning Pipeline
- Dataset Information
- Predictive Models
- AI Guide and RAG
- LoRa Mesh Networking
- Encryption and Security
- Federated Learning
- Navigation System
- Experimental Results
- Testing and Validation
- Market Comparison
- Limitations
- Future Scope
- Author

---

## 1. Project Overview

TREKKO is an AI-powered, offline-first trekking
assistance system designed for remote mountainous
regions where internet and cellular connectivity
are limited or unavailable.

The project integrates artificial intelligence,
machine learning, embedded systems, wireless
communication, GPS navigation and mobile
application development.

TREKKO investigates how predictive intelligence
and decentralized communication can improve
navigation, group coordination and situational
awareness during trekking expeditions.

Developed as a B.Tech CSE Artificial Intelligence
and Machine Learning major project.

---

## 2. Problem Statement

Trekkers in remote mountainous regions frequently
encounter challenges such as:

- Limited or unavailable cellular connectivity
- Separation from expedition members
- Difficulty following unfamiliar trekking routes
- Lack of accessible emergency information
- Uncertain arrival times
- Unreliable communication links
- Limited access to terrain information

Conventional navigation applications primarily
focus on geographical navigation, while off-grid
communication systems focus on message delivery.

TREKKO investigates combining these capabilities
with predictive machine learning and offline
trekking guidance.

---

## 3. Proposed Solution

TREKKO combines three major systems:

### Embedded Hardware

ESP32, NEO-6M GPS and SX1278 LoRa modules.

### Mobile Application

An offline-first Android application developed
using React, TypeScript and Capacitor.

### Artificial Intelligence

Five predictive ML models, a retrieval-based
AI Guide, AI-assisted routing experiments and
federated learning.

---

## 4. Key Features

| Feature | Implementation Status |
|---|---|
| Real-time GPS acquisition | Hardware tested |
| Bidirectional Bluetooth | Hardware tested |
| GPS location visualization | Implemented |
| GPS history | Implemented |
| GPX and GeoJSON navigation | Implemented |
| Route deviation detection | Implemented |
| Offline trek library | Implemented |
| Expedition management | Implemented |
| GPS trail export | Implemented |
| Offline terrain storage | Runtime validation pending |
| Predictive ML models | Trained and evaluated |
| AI Guide | Prototype implemented |
| LoRa communication | Hardware validation pending |
| AI-assisted mesh routing | Simulation evaluated |
| AES-256-GCM protocol | Software implementation |
| Federated learning | Simulation evaluated |
| Android APK | Successfully built |
| Emergency SOS | Under development |

---

## 5. System Architecture

```mermaid
flowchart TD
    A[GPS Satellites] --> B[NEO-6M GPS]
    B -->|UART| C[ESP32]
    C <-->|SPI| D[SX1278 LoRa]
    D <-.-> E[Other LoRa Nodes]
    C <-->|Bluetooth BLE| F[TREKKO Android App]
    F --> G[GPS Processing]
    F --> H[Local Storage]
    F --> I[Offline Navigation]
    F --> J[Predictive ML Models]
    F --> K[AI Guide]
    F --> L[Messaging Services]
    J --> M[Advisory Predictions]
    K --> N[Local Knowledge Base]
    L -.-> O[Proposed Mesh Routing]
```

### System Workflow

1. GPS satellites transmit navigation signals.
2. NEO-6M calculates geographical coordinates.
3. GPS data is transferred to ESP32 using UART.
4. TinyGPS++ parses the incoming NMEA sentences.
5. ESP32 sends location data through Bluetooth.
6. The mobile application processes GPS observations.
7. Navigation services calculate route progress.
8. Available measurements are passed to AI services.
9. LoRa provides the intended offline radio transport.
10. The proposed mesh protocol forwards packets
    through intermediate nodes.

---

## 6. Technology Stack

### Artificial Intelligence and Machine Learning

- Python
- NumPy
- Pandas
- Scikit-learn
- XGBoost
- Isolation Forest
- Logistic Regression
- Linear Regression
- Joblib
- Matplotlib
- Seaborn
- Flower Federated Learning

### Mobile Application

- React
- TypeScript
- Vite
- Capacitor
- Android SDK
- Gradle
- SQLite
- Leaflet
- MapLibre GL
- Turf.js
- PMTiles

### Embedded Systems

- ESP32
- Arduino Framework
- PlatformIO
- TinyGPS++
- Arduino LoRa Library
- Bluetooth Low Energy
- SPI
- UART

### Security

- AES-256-GCM
- Authenticated encryption
- Packet fragmentation
- Duplicate packet detection
- Message acknowledgement architecture

---

## 7. Hardware Requirements

Components required for one prototype:

| Component | Quantity | Purpose |
|---|---:|---|
| ESP32 DevKit | 1 | Main microcontroller |
| SX1278 RA-02 LoRa | 1 | Radio communication |
| NEO-6M GPS | 1 | GPS acquisition |
| Compatible LoRa antenna | 1 | Radio transmission |
| Solderless breadboard | 1 | Circuit assembly |
| Red LED | 1 | SOS status indicator |
| Green LED | 1 | GPS fix indicator |
| 220-ohm resistor | 2 | LED current limiting |
| 100 uF capacitor | 1 | Power stabilization |
| 100 nF capacitor | 1 | Supply decoupling |
| Push button | 1 | SOS input |
| Jumper wires | As required | Connections |
| USB cable | 1 | Programming and power |
| USB power bank | 1 | Portable power supply |

Estimated prototype component cost:
INR 1,000–1,500 per device.

This is a preliminary component-cost estimate,
not a commercial selling price.

At least two functioning radio nodes are required
for direct LoRa communication testing.

At least three nodes are required to demonstrate
physical multi-hop forwarding.

---

## 8. Circuit Connections

### ESP32 to SX1278 LoRa

| LoRa Pin | ESP32 Pin |
|---|---|
| VCC | Regulated 3.3V |
| GND | GND |
| NSS | GPIO5 |
| SCK | GPIO18 |
| MISO | GPIO19 |
| MOSI | GPIO23 |
| RESET | GPIO14 |
| DIO0 | GPIO26 |

### ESP32 to NEO-6M GPS

| GPS Pin | ESP32 Pin |
|---|---|
| VCC | Supply supported by GPS breakout |
| GND | GND |
| TX | GPIO16 / RX2 |
| RX | GPIO17 / TX2 |

Check the exact GPS breakout voltage specification
before connecting its power supply.

### LED Connections

| Component | ESP32 Pin |
|---|---|
| Red LED | GPIO33 through 220-ohm resistor |
| Green LED | GPIO25 through 220-ohm resistor |
| LED cathodes | Common GND |

### SOS Button

| Button Terminal | Connection |
|---|---|
| Terminal 1 | GPIO27 |
| Terminal 2 | GND |

The firmware uses INPUT_PULLUP.

For a four-terminal tactile switch, identify the
internally connected terminal pairs before wiring.

SOS is disabled in the current diagnostic firmware.

### Power Connections

- ESP32 is powered through USB.
- LoRa requires regulated 3.3V.
- All modules share a common ground.
- Connect decoupling capacitors across the supply.
- Observe electrolytic capacitor polarity.
- Never connect an unregulated lithium cell directly
  to the LoRa VCC pin.
- Attach the appropriate antenna before transmitting.

---

## 9. Hardware Assembly

1. Disconnect all power sources.
2. Connect ESP32 and LoRa using the SPI pin table.
3. Connect the GPS module using UART.
4. Establish a common ground.
5. Connect the LEDs through current-limiting resistors.
6. Connect the push button.
7. Add power supply decoupling capacitors.
8. Verify wiring continuity and supply voltage.
9. Attach the radio antenna.
10. Connect ESP32 through USB.
11. Upload firmware.
12. Verify GPS and Bluetooth operation.

Do not use an exposed breadboard prototype as
certified mountain safety equipment.

---

## 10. Firmware Installation

Install Visual Studio Code and PlatformIO.

Alternatively, install PlatformIO Core:

```bash
pip install platformio
```

Navigate to the firmware project directory containing
platformio.ini and src/main.cpp.

### PlatformIO Configuration

```ini
[platformio]
default_envs = trekko1

[env]
platform = espressif32@6.9.0
board = esp32dev
framework = arduino
monitor_speed = 115200
upload_protocol = esptool

lib_deps =
    mikalhart/TinyGPSPlus@1.1.0
    sandeepmistry/LoRa@0.8.0

[env:trekko1]
build_flags = -DTREKKER_ID=1

[env:trekko2]
build_flags = -DTREKKER_ID=2
```

If the existing firmware uses a custom partition
table, retain its matching partition configuration.

### Find Serial Port

```bash
pio device list
```

### Upload Prototype 1

```bash
pio run -e trekko1 -t upload
```

### Upload Prototype 2

```bash
pio run -e trekko2 -t upload
```

### Windows Example

```powershell
py -m platformio run -e trekko1 -t upload --upload-port COM3
```

### Serial Monitor

```bash
pio device monitor --baud 115200
```

### Expected Startup Output

```text
TREKKO V4.5 FIRMWARE
DEVICE ID: 1
LORA READY
BLUETOOTH READY
TREKKO-1
GPS READY
SYSTEM READY
```

The above output is an example of successful
initialization, not confirmation of packet delivery.

### GPS Output Format

```text
ID=1 LAT=<latitude> LON=<longitude>
```

GPS observations are reported every five seconds.

### Radio Configuration

The development firmware uses an SX1278 radio.

Radio frequency, power, duty cycle and equipment
approval must comply with applicable local rules.

Keep radio transmission disabled until these
requirements and hardware stability are verified.

---

## 11. Software Installation

### Prerequisites

- Python 3
- Node.js and npm
- Git
- Visual Studio Code
- Android Studio
- Compatible JDK and Android SDK
- PlatformIO

### Clone Repository

```bash
git clone https://github.com/Akaswww/TREKKO.git
cd TREKKO
```

### Python Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\activate
```

Install the project's Python dependencies from its
requirements file, if included:

```bash
pip install -r requirements.txt
```

### Frontend Setup

```bash
cd frontend_mobile
npm ci
npm run dev
```

Open:

http://127.0.0.1:5174/

Use Google Chrome for Web Bluetooth testing.

### TypeScript Validation

```bash
npx tsc --noEmit
```

### Production Build

```bash
npm run build
```

---

## 12. Backend Setup

The Python environment supports model training,
research evaluation, dataset processing and
server-side services.

The standalone Android application's core offline
features do not require a continuously running
Python backend.

For backend-dependent features, consult the backend
entry point and configuration included in the
repository before starting the server.

If the backend exposes a FastAPI application through
backend/main.py, a typical launch command is:

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

The actual module path and dependencies must match
the repository's backend implementation.

---

## 13. Build Android APK

From the frontend_mobile directory:

```bash
npm run android:sync
```

Build the Android application:

```bash
cd android
chmod +x gradlew
./gradlew assembleDebug
```

Windows:

```powershell
.\gradlew.bat assembleDebug
```

APK output:

```text
android/app/build/outputs/apk/debug/app-debug.apk
```

The development APK is approximately 103 MB.

The APK may be distributed separately through
GitHub Releases.

Large AI models and terrain archives may need
separate installation or regeneration.

---

## 14. Operating Instructions

### Step 1: Start Hardware

Power the ESP32 prototype using a USB power bank.

### Step 2: Install Application

Install the TREKKO Android APK.

Allow the required Bluetooth and nearby-device
permissions.

### Step 3: Pair Hardware

Open:

More > Hardware > Scan and pair

Select TREKKO-1 or TREKKO-2.

### Step 4: Verify GPS

Wait for a valid GPS fix.

The green LED indicates a fresh GPS location
according to the current firmware.

### Step 5: Test Bluetooth

Send:

```text
HELLO
```

Expected diagnostic response:

```text
BLE WRITE: HELLO
BLE RX: HELLO
```

### Step 6: Navigation

Open Explore and import a GPX or GeoJSON route.

Open Live Map and recenter the GPS location.

### Step 7: AI Guide

Open AI Guide and enter a trekking-related question.

Reference-based responses can operate locally.
Generated responses require a compatible local
language model.

### Step 8: Offline Testing

Enable airplane mode, then manually enable Bluetooth.

Use previously saved routes and compatible offline
terrain archives.

### Step 9: Radio Diagnostics

After verifying radio compliance and hardware,
the diagnostic firmware accepts SEND-prefixed
plain-text commands.

A local transmission result does not establish
recipient delivery.

Encrypted end-to-end messaging is not yet validated.

---

## 15. Machine Learning Pipeline

```mermaid
flowchart TD
    A[Synthetic Data Generation] --> B[Data Validation]
    B --> C[Data Preprocessing]
    C --> D[Feature Engineering]
    D --> E[Train Validation Test Split]
    E --> F[Model Training]
    F --> G[Hyperparameter Selection]
    G --> H[Held-out Evaluation]
    H --> I[Model Serialization]
    I --> J[Mobile Model Conversion]
    J --> K[Prediction Parity Testing]
    K --> L[Native Android Inference]
```

The models are developed and evaluated in Python.

Compatible trained models are intended to be
deployed to Android for local inference.

The mobile application does not need to retrain
the models during a trekking expedition.

---

## 16. Dataset Information

| Dataset | Records |
|---|---:|
| Network telemetry | 100,000 |
| Trekking trajectory | 130,396 |
| Trek difficulty | 20,000 |
| Network failure | 3,012 |
| Federated client summary | 50 |

The primary ML datasets are synthetic research
datasets.

Physical GPS and Bluetooth observations were
collected separately during hardware development.

### Data Preprocessing

- Missing-value analysis
- Duplicate detection
- Feature validation
- Numerical feature analysis
- Correlation analysis
- Outlier inspection
- Feature engineering
- Session-separated evaluation where applicable

Synthetic-data performance does not establish
generalization to real mountain environments.

---

## 17. Predictive Machine Learning Models

### Model 1: Link Quality Prediction

Algorithm: XGBoost Classification

Purpose:
Estimate acknowledged packet delivery using
communication telemetry.

Results:

- Accuracy: 81.86%
- ROC-AUC: 0.8508
- Recall: 43.40%

The relatively low recall and failed mobile
conversion validation require further work.

### Model 2: Network Failure Prediction

Algorithm: Logistic Regression

Purpose:
Estimate potential communication failure.

Results:

- Accuracy: 75.61%
- Recall: 81.33%
- F1-score: 80.16%
- ROC-AUC: 0.8158

### Model 3: ETA Prediction

Algorithm: XGBoost Regression

Purpose:
Estimate remaining trekking time.

Results:

- MAE: 16.35 minutes
- RMSE: 24.83 minutes
- R-squared: 0.9638
- MAE reduction against baseline: 56.4%

### Model 4: Trek Difficulty Prediction

Algorithm: Linear Regression

Compared algorithms:

- Linear Regression
- Random Forest
- XGBoost

Selected model results:

- MAE: 4.234
- RMSE: 5.331
- R-squared: 0.9040

### Model 5: Movement Anomaly Detection

Algorithm: Isolation Forest

Purpose:
Identify unusual movement observations.

Configuration:

- Number of trees: 200
- Contamination: 0.03
- Test observations: 30,553
- Flagged observations: 1,191
- Flagged rate: 3.90%

Ground-truth anomaly labels are unavailable.
The flagged rate is not classification accuracy.

---

## 18. AI Guide and RAG

TREKKO investigates an offline retrieval-augmented
trekking assistance architecture.

```mermaid
flowchart TD
    A[User Question] --> B[Query Processing]
    B --> C[Local Knowledge Retrieval]
    D[Knowledge Base] --> C
    C --> E[Relevant Passages]
    F[Available GPS and Route Context] --> G[Context Construction]
    E --> G
    G --> H[Local Language Model or Reference Fallback]
    H --> I[Advisory Response]
```

The system is designed to provide information about:

- Trekking preparation
- Route navigation
- Altitude-related precautions
- Weather-related precautions
- Emergency preparedness
- Outdoor equipment
- General trekking safety

The assistant is informational and is not a
replacement for qualified medical advice,
professional guides or emergency services.

---

## 19. LoRa Mesh Networking

TREKKO investigates decentralized multi-hop
communication between trekking devices.

```mermaid
flowchart LR
    A[Trekker A] <--> B[Trekker B]
    B <--> C[Trekker C]
    C <--> D[Trekker D]
    B <--> E[Trekker E]
    E <--> D
```

Proposed mesh capabilities:

- Neighbor discovery
- Packet forwarding
- Multi-hop routing
- Duplicate detection
- Hop limits
- Delivery acknowledgements
- Predictive link assessment
- Network failure estimation

### AI-Assisted Routing Results

| Routing Method | Simulated Delivery Rate |
|---|---:|
| Conventional routing | 18.5% |
| AI-assisted routing | 22.0% |

Simulation trials: 200

Absolute improvement: 3.5 percentage points.

Relative improvement: approximately 18.9%.

Physical multi-hop communication has not yet
been experimentally validated.

---

## 20. Encryption and Security

The software communication architecture includes
AES-256-GCM authenticated encryption.

Proposed message pipeline:

```mermaid
flowchart LR
    A[Message] --> B[Encryption]
    B --> C[Packet Encoding]
    C --> D[Fragmentation]
    D --> E[BLE Transport]
    E -.-> F[LoRa Mesh]
    F -.-> G[Reassembly]
    G --> H[Authentication and Decryption]
```

Security design considerations:

- Confidentiality
- Message integrity
- Unique encryption nonces
- Secure key management
- Replay protection
- Packet authentication
- Duplicate packet detection

The current ESP32 diagnostic firmware accepts
plain-text messages.

Compatible encrypted binary firmware and
end-to-end security validation remain necessary.

---

## 21. Federated Learning

TREKKO investigates collaborative model training
using Flower and Federated Averaging.

```mermaid
flowchart TD
    A[Global Model] --> B[Client 1]
    A --> C[Client 2]
    A --> D[Client N]
    B --> E[Local Model Updates]
    C --> E
    D --> E
    E --> F[FedAvg Aggregation]
    F --> A
```

### Experimental Results

| Training Method | Accuracy |
|---|---:|
| Local | 81.45% |
| Centralized | 82.04% |
| Federated | 81.70% |

Number of simulated clients: 50

The experiment was conducted in a simulated
environment, not through physical LoRa devices.

---

## 22. Navigation System

Supported route formats:

- GPX
- GeoJSON

Navigation features:

- GPS location visualization
- Route progress estimation
- Remaining distance
- Distance from planned route
- GPS history
- Recorded trail export
- Saved trek library
- Offline terrain archive support

### Route Deviation Rules

| Distance from Route | Advisory |
|---|---|
| Up to 30 m | Near planned route |
| Above 30 m to 75 m | Check route position |
| Above 75 m | Possible route deviation |

These thresholds are preliminary heuristics.

GPS drift and route quality can affect the results.

---

## 23. Experimental Results

| Model | Algorithm | Main Result |
|---|---|---|
| Link Quality | XGBoost | 81.86% Accuracy |
| Network Failure | Logistic Regression | 75.61% Accuracy |
| ETA | XGBoost | R2 = 0.9638 |
| Difficulty | Linear Regression | R2 = 0.9040 |
| Anomaly | Isolation Forest | 3.90% Flagged |
| Federated Learning | FedAvg | 81.70% Accuracy |

All ML metrics are derived from synthetic-data
research experiments.

### Hardware Results

- Two physical hardware prototypes
- GPS acquisition observed on both devices
- Five satellites observed during recorded tests
- Five-second GPS reporting interval
- Bidirectional Bluetooth communication verified
- LoRa initialization verified on Prototype 1

### Software Results

- Successful TypeScript validation
- Successful Vite production build
- Successful Android Gradle build
- Approximately 103 MB Android APK
- Four of five mobile model conversion checks passed

---

## 24. Testing and Validation

| Test | Status |
|---|---|
| GPS acquisition | Passed |
| Bluetooth connection | Passed |
| Bluetooth message writing | Passed |
| Bluetooth message echo | Passed |
| Prototype 1 LoRa initialization | Passed |
| Prototype 2 LoRa initialization | Retest required |
| TypeScript validation | Passed |
| Android compilation | Passed |
| Mobile model conversion | 4/5 Passed |
| Native Android inference | Runtime validation pending |
| Encrypted LoRa delivery | Pending |
| Physical multi-hop forwarding | Pending |
| Emergency SOS | Disabled |

Build success does not guarantee crash-free
runtime operation.

---

## 25. Market Comparison

| Feature | TREKKO | Meshtastic | Garmin inReach |
|---|---|---|---|
| Offline communication | Prototype | LoRa mesh | Satellite |
| GPS tracking | Tested | Device-dependent | Available |
| Predictive ML | Research models | Not core feature | Not core feature |
| Trekking AI Guide | Prototype | Not core feature | Not core feature |
| Federated Learning | Simulated | Not core feature | Not core feature |
| Professional rescue | No | No | Available with service |

TREKKO's research contribution is the integration
of predictive AI, navigation and decentralized
communication.

It is not a replacement for validated commercial
satellite rescue systems.

---

## 26. Troubleshooting

### GPS shows NO_FRESH_FIX

- Move to an open area with clear sky visibility.
- Check GPS power and UART connections.
- Allow sufficient time for satellite acquisition.

### LoRa Initialization Failed

- Verify regulated 3.3V power.
- Verify common ground.
- Check SPI wiring.
- Inspect RESET and NSS connections.
- Check SX1278 version register.

Expected SX1278 version register: 0x12.

### Bluetooth Connection Failed

- Enable Bluetooth permissions.
- Disconnect other applications using the device.
- Restart the ESP32.
- Use Chrome for supported browser BLE testing.

### USB COM Port Error

- Check the USB data cable.
- List available serial devices.
- Verify the USB-to-UART driver.
- Close other serial monitors.

### Application Black Screen

Open browser developer tools and inspect
JavaScript runtime errors.

A previously corrected issue involved a naming
conflict between a Map icon and JavaScript Map.

Corrected constructor:

```typescript
new globalThis.Map()
```

### Android Build Failed

Check JDK, Android SDK and Gradle compatibility.

Run TypeScript validation before rebuilding.

---

## 27. Limitations

- Main training datasets are synthetic.
- Real-world model generalization is unverified.
- Physical mesh delivery remains unverified.
- One mobile model conversion check failed.
- Native Android inference requires further testing.
- Emergency SOS is currently disabled.
- GPS accuracy depends on satellite conditions.
- Mountain terrain can obstruct radio signals.
- Battery endurance has not been fully evaluated.
- Breadboard hardware is not weatherproof.

TREKKO is an academic research prototype.

Do not rely on it as your sole navigation,
communication or emergency rescue system.

---

## 28. Future Scope

- Real Himalayan trekking dataset collection
- Reliable encrypted LoRa communication
- Physical multi-hop mesh validation
- AI-based adaptive routing
- Improved model calibration
- Native edge AI optimization
- Weatherproof hardware enclosure
- Battery endurance optimization
- Automatic GPS sharing
- Emergency communication validation
- Expedition organizer dashboard
- Larger-scale federated learning

---

## 29. References

- Chen and Guestrin, XGBoost, 2016.
- Liu et al., Isolation Forest, 2008.
- Lewis et al., Retrieval-Augmented Generation, 2020.
- McMahan et al., Federated Learning, 2017.
- Scikit-learn documentation.
- Espressif ESP32 documentation.
- Semtech SX1278 documentation.
- NIST SP 800-38D, AES-GCM.
- RFC 7946, GeoJSON.
- GPX 1.1 Specification.
- Flower Federated Learning documentation.

---

## 30. Author

**Akash Chauhan**

B.Tech Computer Science and Engineering

Artificial Intelligence and Machine Learning

2023–2027

Interests:
Artificial Intelligence, Machine Learning,
Edge AI, IoT, Embedded Systems and
Outdoor Technology.

GitHub: https://github.com/Akaswww

---

### TREKKO

**Building technology beyond the limits of connectivity.**

## Download Android Application

[![Download APK](https://img.shields.io/badge/Download-TREKKO%20APK-brightgreen?style=for-the-badge&logo=android)](https://github.com/Akaswww/TREKKO/releases/tag/v6.1.0)

- APK Size: 103 MB
- Version: V6.1
- Platform: Android
- Core offline features require no running backend.

