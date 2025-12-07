import numpy as np
from functools import lru_cache
from PIL import Image


def _append(a: np.ndarray) -> np.ndarray:
    return np.concatenate((a, a))


def _append_m(a: np.ndarray) -> np.ndarray:
    return np.concatenate((a, -a))


def g_walsh_matrix(n: int) -> np.ndarray:
    """
    Рекурсивная генерация матрицы Уолша размером 2^n x 2^n
    """
    if n == 0:
        return np.array([[1.0]], dtype=float)

    prev_matrix = g_walsh_matrix(n - 1)
    size = 2 ** n
    masks = np.zeros((size, size), dtype=float)

    i = 0
    for mask in prev_matrix:
        masks[i] = _append(mask)
        i += 1
        masks[i] = _append_m(mask)
        i += 1

    return masks


@lru_cache(maxsize=10)
def generate_walsh_matrix(n: int) -> np.ndarray:
    """
    Альтернативная генерация матрицы Уолша (через блоки) с кэшированием.
    Сейчас она не используется в основных функциях, но может пригодиться.
    """
    if n == 0:
        return np.array([[1.0]])
    prev_m = generate_walsh_matrix(n - 1)
    return np.block([[prev_m, prev_m], [prev_m, -prev_m]])


def _prepare_square_power_of_two(img: Image.Image) -> np.ndarray:
    """
    Приводит изображение к квадрату со стороной 2^n и к numpy‑матрице float.
    """
    gray = img.convert("L")
    w, h = gray.size
    side = min(w, h)

    # обрезаем до квадрата
    gray = gray.crop((0, 0, side, side))

    # находим ближайшую степень двойки вниз
    n = int(np.floor(np.log2(side)))
    size = 2 ** n
    if size != side:
        gray = gray.resize((size, size))

    arr = np.asarray(gray, dtype=float)
    return arr


def apply_walsh_transform(image: Image.Image, walsh_matrix: np.ndarray | None = None) -> np.ndarray:
    """
    Применяет преобразование Уолша к одному изображению (PIL.Image).
    Возвращает матрицу спектральных коэффициентов.
    """
    img_arr = _prepare_square_power_of_two(image)
    n = int(np.log2(img_arr.shape[0]))

    if walsh_matrix is None:
        walsh_matrix = g_walsh_matrix(n)

    return (walsh_matrix.T @ img_arr @ walsh_matrix) / (img_arr.shape[0] ** 2)


def image_to_walsh_features(image: Image.Image, max_features: int = 1024) -> np.ndarray:
    """
    Высокоуровневая функция: изображение -> вектор признаков Уолша.
    """
    spectrum = apply_walsh_transform(image)

    # в простейшем случае — просто разворачиваем и берём первые N коэффициентов
    flat = spectrum.flatten()
    max_features = min(max_features, flat.shape[0])
    return flat[:max_features]


def batch_walsh_transform(images: np.ndarray, walsh_matrix: np.ndarray | None = None) -> np.ndarray:
    """
    Пакетное преобразование Уолша для массива изображений
    (batch, H, W), где H = W = 2^n.
    """
    if images.ndim != 3 or images.shape[1] != images.shape[2]:
        raise ValueError(
            "Ожидается массив формы (batch, H, W) с квадратными изображениями")

    n = int(np.log2(images.shape[1]))

    if walsh_matrix is None:
        walsh_matrix = g_walsh_matrix(n)

    return np.einsum("ij,bjk,kl->bil", walsh_matrix.T, images, walsh_matrix) / (images.shape[1] ** 2)
