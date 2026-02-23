"""MQTT客户端模块"""
import paho.mqtt.client as mqtt
import json
from typing import Callable, Optional


class MqttClient:
    """MQTT客户端"""
    def __init__(self, broker: str, port: int, username: Optional[str] = None, password: Optional[str] = None):
        """初始化MQTT客户端"""
        self.broker = broker
        self.port = port
        self.username = username
        self.password = password
        self.client = mqtt.Client()
        self.message_callback = None
        
        # 设置认证信息
        if username and password:
            self.client.username_pw_set(username, password)
        
        # 设置回调函数
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def on_connect(self, client, userdata, flags, rc):
        """连接回调"""
        if rc == 0:
            print("MQTT连接成功")
        else:
            print(f"MQTT连接失败，错误码: {rc}")

    def on_message(self, client, userdata, msg):
        """消息回调"""
        try:
            payload = json.loads(msg.payload.decode())
            if self.message_callback:
                self.message_callback(msg.topic, payload)
        except Exception as e:
            print(f"消息处理失败: {e}")

    def connect(self):
        """连接到MQTT broker"""
        self.client.connect(self.broker, self.port, 60)
        self.client.loop_start()

    def disconnect(self):
        """断开MQTT连接"""
        self.client.loop_stop()
        self.client.disconnect()

    def subscribe(self, topic: str, qos: int = 1):
        """订阅主题"""
        self.client.subscribe(topic, qos)

    def publish(self, topic: str, message: dict, qos: int = 1):
        """发布消息"""
        payload = json.dumps(message)
        self.client.publish(topic, payload, qos)

    def set_message_callback(self, callback: Callable[[str, dict], None]):
        """设置消息回调函数"""
        self.message_callback = callback