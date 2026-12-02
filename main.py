'''
main

VlogPilot's primary module, run on the board.

Written in MicroPython for the Raspberry Pi Pico 2 W.
Uses a MicroDot server running asynchronously so that multiple commands can be run concurrently.
'''

import network
import time
import uasyncio as asyncio
from machine import Pin, PWM

# Import the on-board compiled Microdot library. 
# The error is suppressed in this case.
from microdot import Microdot # type: ignore

time.sleep(2)

# Define the Motor GPIO Pins
m_x = Pin(20, Pin.OUT) # 360deg servo
m_y = Pin(16, Pin.OUT) # 180deg servo

# Motor PWM instances
pwm_x = PWM(m_x, freq=50, duty_u16=32768) # freq 50Hz, duty 50%
pwm_y = PWM(m_y, freq=50, duty_u16=32768)

# Define the end-time holders
# Each axis will stop moving at the specified axis time
deadline_x = -1
deadline_y = -1

ypos = 2200
ydir = None

# Define the indicator LED. We will turn this on when the MicroDot server is successfully defined.
i_led = Pin("LED", Pin.OUT)
i_led.off()

# ----------------------------------------------------
# 1. Setup Wi-Fi Access Point Network (AP Mode)
# ----------------------------------------------------
SSID = "VlogPilot Control"
PASSWORD = "321takeoff"  # Minimum 8 characters for WPA2

# Create a wireless access point with preset SSID and IP settings, then turn it on
ap = network.WLAN(network.AP_IF)
ap.ifconfig(('192.168.4.1', '255.255.255.0', '192.168.4.1', '192.168.4.1'))
ap.config(essid=SSID, password=PASSWORD)
ap.active(True)

# Wait for the access point to become active
while not ap.active():
    time.sleep(0.2)

# Get the Pi's IP address
ip = ap.ifconfig()[0]
print(f"AP Active: '{SSID}'")
print(f"Access Point IP: {ip}")

# The website will be visitable at http://192.168.4.1/ on connected devices.

# ----------------------------------------------------
# 2. Define the Microdot server
# ----------------------------------------------------

app = Microdot()

# When the user requests the webpage located at "/", return this content
# Note the content header at the end of the return statement so the browser interprets it as a webpage and not text.

@app.route('/')
async def index(request):
    return """<!doctype html><html lang=en><meta charset=utf-8><meta content="width=device-width,initial-scale=1" name=viewport><title>VlogPilot Controller</title><style>*{box-sizing:border-box;user-select:none;touch-action:none;-webkit-tap-highlight-color:transparent}body{margin:0;background:#070626;color:#fff;font-family:Arial,sans-serif}main{width:100%;max-width:750px;min-height:100dvh;margin:auto;padding:12px;display:flex;flex-direction:column;justify-content:center;text-align:center}h1{color:#6bc1f7;filter:drop-shadow(2px 2px 3px #606060);margin-bottom:5px;font-size:2.5em}p{color:#ccc5d5}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:15px}button{width:100%;height:clamp(100px,25dvh,200px);border:2px solid #6d6477;border-radius:12px;background:#30366f;color:#fff;font-size:4.5em;cursor:pointer;touch-action:manipulation}button:active{background:#719044}button:focus-visible{outline:3px solid #fff;outline-offset:2px}.stop{background:#9d3939;border-color:#d87b7b;font-size:25px;font-weight:700}.reset{font-size:25px;font-weight:700;color:#1f1830;background:#c398f8;border-color:#5b4379}.empty{visibility:hidden}#status{margin-top:20px;color:#c4d68d;font-size:15px}</style><main><h1>VlogPilot</h1><div class=grid><span></span> <button aria-label="Tilt up" onpointerdown='y("up")' onpointercancel='y("off")' onpointerleave='y("off")' onpointerout='y("off")' onpointerup='y("off")'>&#9650;</button> <span></span> <button aria-label="Rotate left" onpointerdown='x("left")' onpointercancel='x("off")' onpointerleave='x("off")' onpointerout='x("off")' onpointerup='x("off")'>&#9664;</button> <button aria-label="Reset position" onpointerdown=r() class=reset>RESET</button> <button aria-label="Rotate right" onpointerdown='x("right")' onpointercancel='x("off")' onpointerleave='x("off")' onpointerout='x("off")' onpointerup='x("off")'>&#9654;</button> <span></span> <button aria-label="Tilt down" onpointerdown='y("down")' onpointercancel='y("off")' onpointerleave='y("off")' onpointerout='y("off")' onpointerup='y("off")'>&#9660;</button> <span></span></div></main><script>let xs=Date.now(),ys=Date.now();function send(t){fetch("/motor/"+t+"/").catch(()=>{})}function x(t){"off"==t&&500<Date.now()-xs?(xs=Date.now(),send("stopx")):send(t)}function y(t){"off"==t&&500<Date.now()-ys?(ys=Date.now(),send("stopy")):send(t)}function r(){send("reset")}document.querySelectorAll("button").forEach(t=>{t.ontouchstart=t=>{t.preventDefault()}})</script>""", {'Content-Type': 'text/html'}

