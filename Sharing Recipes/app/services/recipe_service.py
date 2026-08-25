import json
from functools import wraps

from flask import jsonify, session

from app.models.user import UserRole
from app.repositories.recipe_repository import RecipeRepository
from app.repositories.user_repository import UserRepository
from app.services.image_service import convert_to_grayscale, make_circle_image, rotate_image, save_original


recipe_repository = RecipeRepository()
user_repository = UserRepository()


def requires_content_role(func):
    @wraps(func)
    def decorated_function(*args, **kwargs):
        # user_id נשלף מה-session החתום של Flask (לא מ-cookie גולמי) -
        # לא ניתן לזייף אותו בלי לדעת את ה-SECRET_KEY של השרת.
        user_id = session.get('user_id')
        user = load_user(user_id) if user_id else None

        if not user:
            return jsonify({'error': 'User not logged in'}), 403

        if not user.is_approved_uploader:
            return jsonify({'error': 'Uploader permission required'}), 403

        return func(*args, **kwargs)

    return decorated_function


def requires_manager_role(func):
    @wraps(func)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        user = load_user(user_id) if user_id else None

        if not user:
            return jsonify({'error': 'User not logged in'}), 403

        if user.role != UserRole.Manager:
            return jsonify({'error': 'Manager permission required'}), 403

        return func(*args, **kwargs)

    return decorated_function


def validate_add_recipe_data(data):
    required_fields = ['recipe_name', 'image_path', 'instructions', 'type', 'ingredients_list']

    for field in required_fields:
        if field not in data:
            return False, f'Missing required field: {field}'

    if not isinstance(data['ingredients_list'], list) or not data['ingredients_list']:
        return False, 'Ingredients list must be a non-empty list.'

    return True, ''


def add_recipe(data, user_id):
    is_valid, error_message = validate_add_recipe_data(data)
    if not is_valid:
        return jsonify({'error': error_message}), 400

    # Windows Explorer's "Copy as path" wraps the result in literal double
    # quotes (e.g. "C:\...\file.jpg") - a very easy paste mistake that makes
    # the path invalid. Strip stray leading/trailing quotes defensively.
    data['image_path'] = data['image_path'].strip().strip('"').strip("'")

    try:
        processed_images = {
            1: make_circle_image(data['image_path'], data['recipe_name']),
            2: rotate_image(data['image_path'], data['recipe_name'], 100),
            3: convert_to_grayscale(data['image_path'], data['recipe_name'])
        }

        save_original(data['image_path'], data['recipe_name'])
        recipe_repository.create_recipe(data, user_id, processed_images)
        return 1
    except Exception as exc:
        return exc


def get_all_recipes():
    return [to_dict(recipe) for recipe in recipe_repository.get_all()]


def search_recipes_by_ingredients(ingredients):
    return [
        {
            'recipe': to_dict(item['recipe']),
            'matching_score': item['matching_score']
        }
        for item in recipe_repository.search_by_ingredients(ingredients)
    ]


def load_user(user_id):
    return user_repository.get_by_id(user_id)


def to_dict(recipe):
    recipe_dict = {
        column.name: getattr(recipe, column.name)
        for column in recipe.__table__.columns
    }

    if recipe.variation_paths:
        try:
            variations = json.loads(recipe.variation_paths)
            # variations הוא dict בפורמט {"1": path, "2": path, "3": path} -
            # צריך את הערכים (הנתיבים עצמם), לא את המפתחות. גם מסננים None
            # (מתמונות שהעיבוד שלהן נכשל בשרת).
            paths = variations.values() if isinstance(variations, dict) else variations
            recipe_dict['variation_paths'] = [
                path.replace('\\', '/') for path in paths if path
            ]
        except (json.JSONDecodeError, TypeError, AttributeError):
            recipe_dict['variation_paths'] = []
    else:
        recipe_dict['variation_paths'] = []

    recipe_dict['ingredients'] = [
        {
            'name': ingredient.name,
            'quantity': ingredient.quantity,
            'unit': ingredient.unit
        }
        for ingredient in recipe.ingredients
    ]

    if recipe_dict.get('image_path'):
        recipe_dict['image_path'] = recipe_dict['image_path'].replace('\\', '/')

    return recipe_dict
