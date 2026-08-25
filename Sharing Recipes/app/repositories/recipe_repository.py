import json

from sqlalchemy.orm import selectinload

from app.extensions import SessionLocal
from app.models.recipe import Ingredient, Recipe


class RecipeRepository:
    def __init__(self, session_factory=None):
        self.session_factory = session_factory or SessionLocal

    def _session(self):
        return self.session_factory()

    def get_all(self):
        session = self._session()
        try:
            # selectinload טוען את ה-ingredients מראש, בעודן ה-session פתוח -
            # אחרת גישה מאוחרת ל-recipe.ingredients (למשל בתוך to_dict, אחרי
            # שה-session כבר נסגר) גורמת ל-DetachedInstanceError.
            return session.query(Recipe).options(selectinload(Recipe.ingredients)).all()
        finally:
            session.close()

    def create_recipe(self, data, user_id, processed_images):
        session = self._session()
        try:
            recipe = Recipe(
                name=data['recipe_name'],
                image_path=data['image_path'],
                variation_paths=json.dumps(processed_images),
                Instructions=data['instructions'],
                type=data['type'],
                User_id=user_id
            )
            session.add(recipe)
            session.flush()

            for ingredient in data['ingredients_list']:
                recipe.ingredients.append(
                    Ingredient(
                        name=ingredient['name'],
                        quantity=ingredient['quantity'],
                        unit=ingredient['unit'],
                        recipe_id=recipe.recipe_id
                    )
                )

            session.commit()
            session.refresh(recipe)
            return recipe
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def search_by_ingredients(self, ingredients):
        session = self._session()
        try:
            user_set = set(ingredients)
            results = []

            recipes = session.query(Recipe).options(selectinload(Recipe.ingredients)).all()
            for recipe in recipes:
                recipe_set = {ingredient.name for ingredient in recipe.ingredients}
                if not recipe_set:
                    continue

                common = user_set & recipe_set
                score = len(common) / len(recipe_set)

                if score >= 0.2:
                    results.append({
                        'recipe': recipe,
                        'matching_score': round(score * 100, 2)
                    })

            return sorted(results, key=lambda item: item['matching_score'], reverse=True)
        finally:
            session.close()
