"""预警系统模块"""
from dataclasses import dataclass
from typing import List, Dict, Optional


@dataclass
class AlertSystem:
    """预警系统"""
    # 预警阈值配置
    thresholds: Dict[str, Dict[str, float]] = None
    
    def __post_init__(self):
        """初始化预警阈值"""
        if self.thresholds is None:
            self.thresholds = {
                "do_value": {"min": 5.0, "max": 10.0},
                "ph_value": {"min": 7.5, "max": 8.5},
                "ammonia_n": {"min": 0.0, "max": 0.5},
                "water_temp": {"min": 25.0, "max": 30.0},
                "turbidity": {"min": 1.0, "max": 10.0}
            }

    def check_threshold_alert(self, water_quality_data: Dict[str, float]) -> List[Dict]:
        """阈值预警"""
        alerts = []
        
        for param, value in water_quality_data.items():
            if param in self.thresholds:
                threshold = self.thresholds[param]
                if value < threshold["min"]:
                    alerts.append({
                        "alert_type": "threshold",
                        "alert_level": "high",
                        "message": f"{param}低于阈值",
                        "related_param": param,
                        "value": value,
                        "threshold": threshold["min"]
                    })
                elif value > threshold["max"]:
                    alerts.append({
                        "alert_type": "threshold",
                        "alert_level": "high",
                        "message": f"{param}高于阈值",
                        "related_param": param,
                        "value": value,
                        "threshold": threshold["max"]
                    })
        
        return alerts

    def check_trend_alert(self, historical_data: List[Dict[str, float]]) -> List[Dict]:
        """趋势预警"""
        alerts = []
        
        if len(historical_data) < 3:
            return alerts
        
        # 检查溶氧趋势
        do_values = [data.get("do_value", 0) for data in historical_data]
        if len(do_values) >= 3:
            do_trend = do_values[-1] - do_values[0]
            if do_trend < -1.0:
                alerts.append({
                    "alert_type": "trend",
                    "alert_level": "medium",
                    "message": "溶氧量持续下降",
                    "related_param": "do_value",
                    "value": do_values[-1],
                    "threshold": "下降趋势"
                })
        
        # 检查氨氮趋势
        ammonia_values = [data.get("ammonia_n", 0) for data in historical_data]
        if len(ammonia_values) >= 3:
            ammonia_trend = ammonia_values[-1] - ammonia_values[0]
            if ammonia_trend > 0.2:
                alerts.append({
                    "alert_type": "trend",
                    "alert_level": "medium",
                    "message": "氨氮含量持续上升",
                    "related_param": "ammonia_n",
                    "value": ammonia_values[-1],
                    "threshold": "上升趋势"
                })
        
        return alerts

    def check_intelligent_alert(self, current_data: Dict[str, float], historical_data: List[Dict[str, float]]) -> List[Dict]:
        """智能预警"""
        alerts = []
        
        # 这里可以集成机器学习模型进行预测
        # 简单实现：基于当前值和历史趋势
        if len(historical_data) >= 5:
            # 检查溶氧预测
            do_values = [data.get("do_value", 0) for data in historical_data]
            do_avg = sum(do_values) / len(do_values)
            do_current = current_data.get("do_value", 0)
            
            if do_current < 6.0 and do_current < do_avg:
                alerts.append({
                    "alert_type": "intelligent",
                    "alert_level": "high",
                    "message": "预测溶氧量可能继续下降",
                    "related_param": "do_value",
                    "value": do_current,
                    "threshold": "预测预警"
                })
        
        return alerts

    def send_alert(self, alert_data: Dict) -> Dict:
        """发送预警"""
        # 这里可以实现预警的发送逻辑，如短信、邮件、APP推送等
        print(f"发送预警: {alert_data['message']} - 级别: {alert_data['alert_level']}")
        return {
            "status": "success",
            "message": "预警发送成功",
            "alert": alert_data
        }