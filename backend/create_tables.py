from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="student")
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.now)
engine = create_engine("sqlite:///./campus_network.db", connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)
print("✅ 数据库表创建成功！")
