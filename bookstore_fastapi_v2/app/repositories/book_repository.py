# ==================== CAPA REPOSITORIO (DATOS) ====================
# Responsabilidad: ejecutar queries a la base de datos.
# No conoce FastAPI, HTTP, ni schemas. Solo trabaja con SQLAlchemy.

from typing import Optional
from sqlalchemy.orm import Session
from app.models import Book


def get_all(db: Session) -> list[Book]:
    return db.query(Book).all()


def get_by_id(db: Session, book_id: int) -> Book | None:
    return db.query(Book).filter(Book.id == book_id).first()


def create(db: Session, **kwargs) -> Book:
    book = Book(**kwargs)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


def update(db: Session, book: Book, updates: dict) -> Book:
    for key, value in updates.items():
        setattr(book, key, value)
    db.commit()
    db.refresh(book)
    return book


def delete(db: Session, book: Book) -> None:
    db.delete(book)
    db.commit()


def filter_books(
    db: Session,
    author: Optional[str] = None,
    title: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
) -> list[Book]:
    from app.models import Author
    query = db.query(Book)
    # author ahora es una relación (no texto). Se necesita JOIN con la tabla authors
    # para filtrar por nombre del autor.
    if author:
        query = query.join(Author).filter(Author.name.ilike(f"%{author}%"))
    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))
    if min_price is not None:
        query = query.filter(Book.price >= min_price)
    if max_price is not None:
        query = query.filter(Book.price <= max_price)
    return query.all()


def paginate(db: Session, page: int, size: int) -> dict:
    query = db.query(Book)
    total = query.count()
    offset = (page - 1) * size
    books = query.offset(offset).limit(size).all()
    total_pages = (total + size - 1) // size
    return {
        "data": books,
        "total": total,
        "page": page,
        "size": size,
        "pages": total_pages,
    }
