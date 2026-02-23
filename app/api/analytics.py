"""分析API"""
from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime, timedelta
from ..core.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..core.models import WaterQuality
from ..models.twin import AquacultureDigitalTwin
import uuid


router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/water_quality")
async def get_water_quality_analysis(
    pond_id: str = Query(..., description="养殖池ID"),
    start_time: str = Query(None, description="开始时间，ISO格式"),
    end_time: str = Query(None, description="结束时间，ISO格式"),
    db: Session = Depends(get_db)
):
    """获取水质分析报告"""
    try:
        # 构建查询
        query = db.query(WaterQuality).filter(WaterQuality.pond_id == pond_id)
        
        # 应用时间过滤
        if start_time:
            query = query.filter(WaterQuality.timestamp >= datetime.fromisoformat(start_time))
        if end_time:
            query = query.filter(WaterQuality.timestamp <= datetime.fromisoformat(end_time))
        
        # 执行查询
        water_qualities = query.order_by(WaterQuality.timestamp).all()
        
        if not water_qualities:
            return {
                "status": "success",
                "data": {
                    "average": {},
                    "trend": {},
                    "message": "没有找到水质数据"
                }
            }
        
        # 计算平均值
        avg_query = db.query(
            func.avg(WaterQuality.water_temp).label("water_temp"),
            func.avg(WaterQuality.do_value).label("do_value"),
            func.avg(WaterQuality.ph_value).label("ph_value"),
            func.avg(WaterQuality.ammonia_n).label("ammonia_n"),
            func.avg(WaterQuality.turbidity).label("turbidity"),
            func.avg(WaterQuality.salinity).label("salinity")
        ).filter(WaterQuality.pond_id == pond_id)
        
        if start_time:
            avg_query = avg_query.filter(WaterQuality.timestamp >= datetime.fromisoformat(start_time))
        if end_time:
            avg_query = avg_query.filter(WaterQuality.timestamp <= datetime.fromisoformat(end_time))
        
        avg_result = avg_query.first()
        
        # 计算趋势（最近值与最早值的差值）
        first_record = water_qualities[0]
        last_record = water_qualities[-1]
        
        trend = {
            "water_temp": last_record.water_temp - first_record.water_temp,
            "do_value": last_record.do_value - first_record.do_value,
            "ph_value": last_record.ph_value - first_record.ph_value,
            "ammonia_n": last_record.ammonia_n - first_record.ammonia_n,
            "turbidity": last_record.turbidity - first_record.turbidity if last_record.turbidity and first_record.turbidity else None,
            "salinity": last_record.salinity - first_record.salinity if last_record.salinity and first_record.salinity else None,
            "period": {
                "start": first_record.timestamp.isoformat(),
                "end": last_record.timestamp.isoformat(),
                "days": (last_record.timestamp - first_record.timestamp).days
            }
        }
        
        # 构建响应
        response = {
            "status": "success",
            "data": {
                "average": {
                    "water_temp": round(float(avg_result.water_temp), 2) if avg_result.water_temp else None,
                    "do_value": round(float(avg_result.do_value), 2) if avg_result.do_value else None,
                    "ph_value": round(float(avg_result.ph_value), 2) if avg_result.ph_value else None,
                    "ammonia_n": round(float(avg_result.ammonia_n), 2) if avg_result.ammonia_n else None,
                    "turbidity": round(float(avg_result.turbidity), 2) if avg_result.turbidity else None,
                    "salinity": round(float(avg_result.salinity), 2) if avg_result.salinity else None
                },
                "trend": trend,
                "record_count": len(water_qualities)
            }
        }
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取水质分析报告失败: {str(e)}")


@router.get("/prediction")
async def get_water_quality_prediction(
    pond_id: str = Query(..., description="养殖池ID"),
    hours: int = Query(24, description="预测小时数"),
    db: Session = Depends(get_db)
):
    """获取水质预测"""
    try:
        # 获取最新的水质数据
        latest_water_quality = db.query(WaterQuality).filter(
            WaterQuality.pond_id == pond_id
        ).order_by(WaterQuality.timestamp.desc()).first()
        
        if not latest_water_quality:
            # 如果没有历史数据，使用默认值创建孪生体
            twin = AquacultureDigitalTwin(
                pond_id=pond_id,
                name="未知",
                area=500.0,
                culture_type="未知",
                rated_do=7.5,
                rated_ph=8.0
            )
        else:
            # 使用最新数据创建孪生体
            twin = AquacultureDigitalTwin(
                pond_id=pond_id,
                name="未知",
                area=500.0,
                culture_type="未知",
                rated_do=7.5,
                rated_ph=8.0,
                water_temp=latest_water_quality.water_temp,
                do_value=latest_water_quality.do_value,
                ph_value=latest_water_quality.ph_value,
                ammonia_n=latest_water_quality.ammonia_n,
                turbidity=latest_water_quality.turbidity or 5.0,
                salinity=latest_water_quality.salinity or 15.0
            )
        
        # 生成预测
        predictions = twin.predict_water_quality(hours=hours)
        
        # 格式化响应
        prediction_list = []
        base_time = datetime.now()
        for i, pred in enumerate(predictions):
            prediction_time = base_time + timedelta(hours=i)
            prediction_list.append({
                "timestamp": prediction_time.isoformat(),
                "water_temp": round(pred.get("water_temp", 0), 2),
                "do_value": round(pred.get("do_value", 0), 2),
                "ph_value": round(pred.get("ph_value", 0), 2),
                "ammonia_n": round(pred.get("ammonia_n", 0), 2)
            })
        
        return {
            "status": "success",
            "data": prediction_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取水质预测失败: {str(e)}")