# Action to do when the motor is moved. We must return some content to the client, so we sent the string 'sent' to indicate that the request was processed
# Defined asynchronously so that other things may happen concurrently.
@app.route('/motor/up/')
async def motorup(request):
    global deadline_y, ydir

    # Update the y axis's deadline
    deadline_y = time.ticks_add(time.ticks_ms(), 7000)

    # Send a PWM to the motor
    # pwm_y.init(freq=50, duty_u16=32768, duty_ns=2300 * 1000) # 90 deg
    ydir = True

    return str(deadline_y)

@app.route('/motor/down/')
async def motordown(request):
    global deadline_y, ydir

    # Update the y axis's deadline
    deadline_y = time.ticks_add(time.ticks_ms(), 7000)

    # Send a PWM to the motor
    # pwm_y.init(freq=50, duty_u16=32768, duty_ns=500 * 1000) # -90 deg
    ydir = False

    return str(deadline_y)

@app.route('/motor/left/')
async def motorleft(request):
    global deadline_x

    # Update the y axis's deadline
    deadline_x = time.ticks_add(time.ticks_ms(), 7000)

    # Send a PWM to the motor
    pwm_x.init(freq=50, duty_u16=32768, duty_ns=1500 * 1000) # 90 deg

    return str(deadline_x)

@app.route('/motor/right/')
async def motorright(request):
    global deadline_x

    # Update the y axis's deadline
    deadline_x = time.ticks_add(time.ticks_ms(), 7000)

    # Send a PWM to the motor
    pwm_x.init(freq=50, duty_u16=32768, duty_ns=1473 * 1000) # -90 deg

    return str(deadline_x)

@app.route('/motor/stopx/')
async def motorstopx(request):
    global deadline_x
    deadline_x = 0

    # Send a PWM to the motor
    pwm_x.init(freq=50, duty_u16=32768, duty_ns=1484 * 1000) # stop

    return str(deadline_x)

@app.route('/motor/stopy/')
async def motorstopy(request):
    global deadline_y, ydir

    if deadline_y != -1: deadline_y = 0
    ydir = None

    # Disable the PWM
    pwm_y.deinit()

    return str(deadline_y)


@app.route('/motor/reset/')
async def reset(request):
    global deadline_x, deadline_y, ydir, ypos

    # Reset deadlines
    deadline_x = 0
    deadline_y = 0

    # Send a PWM to the motor
    # pwm_x.init(freq=50, duty_u16=32768, duty_ns=1484 * 1000) # stop
    # pwm_y.init(freq=50, duty_u16=32768, duty_ns=1500 * 1000) # 0 deg

    await motorstopx(None)
    await motorstopy(None)

    deadline_y = time.ticks_add(time.ticks_ms(), 1000)
    ydir = None
    ypos = 2200

    return 'reset'

async def ticker():
    global deadline_x,deadline_y,ypos,ydir

    while True:
        if deadline_x != -1 and time.ticks_diff(deadline_x, time.ticks_ms()) < 0:
            await motorstopx(None)
            deadline_x = -1

        if deadline_y != -1 and time.ticks_diff(deadline_y, time.ticks_ms()) < 0:
            await motorstopy(None)
            deadline_y = -1
        else:
            if ydir == True and ypos < 2600: ypos += 5
            if ydir == False and ypos > 1900: ypos -= 5

            pwm_y.init(freq=50, duty_u16=32768, duty_ns=ypos * 1000)

        await asyncio.sleep_ms(10)

# Since all routes were defined successfully, light the onboard indicator LED
i_led.on()

async def main():
    asyncio.create_task(ticker())
    await app.start_server(host='0.0.0.0', port=80)

# Asynchronously run the MicroDot app. This should be the last command in the file.
asyncio.run(main())