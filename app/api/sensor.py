"""传感器数据API"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any
from ..core.database import get_db
from sqlalchemy.orm import Session
from ..core.models import WaterQuality
import uuid


router = APIRouter(prefix="/api/v1/sensor", tags=["sensor"])


class SensorData(BaseModel):
    """传感器数据模型"""
    pond_id: str
    timestamp: str
    data: Dict[str, float]


@router.post("/data")
async def receive_sensor_data(data: SensorData, db: Session = Depends(get_db)):
    """接收传感器数据"""
    try:
        # 处理数据，写入正式表
        water_quality = WaterQuality(
            id=str(uuid.uuid4()),
            pond_id=data.pond_id,
            water_temp=data.data.get("water_temp", 0),
            do_value=data.data.get("do_value", 0),
            ph_value=data.data.get("ph_value", 0),
            ammonia_n=data.data.get("ammonia_n", 0),
            turbidity=data.data.get("turbidity"),
            salinity=data.data.get("salinity"),
            nitrite=data.data.get("nitrite"),
            nitrate=data.data.get("nitrate")
        )
        
        db.add(water_quality)
        db.commit()
        db.refresh(water_quality)
        
        return {"status": "success", "message": "数据接收成功"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"数据处理失败: {str(e)}")