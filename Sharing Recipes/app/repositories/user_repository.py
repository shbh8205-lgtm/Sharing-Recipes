from app.extensions import SessionLocal
from app.models.user import User


class UserRepository:
    def __init__(self, session_factory=None):
        self.session_factory = session_factory or SessionLocal

    def _session(self):
        return self.session_factory()

    def get_by_id(self, user_id):
        session = self._session()
        try:
            return session.query(User).filter_by(user_id=user_id).one_or_none()
        finally:
            session.close()

    def create_user(self, user_id, name, email, role, is_approved_uploader, password):
        session = self._session()
        try:
            user = User(
                user_id=user_id,
                name=name,
                email=email,
                role=role,
                is_approved_uploader=is_approved_uploader,
                password=password
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            return user
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def save(self, user):
        session = self._session()
        try:
            session.add(user)
            session.commit()
            session.refresh(user)
            return user
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def delete(self, user_id):
        session = self._session()
        try:
            user = session.query(User).filter_by(user_id=user_id).one_or_none()
            if not user:
                return False

            session.delete(user)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
