from sqladmin import ModelView
from app.db.models import User

class UserAdmin(ModelView, model=User):
    name = "Пользователь"
    name_plural = "Пользователи"


    column_list = [User.id, User.username, User.email, User.is_verified, User.is_admin]
    column_searchable_list = [User.username, User.email]
    column_sortable_list = [User.id, User.is_verified, User.is_admin]
    form_excluded_columns = [User.hashed_password]
    can_create = True
    can_edit = True
    can_delete = True
    can_view_details = True