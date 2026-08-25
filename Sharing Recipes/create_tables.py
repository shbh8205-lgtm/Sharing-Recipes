from sqlalchemy.orm import sessionmaker

from database import Base
# חובה לייבא את כל מחלקות המודל *לפני* create_all(), אחרת ה-metadata
# לא "מכיר" את הטבלאות שלהן ו-create_all לא יוצר כלום (בלי שום שגיאה).
from app.models.user import User  # noqa: F401
from app.models.recipe import Recipe, Ingredient  # noqa: F401
# משתמשים באותו engine בדיוק שהשרת (app/extensions.py) משתמש בו - נתיב
# מוחלט ואחיד, כדי שלא ייווצר בסיס נתונים "שני" נפרד אם מריצים את הסקריפט
# הזה מתיקיית עבודה שונה מזו שממנה מריצים את השרת.
from app.extensions import engine

Session = sessionmaker(bind=engine)
session = Session()

# יצירת הטבלאות בבסיס הנתונים
Base.metadata.create_all(engine)
session.commit()