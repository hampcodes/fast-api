# ==================== CAPA RUTA (PRESENTACIÓN) ====================
# Responsabilidad: recibir peticiones HTTP y devolver respuestas.
# Delega la lógica al servicio. No accede a la BD directamente.

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.schemas import BookCreate, BookUpdate, BookPublic
from app.services import book_service

router = APIRouter(prefix="/books", tags=["Books"])


# ==================== CRUD ====================

# GET /books → Listar todos
@router.get("", status_code=200, response_model=List[BookPublic])
def list_books(db: Session = Depends(get_db)):
    return book_service.list_books(db)


# ==================== FILTROS ====================
# IMPORTANTE: rutas fijas (/filter, /paginate) ANTES de /{book_id}
# porque FastAPI evalúa en orden y {book_id} atrapa cualquier texto.
#
# Query() define parámetros en la URL después del "?":
#   ge = greater or equal (mayor o igual)  → ge=0: valor >= 0
#   gt = greater than (mayor que)          → gt=0: valor > 0
#   le = less or equal (menor o igual)     → le=100: valor <= 100
#   Query(None) → opcional, si no se envía vale None

# GET /books/filter → Filtrar por autor, título, rango de precio
@router.get("/filter", status_code=200, response_model=List[BookPublic])
def filter_books(
    author: Optional[str] = Query(None, description="Filtrar por autor (búsqueda parcial)"),
    title: Optional[str] = Query(None, description="Filtrar por título (búsqueda parcial)"),
    min_price: Optional[float] = Query(None, ge=0, description="Precio mínimo"),
    max_price: Optional[float] = Query(None, ge=0, description="Precio máximo"),
    db: Session = Depends(get_db),
):
    return book_service.filter_books(db, author, title, min_price, max_price)


# ==================== PAGINACIÓN ====================
# offset = cuántos registros saltar = (page - 1) * size
# limit  = cuántos registros devolver = size
#
# Ejemplo con 10 libros y size=3:
#   page=1 → offset=0,  limit=3 → libros 1, 2, 3
#   page=2 → offset=3,  limit=3 → libros 4, 5, 6
#   page=3 → offset=6,  limit=3 → libros 7, 8, 9

# GET /books/paginate → Listar con paginación
@router.get("/paginate", status_code=200)
def paginate_books(
    page: int = Query(1, ge=1, description="Número de página (empieza en 1)"),
    size: int = Query(10, ge=1, le=100, description="Resultados por página (máx 100)"),
    db: Session = Depends(get_db),
):
    return book_service.paginate_books(db, page, size)


# ==================== RUTAS DINÁMICAS ====================
# {book_id} va DESPUÉS de /filter y /paginate

# GET /books/{id} → Buscar por ID
@router.get("/{book_id}", status_code=200, response_model=BookPublic)
def get_book(book_id: int, db: Session = Depends(get_db)):
    return book_service.get_book(db, book_id)


# POST /books → Crear libro
@router.post("", status_code=201, response_model=BookPublic)
def create_book(data: BookCreate, db: Session = Depends(get_db)):
    return book_service.create_book(db, data)


# PUT /books/{id} → Actualizar libro (parcial)
@router.put("/{book_id}", status_code=200, response_model=BookPublic)
def update_book(book_id: int, data: BookUpdate, db: Session = Depends(get_db)):
    return book_service.update_book(db, book_id, data)


# DELETE /books/{id} → Eliminar libro
@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book_service.delete_book(db, book_id)
    return
