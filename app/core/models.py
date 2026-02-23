"""数据模型模块"""
from sqlalchemy import Column, String, Float, Boolean, ForeignKey, DateTime, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from .database import Base


class Pond(Base):
    """养殖池模型"""
    __tablename__ = "ponds"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    area = Column(Float, nullable=False)
    culture_type = Column(String(100), nullable=False)
    rated_do = Column(Float, nullable=False)
    rated_ph = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 关系
    water_qualities = relationship("WaterQuality", back_populates="pond")
    device_statuses = relationship("DeviceStatus", back_populates="pond")
    alerts = relationship("Alert", back_populates="pond")


class WaterQuality(Base):
    """水质数据模型"""
    __tablename__ = "water_qualities"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pond_id = Column(String(36), ForeignKey("ponds.id"), nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    water_temp = Column(Float, nullable=False)
    do_value = Column(Float, nullable=False)
    ph_value = Column(Float, nullable=False)
    ammonia_n = Column(Float, nullable=False)
    turbidity = Column(Float, nullable=True)
    salinity = Column(Float, nullable=True)
    nitrite = Column(Float, nullable=True)
    nitrate = Column(Float, nullable=True)
    
    # 关系
    pond = relationship("Pond", back_populates="water_qualities")


class DeviceStatus(Base):
    """设备状态模型"""
    __tablename__ = "device_statuses"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pond_id = Column(String(36), ForeignKey("ponds.id"), nullable=False)
    device_type = Column(String(50), nullable=False)
    device_id = Column(String(100), nullable=False)
    status = Column(Boolean, nullable=False)
    parameters = Column(JSON, nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 关系
    pond = relationship("Pond", back_populates="device_statuses")


class Alert(Base):
    """预警记录模型"""
    __tablename__ = "alerts"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pond_id = Column(String(36), ForeignKey("ponds.id"), nullable=False)
    alert_type = Column(String(50), nullable=False)
    alert_level = Column(String(20), nullable=False)
    message = Column(String(500), nullable=False)
    related_param = Column(String(50), nullable=False)
    value = Column(Float, nullable=False)
    threshold = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed = Column(Boolean, default=False)
    processed_at = Column(DateTime(timezone=True), nullable=True)
    
    # 关系
    pond = relationship("Pond", back_populates="alerts")


class DataBuffer(Base):
    """数据缓冲模型（使用UNLOGGED表提高性能）"""
    __tablename__ = "data_buffer"
    
    # 暂时注释掉 UNLOGGED 表的设置，避免启动错误
    # __table_args__ = (
    #     {'postgresql_unlogged': True},
    # )
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pond_id = Column(String(36), nullable=False)
    data_type = Column(String(50), nullable=False)  # sensor, device, etc.
    data = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed = Column(Boolean, default=False)