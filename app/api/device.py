"""设备控制API"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any
from ..core.database import get_db
from sqlalchemy.orm import Session
from ..core.models import DeviceStatus
import uuid


router = APIRouter(prefix="/api/v1/device", tags=["device"])


class DeviceControl(BaseModel):
    """设备控制模型"""
    pond_id: str
    device_type: str
    device_id: str
    command: str
    parameters: Dict[str, Any] = None


@router.post("/control")
async def control_device(control: DeviceControl, db: Session = Depends(get_db)):
    """控制设备"""
    try:
        # 检查设备是否存在
        existing_device = db.query(DeviceStatus).filter(
            DeviceStatus.device_id == control.device_id
        ).first()
        
        if existing_device:
            # 更新设备状态
            existing_device.status = (control.command == "start")
            existing_device.parameters = control.parameters
        else:
            # 创建新设备状态记录
            new_device = DeviceStatus(
                id=str(uuid.uuid4()),
                pond_id=control.pond_id,
                device_type=control.device_type,
                device_id=control.device_id,
                status=(control.command == "start"),
                parameters=control.parameters
            )
            db.add(new_device)
        
        db.commit()
        
        # 这里可以添加实际的设备控制逻辑
        print(f"控制设备: {control.device_id}, 命令: {control.command}")
        
        return {"status": "success", "message": "设备控制成功"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"设备控制失败: {str(e)}")