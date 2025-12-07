from dataclasses import dataclass
import time
import numpy as np


@dataclass
class PredictionResult:
    label: str
    confidence: float
    processing_time_ms: float
    extra_info: dict | None = None


def predict(features: np.ndarray) -> PredictionResult:
    start = time.perf_counter()
    # заглушка: всегда «ok» с уверенностью 0.5
    label = "ok"
    confidence = 0.5
    elapsed_ms = (time.perf_counter() - start) * 1000
    return PredictionResult(
        label=label,
        confidence=confidence,
        processing_time_ms=elapsed_ms,
        extra_info={"features_dim": int(features.shape[0])},
    )
