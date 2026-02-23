"""预警系统测试模块"""
import pytest
from app.models.alert import AlertSystem


class TestAlertSystem:
    """测试预警系统类"""
    
    def setup_method(self):
        """设置测试环境"""
        self.alert_system = AlertSystem()
    
    def test_initialization(self):
        """测试初始化功能"""
        assert self.alert_system.thresholds is not None
        assert "do_value" in self.alert_system.thresholds
        assert "ph_value" in self.alert_system.thresholds
        assert "ammonia_n" in self.alert_system.thresholds
        assert "water_temp" in self.alert_system.thresholds
        assert "turbidity" in self.alert_system.thresholds
    
    def test_check_threshold_alert_normal(self):
        """测试正常情况下的阈值预警"""
        # 正常数据，不应触发预警
        water_quality_data = {
            "do_value": 7.0,
            "ph_value": 8.0,
            "ammonia_n": 0.2,
            "water_temp": 28.0,
            "turbidity": 5.0
        }
        
        alerts = self.alert_system.check_threshold_alert(water_quality_data)
        assert len(alerts) == 0
    
    def test_check_threshold_alert_abnormal(self):
        """测试异常情况下的阈值预警"""
        # 异常数据，应触发预警
        water_quality_data = {
            "do_value": 4.0,  # 低于最小值
            "ph_value": 9.0,  # 高于最大值
            "ammonia_n": 0.6,  # 高于最大值
            "water_temp": 32.0,  # 高于最大值
            "turbidity": 15.0  # 高于最大值
        }
        
        alerts = self.alert_system.check_threshold_alert(water_quality_data)
        assert len(alerts) > 0
        
        # 验证预警信息包含必要的字段
        for alert in alerts:
            assert "alert_type" in alert
            assert "alert_level" in alert
            assert "message" in alert
            assert "related_param" in alert
            assert "value" in alert
            assert "threshold" in alert
    
    def test_check_trend_alert_insufficient_data(self):
        """测试数据不足时的趋势预警"""
        # 数据不足，不应触发预警
        historical_data = [
            {"do_value": 7.0, "ammonia_n": 0.2}
        ]
        
        alerts = self.alert_system.check_trend_alert(historical_data)
        assert len(alerts) == 0
    
    def test_check_trend_alert_normal(self):
        """测试正常趋势下的趋势预警"""
        # 正常趋势，不应触发预警
        historical_data = [
            {"do_value": 7.0, "ammonia_n": 0.2},
            {"do_value": 7.1, "ammonia_n": 0.21},
            {"do_value": 7.0, "ammonia_n": 0.2}
        ]
        
        alerts = self.alert_system.check_trend_alert(historical_data)
        assert len(alerts) == 0
    
    def test_check_trend_alert_abnormal(self):
        """测试异常趋势下的趋势预警"""
        # 异常趋势，应触发预警
        historical_data = [
            {"do_value": 7.0, "ammonia_n": 0.2},
            {"do_value": 6.0, "ammonia_n": 0.3},
            {"do_value": 5.0, "ammonia_n": 0.4}
        ]
        
        alerts = self.alert_system.check_trend_alert(historical_data)
        assert len(alerts) > 0
    
    def test_check_intelligent_alert_insufficient_data(self):
        """测试数据不足时的智能预警"""
        # 数据不足，不应触发预警
        current_data = {"do_value": 5.5}
        historical_data = [
            {"do_value": 6.0},
            {"do_value": 5.8},
            {"do_value": 5.6}
        ]
        
        alerts = self.alert_system.check_intelligent_alert(current_data, historical_data)
        assert len(alerts) == 0
    
    def test_check_intelligent_alert_normal(self):
        """测试正常情况下的智能预警"""
        # 正常情况，不应触发预警
        current_data = {"do_value": 7.0}
        historical_data = [
            {"do_value": 6.8},
            {"do_value": 6.9},
            {"do_value": 7.0},
            {"do_value": 7.1},
            {"do_value": 7.0}
        ]
        
        alerts = self.alert_system.check_intelligent_alert(current_data, historical_data)
        assert len(alerts) == 0
    
    def test_check_intelligent_alert_abnormal(self):
        """测试异常情况下的智能预警"""
        # 异常情况，应触发预警
        current_data = {"do_value": 5.5}
        historical_data = [
            {"do_value": 6.5},
            {"do_value": 6.2},
            {"do_value": 6.0},
            {"do_value": 5.8},
            {"do_value": 5.6}
        ]
        
        alerts = self.alert_system.check_intelligent_alert(current_data, historical_data)
        assert len(alerts) > 0
    
    def test_send_alert(self):
        """测试发送预警功能"""
        alert_data = {
            "alert_type": "threshold",
            "alert_level": "high",
            "message": "溶氧量低于阈值",
            "related_param": "do_value",
            "value": 4.0,
            "threshold": 5.0
        }
        
        result = self.alert_system.send_alert(alert_data)
        assert result["status"] == "success"
        assert result["message"] == "预警发送成功"
        assert result["alert"] == alert_data