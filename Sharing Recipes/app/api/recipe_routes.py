from flask import Blueprint, jsonify, request, session

from app.services.recipe_service import add_recipe, get_all_recipes, requires_content_role, search_recipes_by_ingredients


recipe_bp = Blueprint('recipe_bp', __name__)


@recipe_bp.route('/recipes', methods=['GET'])
def get_all_recipes_route():
    recipes = get_all_recipes()
    return jsonify(recipes), 200


@recipe_bp.route('/search', methods=['POST'])
def search_recipes_route():
    data = request.get_json(silent=True) or {}
    ingredients = data.get('ingredients', [])

    if not ingredients:
        return jsonify({'error': 'No ingredients provided'}), 400

    results = search_recipes_by_ingredients(ingredients)
    return jsonify(results), 200


@recipe_bp.route('/add_recipe', methods=['POST'])
@requires_content_role
def add_recipe_route():
    data = request.get_json(silent=True) or {}
    user_id = session.get('user_id')

    if not user_id:
        return jsonify({'error': 'User not logged in'}), 401

    result = add_recipe(data, int(user_id))
    if isinstance(result, tuple):
        return result

    if result == 1:
        return jsonify({'message': 'Recipe added successfully!'}), 201

    return jsonify({'error': str(result)}), 500
