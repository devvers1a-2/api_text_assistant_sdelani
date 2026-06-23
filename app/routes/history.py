import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from app.db import get_session
from app.models import RequestHistory
from app.schemas import HistoryItem

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/history", response_model=list[HistoryItem])
async def get_history(session: AsyncSession = Depends(get_session)):
    logger.info(" Запрос истории")
    try:
        result = await session.execute(
            select(RequestHistory).order_by(RequestHistory.created_at.desc()).limit(20)
        )
        items = result.scalars().all()
        logger.info(f" Найдено записей: {len(items)}")
        return items
    except SQLAlchemyError as e:
        logger.error(f" Ошибка БД: {e}")
        raise HTTPException(status_code=500, detail="Ошибка подключения к базе данных")
    except Exception as e:
        logger.error(f" Неожиданная ошибка: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")

@router.get("/history/{item_id}", response_model=HistoryItem)
async def get_history_item(item_id: int, session: AsyncSession = Depends(get_session)):
    logger.info(f"🔍 Запрос записи ID {item_id}")
    try:
        result = await session.execute(
            select(RequestHistory).where(RequestHistory.id == item_id)
        )
        item = result.scalar_one_or_none()
        if not item:
            logger.warning(f" Запись ID {item_id} не найдена")
            raise HTTPException(status_code=404, detail="Запрос не найден")
        logger.info(f" Запись ID {item_id} найдена")
        return item
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f" Ошибка БД: {e}")
        raise HTTPException(status_code=500, detail="Ошибка подключения к базе данных")
    except Exception as e:
        logger.error(f" Неожиданная ошибка: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")