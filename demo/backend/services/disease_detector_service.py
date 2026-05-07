"""
病害识别服务

实现病害检测功能，包括：
- 集成YOLO模型进行病害检测
- detect_disease: 执行病害检测
- 返回病害类型、置信度、位置信息
- 保存检测历史记录
"""
from datetime import datetime
from typing import Dict, List, Optional
import uuid
import logging
import os
from pathlib import Path

from models.schemas import DetectionResult, DiseaseDetection, BoundingBox
from models.database import DiseaseDetectionModel
from utils.database import get_db_context

logger = logging.getLogger(__name__)
BACKEND_DIR = Path(__file__).resolve().parents[1]

# 病害类型映射（分类模型 0-60）
DISEASE_CLASS_NAMES = {
    0: "苹果健康", 1: "苹果黑星病", 2: "苹果黑星病斑点", 3: "苹果灰斑病",
    4: "樱桃健康", 5: "樱桃白粉病", 6: "玉米灰斑病", 7: "玉米锈病",
    8: "玉米枯萎病", 9: "玉米健康", 10: "葡萄黑痘病", 11: "葡萄黑腐病",
    12: "葡萄叶枯病", 13: "葡萄健康", 14: "柑桔健康", 15: "柑桔黄龙病",
    16: "桃健康", 17: "桃疮痂病", 18: "辣椒健康", 19: "辣椒疮痂病",
    20: "马铃薯早疫病", 21: "马铃薯晚疫病", 22: "马铃薯健康", 23: "水稻稻瘟病",
    24: "水稻白叶枯病", 25: "水稻纹枯病", 26: "水稻健康", 27: "番茄白粉病",
    28: "番茄疮痂病", 29: "番茄早疫病", 30: "番茄晚疫病", 31: "番茄叶霉病",
    32: "番茄斑枯病", 33: "番茄红蜘蛛", 34: "番茄黄化曲叶病毒", 35: "番茄健康",
    36: "苹果锈病", 37: "苹果锈病斑点", 38: "玉米叶斑病", 39: "玉米锈病斑点",
    40: "葡萄白粉病", 41: "葡萄轮斑病", 42: "柑桔溃疡病", 43: "桃卷叶病",
    44: "辣椒疫病", 45: "马铃薯环腐病", 46: "水稻稻曲病", 47: "番茄灰霉病",
    48: "番茄菌核病", 49: "苹果褐斑病", 50: "苹果斑点落叶病", 51: "苹果腐烂病",
    52: "苹果干枯病", 53: "苹果病毒病", 54: "梨黑星病", 55: "梨黑斑病",
    56: "梨锈病", 57: "梨白粉病", 58: "梨叶斑病", 59: "梨健康", 60: "黄瓜白粉病"
}

