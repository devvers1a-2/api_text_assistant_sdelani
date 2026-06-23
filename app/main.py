import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.db import init_db
from app.ml_service import load_model
from app.routes import analyze, history, health

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Запуск сервиса...")
    try:
        await init_db()
        logger.info(" База данных инициализирована")
        load_model()
        logger.info(" Сервис полностью готов к работе!")
    except Exception as e:
        logger.error(f" Критическая ошибка при запуске: {e}")
        raise
    yield
    logger.info(" Остановка сервиса...")

app = FastAPI(
    title="AI Text Assistant API",
    description="API для анализа тональности текста с использованием HuggingFace",
    version="1.0.0",
    lifespan=lifespan
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f" Ошибка валидации: {exc.errors()}")
    return JSONResponse(
        status_code=400,
        content={"detail": "Некорректный формат данных или пустой текст"}
    )

app.include_router(analyze.router, tags=["Analyze"])
app.include_router(history.router, tags=["History"])
app.include_router(health.router, tags=["Health"])