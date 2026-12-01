# VlogPilot
VlogPilot is an accessible camera mount for wheelchair users. Using a Raspberry Pi Pico 2W, it serves a simple webpage and uses web protocols to control two servos for two axes of rotation. 

Code is written in [MicroPython](https://micropython.org/).

# Physical Components
- Raspberry Pi Pico 2 W - [Datasheet](https://pip-assets.raspberrypi.com/categories/1088-raspberry-pi-pico-2-w/documents/RP-008304-DS-3-pico-2-w-datasheet.pdf)
- 2 * MG996R High Torque Servo - [Store Page](https://www.pishop.ca/product/mg996r-high-torque-servo/) • [Datasheet](https://www.handsontec.com/dataspecs/motor_fan/MG996R.pdf)
    - Note that we hacked one of the (normally 180-degree) servos to behave as a 360 degree servo. It wasn't done perfectly, so some of the PWM commands deviate from standard values for this servo.
- L7805CV 5V Linear Voltage Regulator - [Store Page](https://www.digikey.ca/en/products/detail/stmicroelectronics/L7805CV/585964) • [Datasheet](https://www.st.com/content/ccc/resource/technical/document/datasheet/41/4f/b3/b0/12/d4/47/88/CD00000444.pdf/files/CD00000444.pdf/jcr:content/translations/en.CD00000444.pdf)

# Repo Strucutre
Each prototype of this system is on a separate branch. This preserves a good edit trail of each of our attempts. 
- [`main`](https://github.com/ben-rainer/VlogPilot) - The code intended to be loaded onto a microcontroller
- [`proto-1`](https://github.com/ben-rainer/VlogPilot/tree/proto-1) - First prototype for turning on/off an LED
- [`proto-2`](https://github.com/ben-rainer/VlogPilot/tree/proto-2) - Second prototype for controlling dual servo motors
- [`proto-3`](https://github.com/ben-rainer/VlogPilot/tree/proto-2) - Controlling dual servo motors with a bare-bones UI

# Repo Setup
If you intend to obtain the code or modify the repo, follow these steps:

1. Clone the repo to your local machine
2. Open the repository in Visual Studio Code. You should see a popup asking you to install recommended extensions.
    1. It's acceptable to use another IDE, but no guarantees that the appropriate extensions are available
3. Verify that MicroPico and the Python Development Kit are installed

# Installation
To flash this program to a microcontroller, you must first prep the board with the one-time setup. Afterwards, the code can be updated at any point.

This code has only been tested on a Raspberry Pi Pico 2W, although the Pico W or any other board that supports MicroPython and wireless capabilities would work.

### Preparing the Board (One-Time)
1. Unplug the board from any external power sources, including batteries or servos (which may induce backcurrent). 
2. To your computer, download the [official MicroPython firmware](https://micropython.org/download/RPI_PICO2_W/) `.uf2` file. It is available for the chosen board under the Firmware heading. Make sure you are installing the latest version.
3. Hold down the BOOTSEL button on the board and connect it to your computer via USB. The board should appear as an external storage drive named RPI2350. **NOTE:** The board's COM port can only be occupied by one program at a time. You may need to close VS Code, Thonny, Arduino IDE or any other program that may connect to your board to see the drive.
4. Move the `.uf2` firmware file into the board's storage. The board should reboot and no longer display the file or no longer be active as an external storage drive. This means you've successfully installed MicroPython. 
5. The scripts contained within this repository use the [MicroDot library](https://microdot.readthedocs.io/en/latest/), which needs to be installed separately via the VS Code MicroPico extension. Disconnect your board, open the repo in VS Code and then reconnect the board. You should see a terminal window with an indicator that the board is connected and showing the appropriate MicroPython version.
6. Using the Board Filesystem feature in VS Code, add the provided `microdot.mpy` file to the board's filesystem.
7. Reboot (unplug and replug) the board

### Loading the code (each time)
Once the above setup has been done for a board, congrats! You can now run the provided code in `main.py`. When the board starts (and notably **isn't occupied by a COM port over USB**), it will search for a file with this name in its filesystem and execute it. To update the code, you simply need to replace this file.

1. Always ensure the board is disconnected from any power sources (servos, batteries) before you start. USB is considered a power source, and you may suffer unfortunate electrical consequences if the board gets powered from multiple sources.
2. In VS Code, make the desired changes to `main.py`. It is recommended to commit these changes to this repository immediately.
3. Right-click the `main.py` file in the VS Code file explorer and select **MicroPico > Upload File to Board**
4. Close VS Code, unplug the board, and connect it to a power source again. The code should execute.

If you are changing the interface, make sure the HTML passed into the string is minified using a HTML/CSS/JS minifier. I recommend [this one](https://www.minifier.org/html-minifier) with the option "Decode Entity Characters" turned off (so that the file can remain in UTF-8 encoding).

# Dependancies
- We use the MicroPython standard library, including the `network`, `time`, `uasyncio` and `machine` libraries.
- Additionally, we use a compiled version of [Microdot](https://microdot.readthedocs.io/en/latest/) (included in this repo) for simple web server hosting.