class DiseaseDetectorService:
    """病害识别服务"""
    
    def __init__(self, model_path: Optional[str] = None, simulation_mode: bool = False):
        """
        初始化病害检测服务
        
        Args:
            model_path: YOLO模型文件路径，如 'best.pt'
            simulation_mode: 是否使用模拟模式（无需模型）
        """
        self.simulation_mode = simulation_mode
        self.model = None
        self.model_path = model_path
        self._alert_service = None
        self._image_cache: dict = {}
        
        # 确保上传目录存在
        self.upload_dir = Path("static/disease_images")
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        
        if not simulation_mode and model_path:
            self._load_model(model_path)
        else:
            logger.info("DiseaseDetectorService initialized in simulation mode")
    
    def _load_model(self, model_path: str):
        """加载YOLO模型"""
        try:
            from ultralytics import YOLO

            resolved_model_path = self._resolve_model_path(model_path)
            self.model_path = str(resolved_model_path)

            if resolved_model_path.exists():
                self.model = YOLO(str(resolved_model_path))
                self.simulation_mode = False
                logger.info(f"YOLO model loaded from {resolved_model_path}")
            else:
                logger.warning(f"Model file not found: {resolved_model_path}, using simulation mode")
                self.simulation_mode = True
        except ImportError:
            logger.warning("ultralytics not installed, using simulation mode")
            self.simulation_mode = True
        except Exception as e:
            logger.error(f"Failed to load model: {e}, using simulation mode")
            self.simulation_mode = True

    def _resolve_model_path(self, model_path: str) -> Path:
        """将模型路径解析为绝对路径，避免受启动目录影响。"""
        candidate = Path(model_path)
        if candidate.is_absolute():
            return candidate
        return (BACKEND_DIR / candidate).resolve()
    
    def load_model(self, model_path: str) -> bool:
        """
        动态加载模型
        
        Args:
            model_path: 模型文件路径
            
        Returns:
            是否加载成功
        """
        self._load_model(model_path)
        return self.model is not None
    
    @property
    def alert_service(self):
        if self._alert_service is None:
            from services.alert_service import alert_service
            self._alert_service = alert_service
        return self._alert_service
    
    async def capture_image(self, greenhouse_id: str) -> str:
        """采集图像（模拟）"""
        image_id = str(uuid.uuid4())
        timestamp = datetime.now()
        self._image_cache[image_id] = {
            "greenhouse_id": greenhouse_id,
            "timestamp": timestamp,
            "url": f"/static/disease_images/{image_id}.jpg"
        }
        logger.info(f"Simulated image captured: {image_id}")
        return image_id
    
    async def upload_image(self, greenhouse_id: str, image_data: bytes, filename: str) -> str:
        """
        上传图像文件
        
        Args:
            greenhouse_id: 大棚ID
            image_data: 图像二进制数据
            filename: 原始文件名
            
        Returns:
            图像ID
        """
        image_id = str(uuid.uuid4())
        ext = Path(filename).suffix or ".jpg"
        save_path = self.upload_dir / f"{image_id}{ext}"
        
        with open(save_path, "wb") as f:
            f.write(image_data)
        
        self._image_cache[image_id] = {
            "greenhouse_id": greenhouse_id,
            "timestamp": datetime.now(),
            "url": f"/static/disease_images/{image_id}{ext}",
            "path": str(save_path)
        }
        
        logger.info(f"Image uploaded: {image_id}")
        return image_id

    async def detect_disease(self, image_id: str, greenhouse_id: Optional[str] = None) -> DetectionResult:
        """
        执行病害检测
        
        Args:
            image_id: 图像ID
            greenhouse_id: 大棚ID（可选）
            
        Returns:
            检测结果
        """
        timestamp = datetime.now()
        image_info = self._image_cache.get(image_id, {})
        
        if not greenhouse_id:
            greenhouse_id = image_info.get("greenhouse_id", "unknown")
        image_url = image_info.get("url", f"/static/disease_images/{image_id}.jpg")
        image_path = image_info.get("path")
        
        # 使用真实模型进行检测（未加载模型时不再返回伪造结果）
        if self.simulation_mode or self.model is None:
            logger.error("Disease detection model is not available")
            detections = []
        else:
            detections = await self._run_yolo_detection(image_path or image_url)
        
        result = DetectionResult(
            image_id=image_id,
            greenhouse_id=greenhouse_id,
            timestamp=timestamp,
            detections=detections,
            image_url=image_url
        )
        
        await self._save_detection_result(result)
        await self._check_and_trigger_alerts(result)
        
        logger.info(f"Detection completed: found {len(detections)} disease(s)")
        return result
    
    async def _run_yolo_detection(self, image_path: str) -> List[DiseaseDetection]:
        """
        使用YOLO进行真实检测
        
        Args:
            image_path: 图像路径
            
        Returns:
            检测结果列表
        """
        detections: List[DiseaseDetection] = []
        
        try:
            # 运行推理
            results = self.model(image_path, conf=0.25)
            
            for result in results:
                # 分类模型分支（无检测框，只有 probs）
                probs = getattr(result, "probs", None)
                if probs is not None:
                    top1_idx = int(probs.top1)
                    top1_conf = float(probs.top1conf.cpu().numpy())
                    names = self._resolve_class_names(result)
                    raw_disease_type = names.get(top1_idx, DISEASE_CLASS_NAMES.get(top1_idx, f"未知病害_{top1_idx}"))
                    disease_type = self._normalize_disease_type(raw_disease_type)

                    # 分类结果为健康时，按“无病害”处理
                    if "健康" not in disease_type and "healthy" not in disease_type.strip().lower():
                        detections.append(DiseaseDetection(
                            disease_type=disease_type,
                            confidence=round(top1_conf, 4),
                            # 分类模型没有 bbox，这里给一个最小占位框
                            bounding_box=BoundingBox(x=1, y=1, width=1, height=1)
                        ))
                    continue

                boxes = result.boxes
                if boxes is None:
                    continue
                names = self._resolve_class_names(result)
                
                for i in range(len(boxes)):
                    # 获取边界框坐标
                    xyxy = boxes.xyxy[i].cpu().numpy()
                    x1, y1, x2, y2 = map(int, xyxy)
                    
                    # 获取置信度和类别
                    conf = float(boxes.conf[i].cpu().numpy())
                    cls = int(boxes.cls[i].cpu().numpy())
                    
                    # 获取病害类型名称
                    raw_disease_type = names.get(cls, DISEASE_CLASS_NAMES.get(cls, f"未知病害_{cls}"))
                    disease_type = self._normalize_disease_type(raw_disease_type)
                    
                    # 跳过健康类别
                    if "健康" in disease_type or "healthy" in disease_type.strip().lower():
                        continue
                    
                    detections.append(DiseaseDetection(
                        disease_type=disease_type,
                        confidence=round(conf, 4),
                        bounding_box=BoundingBox(
                            x=x1,
                            y=y1,
                            width=x2 - x1,
                            height=y2 - y1
                        )
                    ))
            
            logger.info(f"YOLO detection found {len(detections)} diseases")
            
        except Exception as e:
            logger.error(f"YOLO detection failed: {e}")
            # 检测失败时返回空结果
            detections = []
        
        return detections
    
    def _resolve_class_names(self, result) -> Dict[int, str]:
        """优先使用模型内置类别名，兼容老映射。"""
        names = getattr(result, "names", None) or getattr(self.model, "names", None)
        if isinstance(names, dict):
            return {int(k): str(v) for k, v in names.items()}
        if isinstance(names, list):
            return {idx: str(name) for idx, name in enumerate(names)}
        return DISEASE_CLASS_NAMES

    def _normalize_disease_type(self, disease_type: object) -> str:
        """兼容模型输出编号（int/str）并转换为中文名称。"""
        text = str(disease_type).strip()
        if text.isdigit():
            idx = int(text)
            return DISEASE_CLASS_NAMES.get(idx, f"未知病害_{idx}")
        return text

    async def _save_detection_result(self, result: DetectionResult):
        """保存检测结果到数据库"""
        try:
            with get_db_context() as db:
                if not result.detections:
                    db.add(DiseaseDetectionModel(
                        greenhouse_id=result.greenhouse_id,
                        image_url=result.image_url,
                        timestamp=result.timestamp
                    ))
                else:
                    for detection in result.detections:
                        db.add(DiseaseDetectionModel(
                            greenhouse_id=result.greenhouse_id,
                            image_url=result.image_url,
                            disease_type=detection.disease_type,
                            confidence=detection.confidence,
                            bbox_x=detection.bounding_box.x,
                            bbox_y=detection.bounding_box.y,
                            bbox_width=detection.bounding_box.width,
                            bbox_height=detection.bounding_box.height,
                            timestamp=result.timestamp
                        ))
                db.commit()
        except Exception as e:
            logger.error(f"Failed to save detection result: {e}")
    
    async def _check_and_trigger_alerts(self, result: DetectionResult):
        """检查检测结果并触发告警（置信度>80%）"""
        for detection in result.detections:
            if detection.confidence > 0.8:
                try:
                    await self.alert_service.create_disease_alert(
                        greenhouse_id=result.greenhouse_id,
                        disease_type=detection.disease_type,
                        confidence=detection.confidence,
                        image_url=result.image_url
                    )
                except Exception as e:
                    logger.error(f"Failed to create disease alert: {e}")
    
    async def get_detection_history(self, greenhouse_id: str, start_time: datetime,
                                     end_time: datetime, limit: int = 100) -> List[DetectionResult]:
        """获取检测历史"""
        results: List[DetectionResult] = []
        try:
            with get_db_context() as db:
                records = db.query(DiseaseDetectionModel).filter(
                    DiseaseDetectionModel.greenhouse_id == greenhouse_id,
                    DiseaseDetectionModel.timestamp >= start_time,
                    DiseaseDetectionModel.timestamp <= end_time
                ).order_by(DiseaseDetectionModel.timestamp.desc()).limit(limit).all()
                
                grouped: dict = {}
                for r in records:
                    key = (r.timestamp, r.image_url)
                    if key not in grouped:
                        grouped[key] = {"greenhouse_id": r.greenhouse_id, "timestamp": r.timestamp,
                                        "image_url": r.image_url, "detections": []}
                    if r.disease_type:
                        grouped[key]["detections"].append(DiseaseDetection(
                            disease_type=r.disease_type,
                            confidence=float(r.confidence) if r.confidence else 0.0,
                            bounding_box=BoundingBox(x=r.bbox_x or 0, y=r.bbox_y or 0,
                                                     width=r.bbox_width or 0, height=r.bbox_height or 0)
                        ))
                
                for key, data in grouped.items():
                    results.append(DetectionResult(
                        image_id=str(uuid.uuid4()), greenhouse_id=data["greenhouse_id"],
                        timestamp=data["timestamp"], detections=data["detections"],
                        image_url=data["image_url"]
                    ))
        except Exception as e:
            logger.error(f"Failed to get detection history: {e}")
        return results
    
    def get_model_info(self) -> dict:
        """获取模型信息"""
        return {
            "simulation_mode": self.simulation_mode,
            "model_loaded": self.model is not None,
            "model_path": self.model_path,
            "supported_diseases": list(DISEASE_CLASS_NAMES.values()),
            "service_file": __file__,
            "backend_dir": str(BACKEND_DIR)
        }


# 全局服务实例
# 默认使用 best.pt，如果未找到则退回 simulation_mode
MODEL_PATH = os.environ.get("DISEASE_MODEL_PATH", "best.pt")
RESOLVED_MODEL_PATH = Path(MODEL_PATH) if Path(MODEL_PATH).is_absolute() else (BACKEND_DIR / MODEL_PATH).resolve()
disease_detector_service = DiseaseDetectorService(
    model_path=MODEL_PATH,
    simulation_mode=not RESOLVED_MODEL_PATH.exists()
)
