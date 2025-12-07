from fastapi import APIRouter, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse

from app.models.response_models import ImageProcessResponse
from app.services import image_utils, wals_transform, neural_net

router = APIRouter()


@router.post(
    "/process",
    response_model=ImageProcessResponse,
    summary="Обработка изображения и распознавание объекта/дефекта",
)
async def process_image(
    file: UploadFile = File(..., description="Изображение в формате JPEG/PNG"),
):
    # 1. Валидация типа файла
    if file.content_type not in ("image/jpeg", "image/png"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Поддерживаются только форматы JPEG и PNG",
        )

    # 2. Чтение байтов
    raw_bytes = await file.read()

    # 3. Предобработка изображения (приведение к размеру, оттенки серого и т.п.)
    img = image_utils.load_image_from_bytes(raw_bytes)

    # 4. Преобразование в базис Уолша (получаем признаки)
    features = wals_transform.image_to_walsh_features(img)

    # 5. Инференс нейросети
    prediction = neural_net.predict(features)

    # 6. Формирование ответа
    response = ImageProcessResponse(
        file_name=file.filename,
        label=prediction.label,
        confidence=prediction.confidence,
        processing_time_ms=prediction.processing_time_ms,
        extra_info=prediction.extra_info,
    )

    return JSONResponse(content=response.model_dump())
