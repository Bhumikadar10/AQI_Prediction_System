from flask import Flask, jsonify
import serial, time, threading
import predictor  


BAUD_RATE = 115200
MOVING_AVG_WINDOW = 5


SERIAL_PORT = "COM5"


try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2)
    time.sleep(2)  # wait for ESP32 reset
except Exception as e:
    print("Serial open error:", e)
    ser = None


latest_data = {
    "temp": 0.0,
    "humidity": 0.0,
    "mq135": 0.0,
    "aqi": 0.0,
    "status": "Good",
    "action": "No precautions needed"
}

aqi_history = []

def smooth_aqi(new_value):
    aqi_history.append(new_value)
    if len(aqi_history) > MOVING_AVG_WINDOW:
        aqi_history.pop(0)
    return sum(aqi_history) / len(aqi_history)


def read_serial_continuous():
    global latest_data
    if ser is None:
        return
    while True:
        try:
            line = ser.readline().decode('utf-8').strip()
            if not line:
                continue
            try:
                temp, hum, mq135 = map(float, line.split(','))
            except ValueError:
                continue

            aqi = mq135 / 5.0
            smoothed_aqi = smooth_aqi(aqi)
            status, action = predictor.classify_aqi(smoothed_aqi)

            latest_data = {
                "temp": temp,
                "humidity": hum,
                "mq135": mq135,
                "aqi": smoothed_aqi,
                "status": status,
                "action": action
            }
        except Exception as e:
            print("Serial read error:", e)
            time.sleep(1)


threading.Thread(target=read_serial_continuous, daemon=True).start()

app = Flask(__name__)

@app.route("/get_aqi")
def get_aqi():
    return jsonify(latest_data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)