from sqlalchemy.orm import relationship
from sqlalchemy import Column, String, Integer, Float, ForeignKey, JSON
from app.models.base_model import BaseModel


# מודל עבור רכיב
class Ingredient(BaseModel):
    __tablename__ = 'ingredients'
    ingredient_id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer, ForeignKey('recipes.recipe_id'))  # קשר מפתח זר
    base_model_id = Column(Integer, ForeignKey('baseModel.id'))  # קשר מפתח זר
    name = Column(String)
    quantity = Column(Float)
    unit = Column(String)

# מודל עבור מתכון
class Recipe(BaseModel):
    __tablename__ = 'recipes'
    recipe_id = Column(Integer, primary_key=True, autoincrement=True)
    base_model_id = Column(Integer, ForeignKey('baseModel.id'))  # קשר מפתח זר
    name = Column(String)
    ingredients = relationship('Ingredient',backref='recipe', foreign_keys="[Ingredient.recipe_id]")
    User_id=Column(Integer, ForeignKey('users.user_id'))
    type=Column(String)
    Instructions=Column(String)
    image_path=Column(String)
    variation_paths=Column(JSON)
