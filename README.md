Windows & Linux compatible.

<h1 align="center">
  <img src="https://github.com/sandwich-makes-code/PiCalc/blob/main/Logos/PiCalc.png?raw=true" height="120" align="absmiddle" />



  <font size="7">PiCalc</font>


</h1>

<h4 align="center">
  A calculation program designed for Raspberry Pi SBCs
</h4>

# What is PiCalc?
PiCalc is a calculation utility app designed for Raspberry Pi SBCs from Raspberry Pi 1 upwards, tested on a Raspberry Pi, everything works and functions as intended.
### Demonstration screenshots
#### Fit Mode
<img src="https://github.com/sandwich-makes-code/PiCalc/blob/main/Demos/Demo_FitMode.png?raw=true" height="500"/>

#### Fill Mode 
<img src="https://github.com/sandwich-makes-code/PiCalc/blob/main/Demos/Demo_FillMode.png?raw=true" height="500"/>

# Installation 
## Option 1
To install PiCalc, follow these steps.

## Check if git is already installed
```bash
sudo apt update && sudo apt install git
```

## Go to the directory you desire PiCalc to be installed (e.g. ~/Desktop)
```bash
cd ~/Desktop
```

## Install PiCalc in the directory
```bash
git clone https://github.com/sandwich-makes-code/PiCalc
```

## Move to the PiCalc directory
```bash
cd PiCalc
```

## Install required dependencies (either using requirements.txt or manually)
### Using requirements.txt
```bash
python3 -m venv venv &&  source venv/bin/activate && pip install -r requirements.txt
```

### Manually
```bash
sudo apt update && sudo apt install -y python3-pyqt5
```

## Finally run it
```bash
python PiCalc_Main.py
```
You are finished with installing!

## Option 2
Download the source code as a ZIP file in the green Code button.

## Unzip the ZIP file by running this command (assuming where you saved the ZIP file)
```bash
unzip ~/Downloads/PiCalc-main.zip
```

## Move to the directory of the unzipped file (e.g. PiCalc-main)
```bash
cd ~/Downloads/PiCalc-main
```

## Install required dependencies (either using requirements.txt or manually)
### Using requirements.txt
```bash
python3 -m venv venv &&  source venv/bin/activate && pip install -r requirements.txt
```

### Manually
```bash
sudo apt update && sudo apt install -y python3-pyqt5
```

## Finally run it
```bash
python PiCalc_Main.py
```
You are finished with installing!



