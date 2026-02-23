"""系统测试脚本"""
import json
import requests
import time


def test_sensor_data():
    """测试传感器数据API"""
    url = "http://localhost:8000/api/v1/sensor/data"
    data = {
        "pond_id": "12345678-1234-5678-1234-567812345678",
        "timestamp": "2026-02-16T10:00:00",
        "data": {
            "water_temp": 28.5,
            "do_value": 7.2,
            "ph_value": 8.1,
            "ammonia_n": 0.2,
            "turbidity": 5.5,
            "salinity": 15.2,
            "nitrite": 0.06,
            "nitrate": 0.5
        }
    }
    
    response = requests.post(url, json=data)
    print(f"传感器数据测试: {response.status_code} - {response.json()}")


def test_device_control():
    """测试设备控制API"""
    url = "http://localhost:8000/api/v1/device/control"
    data = {
        "pond_id": "12345678-1234-5678-1234-567812345678",
        "device_type": "aerator",
        "device_id": "AER001",
        "command": "start",
        "parameters": {
            "power": 1000,
            "duration": 3600
        }
    }
    
    response = requests.post(url, json=data)
    print(f"设备控制测试: {response.status_code} - {response.json()}")


def test_create_pond():
    """测试创建养殖池API"""
    url = "http://localhost:8000/api/v1/twin/pond"
    data = {
        "name": "测试养殖池",
        "area": 500.0,
        "culture_type": "南美白对虾",
        "rated_do": 7.5,
        "rated_ph": 8.0
    }
    
    response = requests.post(url, json=data)
    print(f"创建养殖池测试: {response.status_code} - {response.json()}")
    return response.json().get("data", {}).get("pond_id")


def test_get_pond(pond_id):
    """测试获取养殖池API"""
    url = f"http://localhost:8000/api/v1/twin/pond/{pond_id}"
    response = requests.get(url)
    print(f"获取养殖池测试: {response.status_code} - {response.json()}")


def test_get_alerts():
    """测试获取预警API"""
    url = "http://localhost:8000/api/v1/alert"
    response = requests.get(url)
    print(f"获取预警测试: {response.status_code} - {response.json()}")


def test_get_water_quality_analysis(pond_id):
    """测试获取水质分析API"""
    url = f"http://localhost:8000/api/v1/analytics/water_quality?pond_id={pond_id}"
    response = requests.get(url)
    print(f"获取水质分析测试: {response.status_code} - {response.json()}")


def test_get_water_quality_prediction(pond_id):
    """测试获取水质预测API"""
    url = f"http://localhost:8000/api/v1/analytics/prediction?pond_id={pond_id}&hours=24"
    response = requests.get(url)
    print(f"获取水质预测测试: {response.status_code} - {response.json()}")


def test_health_check():
    """测试健康检查"""
    url = "http://localhost:8000/health"
    response = requests.get(url)
    print(f"健康检查测试: {response.status_code} - {response.json()}")


def test_root():
    """测试根路径"""
    url = "http://localhost:8000/"
    response = requests.get(url)
    print(f"根路径测试: {response.status_code} - {response.json()}")


if __name__ == "__main__":
    print("开始测试水产养殖数字孪生系统...")
    time.sleep(2)  # 等待服务启动
    
    # 测试基础功能
    test_health_check()
    test_root()
    
    # 测试养殖池管理
    pond_id = test_create_pond()
    if pond_id:
        test_get_pond(pond_id)
        test_get_water_quality_analysis(pond_id)
        test_get_water_quality_prediction(pond_id)
    
    # 测试传感器和设备
    test_sensor_data()
    test_device_control()
    
    # 测试预警
    test_get_alerts()
    
    print("测试完成！")
