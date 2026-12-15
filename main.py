from sqlalchemy import select
from database import SessionLocal
from models.category import Category

with SessionLocal() as session:
    statement = select(Category)
    categories = session.scalars(statement).all()

    for category in categories:
        print(category.id, category.name)