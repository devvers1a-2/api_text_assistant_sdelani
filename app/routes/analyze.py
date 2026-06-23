import json
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from app.db import get_session
from app.models import RequestHistory
from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.ml_service import analyze_text
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze", response_model=AnalyzeResponse, status_code=status.HTTP_200_OK)
async def analyze(req: AnalyzeRequest, session: AsyncSession = Depends(get_session)):
    logger.info(f" Получен запрос на анализ текста: {req.text[:50]}...")
    
    try:
        # 1. Обработка моделью
        ml_result = analyze_text(req.text)
        logger.info(f" Результат модели: {ml_result}")
        
        # 2. Сохранение в БД
        db_record = RequestHistory(
            input_text=req.text,
            result_text=json.dumps(ml_result, ensure_ascii=False),
            model_name=settings.HF_MODEL_NAME
        )
        session.add(db_record)
        await session.commit()
        await session.refresh(db_record)
        
        logger.info(f" Запрос ID {db_record.id} сохранен в БД")
        return AnalyzeResponse(**ml_result)
        
    except RuntimeError as e:
        logger.error(f" Ошибка модели: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except SQLAlchemyError as e:
        logger.error(f" Ошибка базы данных: {e}")
        raise HTTPException(status_code=500, detail="Ошибка подключения к базе данных")
    except Exception as e:
        logger.error(f" Неожиданная ошибка: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")