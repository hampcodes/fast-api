# ==================== CAPA SERVICIO (NEGOCIO) ====================
# Responsabilidad: lógica de negocio y validaciones.
# Usa el repositorio para acceder a datos.
# Lanza excepciones cuando algo no cumple las reglas del negocio.

from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories import author_repository
from app.schemas import AuthorCreate


def list_authors(db: Session):
    return author_repository.get_all(db)


def create_author(db: Session, data: AuthorCreate):
    # Regla de negocio: no se puede repetir el email
    existing = author_repository.get_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=409, detail="Ya existe un autor con ese email")
    return author_repository.create(db, name=data.name, email=data.email)
