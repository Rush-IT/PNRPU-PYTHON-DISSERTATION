from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class ImageProcessResponse(BaseModel):
    file_name: str = Field(..., description="Имя загруженного файла")
    label: str = Field(..., description="Класс объекта/дефекта")
    confidence: float = Field(..., ge=0.0, le=1.0,
                              description="Уверенность модели")
    processing_time_ms: float = Field(..., ge=0.0,
                                      description="Время обработки в миллисекундах")
    extra_info: Optional[Dict[str, Any]] = Field(
        default=None, description="Дополнительная диагностическая информация"
    )
