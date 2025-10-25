from flask import Flask, request, jsonify
import serial
import time
from datetime import datetime
import RPi.GPIO as GPIO  

app = Flask(__name__)

SERIAL_PORT = '/dev/ttyACM0'
BAUD_RATE = 9600
TIMEOUT = 2

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=TIMEOUT)
except serial.SerialException:
    ser = None
    print("⚠️ Could not open serial port. Check connection.")


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def send_command(cmd):
    if ser is None:
        log("Serial not connected.")
        return "SERIAL_ERROR"
    try:
        ser.write((cmd + '\n').encode())
        time.sleep(1)
        response = ser.readline().decode().strip()
        log(f"Nano says: {response}")
        return response
    except Exception as e:
        log(f"Serial error: {e}")
        return f"ERROR:{str(e)}"


MOTOR_PIN = 17  
GPIO.setmode(GPIO.BCM)
GPIO.setup(MOTOR_PIN, GPIO.OUT)

GPIO.output(MOTOR_PIN, GPIO.HIGH)  

@app.route('/motor', methods=['POST'])
def control_motor():
    data = request.get_json()
    cmd = data.get("command", "").upper()
    if cmd == "ON":
        GPIO.output(MOTOR_PIN, GPIO.LOW)  # LOW = ON
        log("Motor turned ON")
        return jsonify({"status": "MOTOR_ON"})
    elif cmd == "OFF":
        GPIO.output(MOTOR_PIN, GPIO.HIGH)  # HIGH = OFF
        log("Motor turned OFF")
        return jsonify({"status": "MOTOR_OFF"})
    return jsonify({"error": "Invalid command"}), 400


@app.route('/led', methods=['POST'])
def control_led():
    data = request.get_json()
    cmd = data.get("command", "").upper()
    if cmd in ["ON", "OFF"]:
        status = send_command(cmd)
        return jsonify({"status": status})
    return jsonify({"error": "Invalid command"}), 400


@app.route('/temperature', methods=['GET'])
def get_temperature():
    status = send_command("TEMP")
    if status.startswith("TEMP:"):
        temp_value = status.split(":")[1]
        return jsonify({"temperature": temp_value})
    elif status == "TEMP_ERROR":
        return jsonify({"error": "Sensor read failed"}), 500
    else:
        return jsonify({"error": "Unexpected response", "status": status}), 500

@app.route('/', methods=['GET'])
def health():
    return jsonify({"status": "Server is running"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)