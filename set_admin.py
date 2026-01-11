"""
Скрипт для установки прав администратора пользователю
"""
from app.db.session import SessionLocal
from app.db.models import User

def set_admin(email: str, is_admin: bool = True):
    """Установить права администратора пользователю по email"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            print(f" Пользователь с email {email} не найден")
            return False

        user.is_admin = is_admin
        db.commit()

        status = "администратором" if is_admin else "обычным пользователем"
        print(f" Пользователь {user.username} ({user.email}) теперь {status}")
        return True
    finally:
        db.close()

def list_users():
    """Показать всех пользователей"""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        if not users:
            print(" Пользователей не найдено")
            return

        print("\n Список пользователей:")
        print("-" * 80)
        print(f"{'ID':<5} {'Username':<20} {'Email':<30} {'Admin':<8} {'Verified':<10}")
        print("-" * 80)
        for user in users:
            admin_status = " Да" if user.is_admin else " Нет"
            verified_status = " Да" if user.is_verified else " Нет"
            print(f"{user.id:<5} {user.username:<20} {user.email:<30} {admin_status:<8} {verified_status:<10}")
        print("-" * 80)
    finally:
        db.close()

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Использование:")
        print("  python set_admin.py list                    # показать всех пользователей")
        print("  python set_admin.py <email>                 # установить права администратора")
        print("  python set_admin.py <email> remove          # убрать права администратора")
        print("\nПример:")
        print("  python set_admin.py user@example.com")
        sys.exit(1)

    command = sys.argv[1]

    if command == "list":
        list_users()
    else:
        email = command
        is_admin = True if len(sys.argv) < 3 or sys.argv[2] != "remove" else False
        set_admin(email, is_admin)
