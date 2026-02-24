# ==================== CAPA SERVICIO (NEGOCIO) ====================
# Responsabilidad: lógica de negocio y validaciones.
# Usa el repositorio para acceder a datos.
# Lanza excepciones cuando algo no cumple las reglas del negocio.

from typing import Optional
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories import author_repository, book_repository
from app.schemas import BookCreate, BookUpdate


def list_books(db: Session):
    return book_repository.get_all(db)


def get_book(db: Session, book_id: int):
    book = book_repository.get_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return book


def create_book(db: Session, data: BookCreate):
    # Regla de negocio: el autor debe existir
    author = author_repository.get_by_id(db, data.author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    return book_repository.create(db, **data.model_dump())


def update_book(db: Session, book_id: int, data: BookUpdate):
    book = book_repository.get_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    # exclude_unset=True → solo incluye campos que el usuario envió
    updates = data.model_dump(exclude_unset=True)
    return book_repository.update(db, book, updates)


def delete_book(db: Session, book_id: int):
    book = book_repository.get_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    book_repository.delete(db, book)


def filter_books(
    db: Session,
    author: Optional[str] = None,
    title: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
):
    return book_repository.filter_books(db, author, title, min_price, max_price)


def paginate_books(db: Session, page: int, size: int):
    return book_repository.paginate(db, page, size)
