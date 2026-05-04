from app.database import SessionLocal
from app.models import Product

def add_products():
    db = SessionLocal()
    try:
        product1 = Product(title="Клавиатура", price=2500.0, count=10)
        product2 = Product(title="Мышь", price=1200.0, count=25)
        db.add(product1)
        db.add(product2)
        db.commit()
        print("Записи добавлены")
    except Exception as e:
        db.rollback()
        print(f"Ошибка: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    add_products()