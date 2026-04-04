# main.py
# main.py
import serial
import time
import sys

# ------------------------
# Parameters
# ------------------------
BAUD_RATE = 115200
READ_INTERVAL = 2       # seconds
SIGNIFICANT_CHANGE = 1  # Minimum AQI change to print
MOVING_AVG_WINDOW = 5
AQI_THRESHOLD = 150


def control_fan(aqi_value):
    if aqi_value > AQI_THRESHOLD:
        print("Fan ON")
    else:
        print("Fan OFF")


aqi_history = []

def smooth_aqi(new_value):
    aqi_history.append(new_value)
    if len(aqi_history) > MOVING_AVG_WINDOW:
        aqi_history.pop(0)
    return sum(aqi_history) / len(aqi_history)


def detect_serial_port():
    import serial.tools.list_ports
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if "USB" in port.description or "COM" in port.device:
            return port.device
    return None

SERIAL_PORT = detect_serial_port()
if SERIAL_PORT is None:
    print("ESP32 not detected. Check the USB connection.")
    sys.exit(1)

print(f"Using serial port: {SERIAL_PORT}")


try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=2)
    time.sleep(2)  # Wait for ESP32 to reset
except Exception as e:
    print("Error opening serial port:", e)
    sys.exit(1)


last_aqi = None

print("Reading data from ESP32...\n")
while True:
    try:
        line = ser.readline().decode('utf-8').strip()
        if not line:
            continue

        try:
            temp, hum, mq135 = map(float, line.split(','))
        except ValueError:
            print("Data parsing error: ", line)
            continue

        
        aqi = mq135 / 5.0
        smoothed_aqi = smooth_aqi(aqi)

        # Determine AQI status
        if smoothed_aqi <= 50:
            status = "Good"
            action = "No precautions needed"
        elif smoothed_aqi <= 100:
            status = "Moderate"
            action = "Sensitive people reduce outdoor activity"
        elif smoothed_aqi <= 150:
            status = "Unhealthy for Sensitive Groups"
            action = "Limit outdoor activity"
        elif smoothed_aqi <= 200:
            status = "Unhealthy"
            action = "Reduce outdoor exposure"
        elif smoothed_aqi <= 300:
            status = "Very Unhealthy"
            action = "Avoid outdoor exposure"
        else:
            status = "Hazardous"
            action = "Stay indoors"

        # Print only if AQI changed significantly
        if last_aqi is None or abs(smoothed_aqi - last_aqi) >= SIGNIFICANT_CHANGE:
            print(f"Temp: {temp:.2f}°C, Humidity: {hum:.2f}%")
            print(f"MQ135: {mq135}, Smoothed AQI: {smoothed_aqi:.2f}")
            print(f"Status: {status} → {action}")
            print("-"*50)
            last_aqi = smoothed_aqi

        # Fan control (placeholder)
        control_fan(smoothed_aqi)

        time.sleep(READ_INTERVAL)

    except KeyboardInterrupt:
        print("Exiting...")
        ser.close()
        break
    except Exception as e:
        print("Error:", e)
        