from datetime import datetime
from sqlalchemy import Integer, BigInteger, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class TelegramSubscriber(Base):
    __tablename__ = "telegram_subscribers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
