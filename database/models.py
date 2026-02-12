from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Date, Index
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    xp = Column(Integer, default=0)
    coins = Column(Integer, default=0)
    daily_streak = Column(Integer, default=0)          # consecutive days with completed daily
    last_daily_date = Column(Date, nullable=True)      # date of last completed daily
    created_at = Column(DateTime, default=datetime.utcnow)

    dailies = relationship("Daily", back_populates="user", cascade="all, delete-orphan")
    purchases = relationship("Wish", back_populates="buyer")
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_users_telegram_id", "telegram_id"),
        Index("ix_users_xp", "xp"),
    )

class Daily(Base):
    __tablename__ = "dailies"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="dailies")
    tasks = relationship("Task", back_populates="daily", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_dailies_user_date", "user_id", "date", unique=True),
    )

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    daily_id = Column(Integer, ForeignKey("dailies.id", ondelete="CASCADE"), nullable=False)
    description = Column(Text, nullable=False)
    is_done = Column(Boolean, default=False)
    done_at = Column(DateTime, nullable=True)

    daily = relationship("Daily", back_populates="tasks")

class Wish(Base):
    __tablename__ = "wishes"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    price = Column(Integer, nullable=False)
    buyer_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    purchased_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)

    buyer = relationship("User", back_populates="purchases")

    __table_args__ = (
        Index("ix_wishes_is_active", "is_active"),
    )

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = Column(String(10))   # 'XP' or 'coin'
    amount = Column(Integer, nullable=False)
    reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="transactions")