from database import Base
from sqlalchemy.orm import relationship
from enum import Enum
from sqlalchemy import Column, String, Boolean, Integer, Float, ForeignKey, Enum as SQLAlchemyEnum, JSON
from app.models.base_model import BaseModel

class UserRole(Enum):
    Simple = 1  # פשוט
    Content = 2  # תוכן
    Manager = 3  # מנהל

class User(BaseModel):
    __tablename__ = 'users'

    user_id = Column(Integer, primary_key=True)
    base_model_id = Column(Integer, ForeignKey('baseModel.id'))  # קשר מפתח זר
    name = Column(String)
    email = Column(String)
    role = Column(SQLAlchemyEnum(UserRole))
    is_approved_uploader = Column(Boolean)
    password=Column(String)

