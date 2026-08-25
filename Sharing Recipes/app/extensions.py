from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import Config


engine = create_engine(
    Config.SQLALCHEMY_DATABASE_URI,
    connect_args={'check_same_thread': False}
)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
