"""数字孪生体模块"""
import time
import random
from dataclasses import dataclass, field


@dataclass
class AquacultureDigitalTwin:
    """水产养殖池数字孪生体"""
    # 基础属性
    pond_id: str
    name: str
    area: float
    culture_type: str
    rated_do: float
    rated_ph: float
    
    # 动态状态
    water_temp: float = 28.0
    do_value: float = 7.0
    ph_value: float = 8.0
    ammonia_n: float = 0.1
    turbidity: float = 5.0
    salinity: float = 15.0
    nitrite: float = 0.05
    nitrate: float = 0.5
    feeding_amount: float = 0.0
    survival_rate: float = 95.0
    aerator_status: bool = False
    update_timestamp: float = field(default_factory=time.time)

    def update_state(self, **kwargs):
        """更新孪生体状态"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.update_timestamp = time.time()
        # 同步存活率
        if self.ammonia_n > 0.5 or self.do_value < 5.0:
            self.survival_rate = max(80.0, self.survival_rate - 0.5)
        return self

    def simulate_physical_data(self):
        """模拟物理数据变化"""
        if self.aerator_status:
            # 增氧机开启
            self.do_value = min(10.0, self.do_value + random.uniform(0.05, 0.15))
            self.water_temp = max(25.0, self.water_temp - random.uniform(0.02, 0.08))
            self.ammonia_n = max(0.05, self.ammonia_n - random.uniform(0.005, 0.01))
        else:
            # 增氧机关闭
            self.do_value = max(4.0, self.do_value - random.uniform(0.08, 0.18))
            self.water_temp = min(32.0, self.water_temp + random.uniform(0.03, 0.1))
            self.ammonia_n = min(1.0, self.ammonia_n + random.uniform(0.005, 0.015))
        
        # pH值随机波动
        self.ph_value = max(7.0, min(9.0, self.ph_value + random.uniform(-0.05, 0.05)))
        # 浊度随机波动
        self.turbidity = max(1.0, min(20.0, self.turbidity + random.uniform(-0.2, 0.2)))
        # 投喂后氨氮小幅上升
        if self.feeding_amount > 0:
            self.ammonia_n = min(1.0, self.ammonia_n + self.feeding_amount * 0.001)
        
        self.update_timestamp = time.time()
        return self

    def get_water_health_score(self):
        """计算水质健康度"""
        # 溶氧得分
        do_score = 100 if 5.0 <= self.do_value <= 10.0 else max(0, 100 - (5.0 - self.do_value)*20 if self.do_value <5 else 100 - (self.do_value-10)*5)
        # pH得分
        ph_score = 100 if 7.5 <= self.ph_value <= 8.5 else max(0, 100 - abs(self.ph_value - 8.0)*20)
        # 氨氮得分
        ammonia_score = 100 if self.ammonia_n <= 0.5 else max(0, 100 - (self.ammonia_n - 0.5)*40)
        # 水温得分
        temp_score = 100 if 25.0 <= self.water_temp <= 30.0 else max(0, 100 - abs(self.water_temp - 28.0)*10)
        # 浊度得分
        turbidity_score = 100 if 1.0 <= self.turbidity <= 10.0 else max(0, 100 - abs(self.turbidity - 5.0)*5)
        
        return round((do_score + ph_score + ammonia_score + temp_score + turbidity_score) / 5, 1)

    def predict_water_quality(self, hours=24):
        """预测未来水质"""
        predictions = []
        current_state = self.__dict__.copy()
        
        for hour in range(hours):
            # 简单预测模型
            prediction = {
                "hour": hour,
                "water_temp": current_state["water_temp"] + random.uniform(-0.2, 0.2),
                "do_value": current_state["do_value"] + (0.1 if current_state["aerator_status"] else -0.1),
                "ph_value": current_state["ph_value"] + random.uniform(-0.05, 0.05),
                "ammonia_n": current_state["ammonia_n"] + (0.01 if hour % 6 == 0 else 0.005)
            }
            predictions.append(prediction)
            
            # 更新当前状态
            current_state.update(prediction)
        
        return predictions