import requests

base_url = 'http://127.0.0.1:5000/'

data = {
    'recipe_name': 'pancake',
    'ingredients_list': [
        {'name': 'קמח', 'quantity': 2, 'unit': 'כוס'},
        {'name': 'סוכר', 'quantity': 1, 'unit': 'כף'},
        {'name': 'ביצים', 'quantity': 2, 'unit': 'יחידה'},
    ],
    'type': 'parve',
    'instructions': 'mix and bake',
    'image_path': r"C:\Users\This User\Pictures\Saved Pictures\pancake.jpg"
}

user = {
    'name': 'sss',
    'user_id': 987654321,
    'email': 'sss@gmail.com',
    'password': '321'
}

#
response3=requests.patch(f"{base_url}/api/be_uploader", json={'user_id': 987654321})
print(response3.status_code)
#
# response1 = requests.delete(f"{base_url}/delete_user", json={'user_id':1})
# print(response1.status_code)
#
# response2 = requests.get(f"{base_url}all_recipes")
# print(response2.text)
#
# response = requests.post(f"{base_url}/log_in", json={'user_id': 1234, 'password':'123'})
# print(response.status_code)
#
# response = requests.post(f"{base_url}/add_recipe", json=data)
# print(response.status_code)

session = requests.Session()
# response = requests.post(f"{base_url}/api/sign_up", json=user)
# print(response.status_code)
# # בקשה ראשונה
# response = session.post(f"{base_url}/log_in", json={'user_id': 123456789, 'password':'123'})
# print(response.status_code)
#
# # בקשה שנייה
response = session.post(f"{base_url}/api/add_recipe", json=data)
print(response.status_code)

# response = requests.patch(f"{base_url}/give_permission", json={'user_id': 12345678})
# print(response.status_code)
