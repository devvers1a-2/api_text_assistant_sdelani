import logging
from transformers import pipeline
from app.config import settings

logger = logging.getLogger(__name__)
nlp_pipeline = None

def load_model():
    global nlp_pipeline
    logger.info(f" Загрузка модели HuggingFace: {settings.HF_MODEL_NAME}")
    try:
        nlp_pipeline = pipeline(
            "sentiment-analysis",
            model=settings.HF_MODEL_NAME,
            tokenizer=settings.HF_MODEL_NAME,
            device=-1  # CPU
        )
        logger.info(" Модель успешно загружена!")
    except Exception as e:
        logger.error(f" Ошибка загрузки модели: {e}")
        raise RuntimeError(f"Не удалось загрузить модель: {e}")

def analyze_text(text: str) -> dict:
    if not nlp_pipeline:
        raise RuntimeError("Модель не загружена")
    try:
        result = nlp_pipeline(text)[0]
        return {
            "result": result['label'],
            "score": round(result['score'], 4)
        }
    except Exception as e:
        logger.error(f" Ошибка обработки текста моделью: {e}")
        raise RuntimeError(f"Ошибка обработки текста: {e}")