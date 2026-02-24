# ==================== CAPA RUTA (PRESENTACIÓN) ====================
# Responsabilidad: recibir peticiones HTTP y devolver respuestas.
# Delega la lógica al servicio. No accede a la BD directamente.

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas import AuthorCreate, AuthorPublic
from app.services import author_service

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("", status_code=200, response_model=List[AuthorPublic])
def list_authors(db: Session = Depends(get_db)):
    return author_service.list_authors(db)


@router.post("", status_code=201, response_model=AuthorPublic)
def create_author(data: AuthorCreate, db: Session = Depends(get_db)):
    return author_service.create_author(db, data)
