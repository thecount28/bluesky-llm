from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
import datetime
from config import METADATA_DB
import os

# Ensure the data directory exists
os.makedirs(os.path.dirname(METADATA_DB), exist_ok=True)

# Database engine
engine = create_engine(
    f"sqlite:///{METADATA_DB}",
    connect_args={"check_same_thread": False}
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

# Models
class ChatSession(Base):
    __tablename__ = "chat_sessions"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="Untitled")
    handle = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    messages = relationship(
        "Message", back_populates="session", cascade="all, delete-orphan"
    )

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"))
    role = Column(String)  # 'user'|'assistant'|'system'
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    session = relationship("ChatSession", back_populates="messages")

# Initialize database
def init_db():
    Base.metadata.create_all(bind=engine)
