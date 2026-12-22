# ✈️ RFI-Flight ASCII Processor

RFI-Flight ASCII Processor is a professional desktop application for transforming raw ASCII flight logs into structured RFI Excel reports using Airtrack reference data.

The application provides a modern GUI, fast backend processing, and supports both macOS and Windows executable deployment.

---

# 🚀 Features

* 📂 Upload Airtrack reference data (Excel)
* 🛰 Upload ASCII flight log data (Excel)
* 💾 Select custom output save location
* 📊 Automatically generate structured Excel reports
* ⚡ Fast and optimized flight matching engine
* 🖥 Modern desktop GUI
* 🍎 macOS executable support (.app)
* 🪟 Windows executable support (.exe)
* 🔄 Reset and reprocess functionality
* 🔒 Safe, read-only processing of input files

---

# 📁 Project Structure

```
RFI-Flight-ASCII-Processor/
│
├── app.py
├── processor.py
├── requirements.txt
├── README.md│
├── dist/
│   └── RFI-Flight ASCII Processor.app / .exe
└── data_generation.py
```

---

# ⚙️ Installation (Development Mode)

## Step 1: Create virtual environment

```bash
python -m venv play
```

Activate:

macOS / Linux:

```bash
source play/bin/activate
```

Windows:

```bash
play\Scripts\activate
```

---

## Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

---

# 🏗 Build Executable

Run the following command:

```bash
pyinstaller app.py \
--windowed \
--name "RFI-Flight ASCII Processor" \
--clean \
--collect-all customtkinter
```

Executable will be generated in:

```
dist/
```

macOS:

```
dist/RFI-Flight ASCII Processor.app
```

Windows:

```
dist/RFI-Flight ASCII Processor.exe
```

---

# ▶️ Running the Application

Open the executable from:

```
dist/
```

Double-click to launch.

---

# 🧭 How to Use

## Step 1: Select Airtrack Data File

Click:

```
📂 Select Airtrack Data File
```

Upload Excel file containing:

* ICAO identifiers
* TAN identifiers
* Appeared time (IST)
* Disappeared time (IST)
* Aircraft information

---

## Step 2: Select ASCII Excel File

Click:

```
🛰 Select ASCII Excel
```

Upload ASCII Excel containing:

* TIME (CST)
* ICAO
* TAN
* Flight records

---

## Step 3: Select Save Location

Click:

```
💾 Select Save Location
```

Choose:

* Folder
* File name
* Output location

Default filename:

```
final_ASCII.xlsx
```

---

## Step 4: Generate Output

Click:

```
🚀 Generate Excel
```

The application will:

* Match flights
* Filter records by time
* Generate Excel output
* Save to selected location

---

# 📤 Output Format

Generated Excel file contains:

```
Flight_1
Flight_2
Flight_3
...
```

Each sheet contains filtered and structured flight data.

---

# 📦 requirements.txt

Dependencies used:

```
pandas
openpyxl
customtkinter
pyinstaller
numpy
python-dateutil
pytz
et-xmlfile
packaging
```

Install using:

```bash
pip install -r requirements.txt
```

---

# 🔄 Reset Function

Click:

```
🔄 Reset
```

This will:

* Clear selected files
* Reset save location
* Reset progress bar
* Allow fresh processing

---

# 🔒 Data Safety

The application:

* Does NOT modify input files
* Only reads input Excel files
* Writes output only to user-selected location

---

# 👨‍💻 Developer Notes

GUI:

```
app.py
```

Backend processing:

```
processor.py
```

Executable packaging:

```
pyinstaller
```

---

# 📜 License

Internal / Proprietary Tool
Authorized use only.


.\play-win\Scripts\python.exe -m PyInstaller app.py --noconsole --name "RFI-Flight ASCII Processor" --clean --collect-all customtkinter -y
