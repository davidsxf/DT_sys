"""数字孪生体测试模块"""
import pytest
from app.models.twin import AquacultureDigitalTwin


class TestAquacultureDigitalTwin:
    """测试水产养殖数字孪生体类"""
    
    def setup_method(self):
        """设置测试环境"""
        self.twin = AquacultureDigitalTwin(
            pond_id="test_pond",
            name="测试养殖池",
            area=500.0,
            culture_type="南美白对虾",
            rated_do=7.5,
            rated_ph=8.0
        )
    
    def test_initialization(self):
        """测试初始化功能"""
        assert self.twin.pond_id == "test_pond"
        assert self.twin.name == "测试养殖池"
        assert self.twin.area == 500.0
        assert self.twin.culture_type == "南美白对虾"
        assert self.twin.rated_do == 7.5
        assert self.twin.rated_ph == 8.0
        assert self.twin.water_temp == 28.0
        assert self.twin.do_value == 7.0
        assert self.twin.ph_value == 8.0
        assert self.twin.ammonia_n == 0.1
    
    def test_update_state(self):
        """测试状态更新功能"""
        # 更新部分状态
        updated_twin = self.twin.update_state(
            water_temp=29.0,
            do_value=8.0,
            aerator_status=True
        )
        
        assert updated_twin.water_temp == 29.0
        assert updated_twin.do_value == 8.0
        assert updated_twin.aerator_status == True
    
    def test_simulate_physical_data(self):
        """测试物理数据模拟功能"""
        # 记录初始状态
        initial_do = self.twin.do_value
        initial_temp = self.twin.water_temp
        initial_ammonia = self.twin.ammonia_n
        
        # 模拟数据变化
        self.twin.simulate_physical_data()
        
        # 验证状态发生了变化
        assert self.twin.do_value != initial_do
        assert self.twin.water_temp != initial_temp
        assert self.twin.ammonia_n != initial_ammonia
    
    def test_get_water_health_score(self):
        """测试水质健康度计算功能"""
        # 测试正常情况下的健康度
        score = self.twin.get_water_health_score()
        assert isinstance(score, float)
        assert 0 <= score <= 100
        
        # 测试异常情况下的健康度
        self.twin.update_state(do_value=4.0, ammonia_n=0.6)
        low_score = self.twin.get_water_health_score()
        assert low_score < score  # 异常情况下健康度应该更低
    
    def test_predict_water_quality(self):
        """测试水质预测功能"""
        predictions = self.twin.predict_water_quality(hours=24)
        assert len(predictions) == 24
        
        # 验证每个预测包含必要的字段
        for pred in predictions:
            assert "hour" in pred
            assert "water_temp" in pred
            assert "do_value" in pred
            assert "ph_value" in pred
            assert "ammonia_n" in pred
            assert isinstance(pred["hour"], int)
            assert isinstance(pred["water_temp"], float)
            assert isinstance(pred["do_value"], float)
            assert isinstance(pred["ph_value"], float)
            assert isinstance(pred["ammonia_n"], float)
