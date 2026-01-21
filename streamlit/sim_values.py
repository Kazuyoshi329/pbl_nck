import requests
from flask import Flask, jsonify
from datetime import datetime

app = Flask(__name__)

REAL_SENSOR_URL = "http://192.168.137.169:1880/api/v1/device/sensor/value?deviceName=old&sensorType=260&accessType=1"

history_data = []

def fetch_real_sensor_data():
    global history_data
    try:
        response = requests.get(REAL_SENSOR_URL, timeout=5)
        response.raise_for_status()
        sensor_json = response.json()

        print(f"実際のデータ -> {sensor_json}")

        if sensor_json and isinstance(sensor_json, list) and len(sensor_json) > 0:
            device_info = sensor_json[0]
            
            values = device_info.get("values", [])
            
            if values and len(values) > 0:
                distance = values[0]
                sensor_time = device_info.get("time")

                new_point = {
                    "time": sensor_time,
                    "values": [float(distance)] 
                }
                history_data.append(new_point)
                
                if len(history_data) > 100:
                    history_data.pop(0)
                
                print(f"成功: {distance}mm")
                return

        print("DEBUG: 形式が異なる")
    except Exception as e:
        print(f"DEBUG: 接続失敗: {e}")

@app.route('/api/v1/device/sensor/value', methods=['GET'])
def get_sensor_value():
    fetch_real_sensor_data()
    return jsonify(history_data)

if __name__ == '__main__':
    print("起動中 (Port: 5000)")
    app.run(host='0.0.0.0', port=5000)