# ==================== CAPA REPOSITORIO (DATOS) ====================
# Responsabilidad: ejecutar queries a la base de datos.
# No conoce FastAPI, HTTP, ni schemas. Solo trabaja con SQLAlchemy.

from sqlalchemy.orm import Session
from app.models import Author


def get_all(db: Session) -> list[Author]:
    return db.query(Author).all()


def get_by_id(db: Session, author_id: int) -> Author | None:
    return db.query(Author).filter(Author.id == author_id).first()


def get_by_email(db: Session, email: str) -> Author | None:
    return db.query(Author).filter(Author.email == email).first()


def create(db: Session, name: str, email: str) -> Author:
    author = Author(name=name, email=email)
    db.add(author)
    db.commit()
    db.refresh(author)
    return author
