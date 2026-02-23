"""预警管理API"""
from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime
from ..core.database import get_db
from sqlalchemy.orm import Session
from ..core.models import Alert
from ..models.alert import AlertSystem
import uuid


router = APIRouter(prefix="/api/v1/alert", tags=["alert"])


class AlertProcess(BaseModel):
    """预警处理模型"""
    processed: bool
    note: str = None


@router.get("/")
async def get_alerts(
    pond_id: str = Query(None, description="养殖池ID"),
    alert_type: str = Query(None, description="预警类型"),
    alert_level: str = Query(None, description="预警级别"),
    processed: bool = Query(None, description="是否已处理"),
    db: Session = Depends(get_db)
):
    """获取预警列表"""
    try:
        # 构建查询
        query = db.query(Alert)
        
        # 应用过滤条件
        if pond_id:
            query = query.filter(Alert.pond_id == pond_id)
        if alert_type:
            query = query.filter(Alert.alert_type == alert_type)
        if alert_level:
            query = query.filter(Alert.alert_level == alert_level)
        if processed is not None:
            query = query.filter(Alert.processed == processed)
        
        # 执行查询
        alerts = query.order_by(Alert.created_at.desc()).all()
        
        # 格式化响应
        alert_list = []
        for alert in alerts:
            alert_list.append({
                "alert_id": alert.id,
                "pond_id": alert.pond_id,
                "alert_type": alert.alert_type,
                "alert_level": alert.alert_level,
                "message": alert.message,
                "related_param": alert.related_param,
                "value": alert.value,
                "threshold": alert.threshold,
                "created_at": alert.created_at.isoformat(),
                "processed": alert.processed,
                "processed_at": alert.processed_at.isoformat() if alert.processed_at else None
            })
        
        return {
            "status": "success",
            "data": alert_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取预警列表失败: {str(e)}")


@router.put("/{alert_id}")
async def process_alert(alert_id: str, process: AlertProcess, db: Session = Depends(get_db)):
    """处理预警"""
    try:
        # 查找预警
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            raise HTTPException(status_code=404, detail="预警不存在")
        
        # 更新预警状态
        alert.processed = process.processed
        if process.processed:
            alert.processed_at = datetime.utcnow()
        
        db.commit()
        db.refresh(alert)
        
        return {
            "status": "success",
            "message": "预警处理成功"
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"处理预警失败: {str(e)}")