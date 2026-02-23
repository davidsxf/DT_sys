"""孪生体管理API"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any
from ..core.database import get_db
from sqlalchemy.orm import Session
from ..core.models import Pond
from ..models.twin import AquacultureDigitalTwin
import uuid


router = APIRouter(prefix="/api/v1/twin", tags=["twin"])


class PondCreate(BaseModel):
    """创建养殖池模型"""
    name: str
    area: float
    culture_type: str
    rated_do: float
    rated_ph: float


class PondUpdate(BaseModel):
    """更新养殖池模型"""
    name: str = None
    area: float = None
    culture_type: str = None
    rated_do: float = None
    rated_ph: float = None


@router.post("/pond")
async def create_pond(pond: PondCreate, db: Session = Depends(get_db)):
    """创建养殖池孪生体"""
    try:
        # 创建数据库记录
        db_pond = Pond(
            id=str(uuid.uuid4()),
            name=pond.name,
            area=pond.area,
            culture_type=pond.culture_type,
            rated_do=pond.rated_do,
            rated_ph=pond.rated_ph
        )
        db.add(db_pond)
        db.commit()
        db.refresh(db_pond)
        
        # 创建数字孪生体实例
        twin = AquacultureDigitalTwin(
            pond_id=db_pond.id,
            name=db_pond.name,
            area=db_pond.area,
            culture_type=db_pond.culture_type,
            rated_do=db_pond.rated_do,
            rated_ph=db_pond.rated_ph
        )
        
        return {
            "status": "success",
            "data": {
                "pond_id": db_pond.id,
                "name": db_pond.name,
                "area": db_pond.area,
                "culture_type": db_pond.culture_type,
                "rated_do": db_pond.rated_do,
                "rated_ph": db_pond.rated_ph
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建养殖池失败: {str(e)}")


@router.get("/pond/{pond_id}")
async def get_pond(pond_id: str, db: Session = Depends(get_db)):
    """获取养殖池孪生体状态"""
    try:
        # 从数据库获取养殖池信息
        db_pond = db.query(Pond).filter(Pond.id == pond_id).first()
        if not db_pond:
            raise HTTPException(status_code=404, detail="养殖池不存在")
        
        # 创建数字孪生体实例
        twin = AquacultureDigitalTwin(
            pond_id=db_pond.id,
            name=db_pond.name,
            area=db_pond.area,
            culture_type=db_pond.culture_type,
            rated_do=db_pond.rated_do,
            rated_ph=db_pond.rated_ph
        )
        
        # 模拟一些动态数据
        twin.simulate_physical_data()
        
        return {
            "status": "success",
            "data": {
                "pond_id": db_pond.id,
                "name": db_pond.name,
                "area": db_pond.area,
                "culture_type": db_pond.culture_type,
                "rated_do": db_pond.rated_do,
                "rated_ph": db_pond.rated_ph,
                "water_temp": twin.water_temp,
                "do_value": twin.do_value,
                "ph_value": twin.ph_value,
                "ammonia_n": twin.ammonia_n,
                "turbidity": twin.turbidity,
                "salinity": twin.salinity,
                "water_health_score": twin.get_water_health_score(),
                "survival_rate": twin.survival_rate
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取养殖池状态失败: {str(e)}")


@router.put("/pond/{pond_id}")
async def update_pond(pond_id: str, pond_update: PondUpdate, db: Session = Depends(get_db)):
    """更新养殖池孪生体参数"""
    try:
        # 从数据库获取养殖池信息
        db_pond = db.query(Pond).filter(Pond.id == pond_id).first()
        if not db_pond:
            raise HTTPException(status_code=404, detail="养殖池不存在")
        
        # 更新字段
        update_data = pond_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_pond, key, value)
        
        db.commit()
        db.refresh(db_pond)
        
        return {
            "status": "success",
            "message": "参数更新成功"
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新养殖池参数失败: {str(e)}")


@router.delete("/pond/{pond_id}")
async def delete_pond(pond_id: str, db: Session = Depends(get_db)):
    """删除养殖池孪生体"""
    try:
        # 从数据库获取养殖池信息
        db_pond = db.query(Pond).filter(Pond.id == pond_id).first()
        if not db_pond:
            raise HTTPException(status_code=404, detail="养殖池不存在")
        
        # 删除养殖池
        db.delete(db_pond)
        db.commit()
        
        return {
            "status": "success",
            "message": "孪生体删除成功"
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除养殖池失败: {str(e)}")