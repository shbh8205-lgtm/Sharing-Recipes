import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database import Base
from app.extensions import engine
from app.models.recipe import Ingredient, Recipe
from app.models.user import User


Base.metadata.create_all(engine)
