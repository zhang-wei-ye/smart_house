"""
病害检测API路由

提供病害检测功能：
- POST /greenhouse/{id}/disease/capture - 采集图像
- POST /greenhouse/{id}/disease/detect - 执行病害检测
- POST /greenhouse/{id}/disease/upload - 上传图像并检测
- GET /greenhouse/{id}/disease/results - 获取最新检测结果
- GET /greenhouse/{id}/disease/history - 获取检测历史
- GET /disease/model/info - 获取模型信息

Requirements: 8.1, 8.4
"""
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from services.disease_detector_service import disease_detector_service
from api.access_control import resolve_greenhouse_id, get_current_user

router = APIRouter()


@router.post("/greenhouse/{greenhouse_id}/disease/capture")
async def capture_image(
    greenhouse_id: str,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """采集图像"""
    image_id = await disease_detector_service.capture_image(allowed_greenhouse_id)
    return {"status": "ok", "image_id": image_id, "message": "图像采集成功"}


@router.post("/greenhouse/{greenhouse_id}/disease/upload")
async def upload_and_detect(
    greenhouse_id: str,
    file: UploadFile = File(..., description="上传的图像文件"),
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """
    上传图像并执行病害检测
    
    支持 jpg, jpeg, png 格式的图像文件
    """
    # 验证文件类型
    allowed_types = ["image/jpeg", "image/png", "image/jpg"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="仅支持 jpg, jpeg, png 格式的图像")
    
    # 读取文件内容
    image_data = await file.read()
    
    # 上传图像
    image_id = await disease_detector_service.upload_image(
        greenhouse_id=allowed_greenhouse_id,
        image_data=image_data,
        filename=file.filename or "upload.jpg"
    )
    
    # 执行检测
    result = await disease_detector_service.detect_disease(image_id, allowed_greenhouse_id)
    
    return {
        "status": "ok",
        "image_id": result.image_id,
        "greenhouse_id": result.greenhouse_id,
        "timestamp": result.timestamp.isoformat(),
        "image_url": result.image_url,
        "detections": [
            {
                "disease_type": d.disease_type,
                "confidence": d.confidence,
                "bounding_box": {
                    "x": d.bounding_box.x,
                    "y": d.bounding_box.y,
                    "width": d.bounding_box.width,
                    "height": d.bounding_box.height
                }
            }
            for d in result.detections
        ],
        "disease_count": len(result.detections),
        "model_mode": "simulation" if disease_detector_service.simulation_mode else "yolo",
        "model_path": disease_detector_service.model_path
    }


@router.post("/greenhouse/{greenhouse_id}/disease/detect")
async def detect_disease(
    greenhouse_id: str,
    data: Optional[Dict[str, Any]] = None,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """执行病害检测"""
    image_id = data.get("image_id") if data else None
    if not image_id:
        image_id = await disease_detector_service.capture_image(allowed_greenhouse_id)
    
    result = await disease_detector_service.detect_disease(image_id, allowed_greenhouse_id)
    return {
        "status": "ok", "image_id": result.image_id, "greenhouse_id": result.greenhouse_id,
        "timestamp": result.timestamp.isoformat(), "image_url": result.image_url,
        "detections": [{"disease_type": d.disease_type, "confidence": d.confidence,
                        "bounding_box": {"x": d.bounding_box.x, "y": d.bounding_box.y,
                                         "width": d.bounding_box.width, "height": d.bounding_box.height}}
                       for d in result.detections],
        "disease_count": len(result.detections)
    }


@router.get("/greenhouse/{greenhouse_id}/disease/results")
async def get_detection_results(
    greenhouse_id: str,
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """获取最新检测结果"""
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=1)
    results = await disease_detector_service.get_detection_history(allowed_greenhouse_id, start_time, end_time, limit=1)
    if not results:
        return {"greenhouse_id": allowed_greenhouse_id, "status": "no_data", "message": "暂无检测结果"}
    r = results[0]
    return {
        "greenhouse_id": r.greenhouse_id, "timestamp": r.timestamp.isoformat(),
        "image_url": r.image_url, "disease_count": len(r.detections),
        "detections": [{"disease_type": d.disease_type, "confidence": d.confidence,
                        "bounding_box": {"x": d.bounding_box.x, "y": d.bounding_box.y,
                                         "width": d.bounding_box.width, "height": d.bounding_box.height}}
                       for d in r.detections]
    }


@router.get("/greenhouse/{greenhouse_id}/disease/history")
async def get_detection_history(
    greenhouse_id: str,
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    limit: int = Query(100),
    allowed_greenhouse_id: str = Depends(resolve_greenhouse_id)
) -> Dict[str, Any]:
    """获取检测历史"""
    if end_time is None:
        end_time = datetime.now()
    if start_time is None:
        start_time = end_time - timedelta(days=7)
    
    results = await disease_detector_service.get_detection_history(allowed_greenhouse_id, start_time, end_time, limit)
    return {
        "greenhouse_id": allowed_greenhouse_id, "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(), "count": len(results),
        "results": [{"timestamp": r.timestamp.isoformat(), "image_url": r.image_url,
                     "disease_count": len(r.detections),
                     "detections": [{"disease_type": d.disease_type, "confidence": d.confidence}
                                    for d in r.detections]} for r in results]
    }


@router.get("/disease/model/info")
async def get_model_info(
    _: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """获取病害检测模型信息"""
    return disease_detector_service.get_model_info()
