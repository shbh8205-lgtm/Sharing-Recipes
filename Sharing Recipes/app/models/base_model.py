from database import Base
from sqlalchemy import Column, Integer

class BaseModel(Base):
    __tablename__ = 'baseModel'

    id = Column(Integer, primary_key=True, autoincrement=True)

    def save(self, session):
        try:
            session.add(self)
            session.commit()
            return  1
        except Exception as e:
            session.rollback()  # מחזיר את השינויים אם יש שגיאה
            print(f"Error saving to database: {e}")
            return 0
