from io import BytesIO
from PIL import Image


def load_image_from_bytes(data: bytes) -> Image.Image:
    return Image.open(BytesIO(data)).convert("L")  # одноцветное изображение
