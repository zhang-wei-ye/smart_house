"""
数据统计API路由

提供数据统计和导出功能的API端点：
- GET /greenhouse/{id}/statistics - 获取数据统计
- GET /greenhouse/{id}/export - 导出数据

Requirements: 13.3, 13.4
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from services.statistics_service import statistics_service
from api.access_control import resolve_greenhouse_id

router = APIRouter()


@router.get("/greenhouse/{greenhouse_id}/statistics")
async def get_statistics(
    greenhouse_id: str,
    start_time: Optional[datetime] = Query(
        None, 
        description="开始时间 (ISO格式，如: 2024-01-01T00:00:00)"
    ),
    end_time: Optional[datetime] = Query(
        None, 
        description="结束时间 (ISO格式，如: 2024-01-01T23:59:59)"
    ),
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """
    获取数据统计
    
    计算指定时间范围内各环境参数的统计值，包括：
    - 平均值、最大值、最小值
    - 趋势分析（简单线性回归）
    
    Args:
        greenhouse_id: 大棚ID
        start_time: 开始时间，默认为24小时前
        end_time: 结束时间，默认为当前时间
        
    Returns:
        统计结果，包含各参数的统计信息和趋势分析
    """
    # 设置默认时间范围（最近24小时）
    if end_time is None:
        end_time = datetime.now()
    if start_time is None:
        start_time = end_time - timedelta(hours=24)
    
    # 验证时间范围
    if start_time > end_time:
        raise HTTPException(
            status_code=400,
            detail="开始时间不能晚于结束时间"
        )
    
    try:
        statistics = await statistics_service.calculate_statistics(
            greenhouse_id=allowed_greenhouse_id,
            start_time=start_time,
            end_time=end_time
        )
        
        return statistics
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取统计数据失败: {str(e)}"
        )


@router.get("/greenhouse/{greenhouse_id}/export")
async def export_data(
    greenhouse_id: str,
    format: str = Query(
        "csv", 
        description="导出格式: csv 或 excel",
        regex="^(csv|excel)$"
    ),
    start_time: Optional[datetime] = Query(
        None, 
        description="开始时间 (ISO格式)"
    ),
    end_time: Optional[datetime] = Query(
        None, 
        description="结束时间 (ISO格式)"
    ),
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
):
    """
    导出数据
    
    将指定时间范围内的传感器数据导出为CSV或Excel格式。
    
    Args:
        greenhouse_id: 大棚ID
        format: 导出格式，支持 csv 和 excel
        start_time: 开始时间，默认为7天前
        end_time: 结束时间，默认为当前时间
        
    Returns:
        文件下载响应
    """
    # 设置默认时间范围（最近7天）
    if end_time is None:
        end_time = datetime.now()
    if start_time is None:
        start_time = end_time - timedelta(days=7)
    
    # 验证时间范围
    if start_time > end_time:
        raise HTTPException(
            status_code=400,
            detail="开始时间不能晚于结束时间"
        )
    
    # 限制导出时间范围（最多90天）
    max_range = timedelta(days=90)
    if end_time - start_time > max_range:
        raise HTTPException(
            status_code=400,
            detail="导出时间范围不能超过90天"
        )
    
    try:
        # 生成文件名
        timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format.lower() == 'csv':
            # 导出CSV
            output = await statistics_service.export_to_csv(
                greenhouse_id=allowed_greenhouse_id,
                start_time=start_time,
                end_time=end_time
            )
            
            filename = f"greenhouse_{allowed_greenhouse_id}_{timestamp_str}.csv"
            media_type = "text/csv; charset=utf-8"
            
        else:
            # 导出Excel
            output = await statistics_service.export_to_excel(
                greenhouse_id=allowed_greenhouse_id,
                start_time=start_time,
                end_time=end_time
            )
            
            filename = f"greenhouse_{allowed_greenhouse_id}_{timestamp_str}.xlsx"
            media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        
        # 返回文件下载响应
        return StreamingResponse(
            output,
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"导出数据失败: {str(e)}"
        )
