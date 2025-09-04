from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.db import Base
from datetime import datetime, UTC

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user", nullable=False)  # 'user' ou 'admin'
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    login_attempts = relationship("LoginAttempt", back_populates="user")
    reset_tokens = relationship("PasswordResetToken", back_populates="user")

class LoginAttempt(Base):
    __tablename__ = "login_attempts"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    success = Column(Boolean)  # True para sucesso, False para falha
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC))
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="login_attempts")

class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String, unique=True, index=True)
    expires_at = Column(DateTime(timezone=True))
    user = relationship("User", back_populates="reset_tokens")