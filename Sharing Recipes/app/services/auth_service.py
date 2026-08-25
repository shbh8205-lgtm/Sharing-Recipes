import bcrypt

from app.models.user import UserRole
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, user_repository=None):
        self.user_repository = user_repository or UserRepository()

    def register_user(self, payload, admin_id=None):
        user_id = payload['user_id']
        is_admin = str(admin_id) == str(user_id) if admin_id else False

        password = bcrypt.hashpw(payload['password'].encode('utf-8'), bcrypt.gensalt())
        return self.user_repository.create_user(
            user_id=user_id,
            name=payload['name'],
            email=payload['email'],
            role=UserRole.Manager if is_admin else UserRole.Simple,
            is_approved_uploader=is_admin,
            password=password.hex()
        )

    def authenticate_user(self, user_id, password):
        user = self.user_repository.get_by_id(user_id)
        if not user:
            return None

        if bcrypt.checkpw(password.encode('utf-8'), bytes.fromhex(user.password)):
            return user

        return None

    def request_uploader_role(self, user_id):
        """Step 1: a regular user asks to become a content uploader.
        This only flags the request (role -> Content); it does NOT grant
        upload permission by itself, so a user can't self-approve."""
        user = self.user_repository.get_by_id(user_id)
        if not user:
            return None

        user.role = UserRole.Content
        return self.user_repository.save(user)

    def approve_uploader(self, target_user_id):
        """Step 2: a Manager approves a pending Content-role request."""
        user = self.user_repository.get_by_id(target_user_id)
        if not user:
            return None, 'User not found'

        if user.role != UserRole.Content:
            return None, f'{user.name} did not request uploader permission'

        user.is_approved_uploader = True
        return self.user_repository.save(user), None

    def delete_user(self, target_user_id):
        return self.user_repository.delete(target_user_id)
