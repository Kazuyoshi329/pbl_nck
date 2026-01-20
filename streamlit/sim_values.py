from flask import Flask, request, jsonify
import random
from datetime import datetime, timedelta

app = Flask(__name__)

# 存储历史数据以供曲线显示（模拟内存数据库）
history_data = {
    "new": [],
    "sensor_02": [],
    "sensor_03": []
}


def add_mock_point(device_name):
    """向内存添加一个随机点"""
    val = random.randint(1800, 2100)
    time_str = datetime.utcnow().isoformat() + "Z"
    new_point = {
        "deviceId": 7,
        "deviceName": device_name,
        "accessType": 1,
        "sensorType": 260,
        "time": time_str,
        "values": [val]
    }
    history_data[device_name].append(new_point)
    # 只保留最近的20条记录
    if len(history_data[device_name]) > 20:
        history_data[device_name].pop(0)


@app.route('/api/v2/device/sensor/value', methods=['GET'])
def get_sensor_value():
    device_name = request.args.get('deviceName', 'new')

    # 每次请求时模拟产生新数据
    add_mock_point(device_name)

    # 返回该设备的所有历史记录（用于绘制曲线）
    return jsonify(history_data.get(device_name, []))


if __name__ == '__main__':
    # 运行在 1880 端口以匹配你的 URL
    print("🛠 模拟 API 服务器运行中：http://localhost:1880")
    app.run(host='0.0.0.0', port=1880)