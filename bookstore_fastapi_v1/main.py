# datetime: clase para manejar fechas y horas en Python
from datetime import datetime

# FastAPI:       framework web para crear APIs REST de alto rendimiento
# HTTPException: permite lanzar errores HTTP personalizados (404, 400, etc.)
# Depends:       sistema de inyección de dependencias de FastAPI
# Query:         permite definir parámetros de query string con validaciones
from fastapi import FastAPI, HTTPException, Depends, Query

# BaseModel: clase base de Pydantic para validar y serializar datos de entrada/salida
from pydantic import BaseModel

# create_engine: crea el motor de conexión a la base de datos
# String, Float, DateTime: tipos de datos para definir columnas en las tablas
# func:  permite usar funciones SQL como NOW() desde Python
# text:  permite ejecutar consultas SQL en texto plano
from sqlalchemy import create_engine, String, Float, DateTime, func, text

# DeclarativeBase:  clase base para definir modelos ORM (tablas como clases Python)
# Mapped:           define el tipo de dato Python que mapea a una columna
# mapped_column:    configura las propiedades de cada columna (PK, nullable, etc.)
# Session:          tipo de dato que representa una sesión/conexión con la BD
# sessionmaker:     fábrica que crea sesiones de base de datos
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session, sessionmaker

# Optional: indica que un parámetro puede ser None
from typing import Optional

# URL de conexión: driver://usuario:contraseña@host:puerto/base_de_datos
DATABASE_URL = "postgresql://postgres:admin@localhost:5433/bookstore_db"

# create_engine: Crea el "motor" que gestiona la conexión con la base de datos
# Es el punto central que SQLAlchemy usa para comunicarse con PostgreSQL
engine = create_engine(DATABASE_URL)

# sessionmaker: Fábrica de sesiones (cada sesión es una "conversación" con la BD)
# bind=engine       → vincula las sesiones al motor creado arriba
# autoflush=False   → no envía cambios a la BD automáticamente antes de cada consulta
# autocommit=False  → requiere hacer commit() manual para confirmar los cambios
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


#try:
#    with engine.connect() as conn:
#        conn.execute(text("SELECT 1"))
#        print("✓ Conexión exitosa")
#except Exception as e:
#    print(f"✗ Error de conexión: {e}")


# Clase base con campos de auditoría que heredarán todas las entidades
# func.now()   → genera la fecha/hora actual desde el servidor de la BD
# onupdate     → actualiza automáticamente la fecha cada vez que se modifica el registro
class Base(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now()
    )


# Modelo ORM: cada instancia de Book representa una fila en la tabla "books"
# Mapped[tipo] → define el tipo de dato Python que mapea a la columna
# mapped_column() → configura las propiedades de la columna en la tabla
class Book(Base):
    __tablename__ = "books"  # Nombre real de la tabla en PostgreSQL

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    author: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)


# Schema Pydantic: valida y serializa los datos que llegan en el request body
# Si el cliente envía datos inválidos (ej: price como texto), FastAPI retorna error 422
class BookSchema(BaseModel):
    title: str
    author: str
    price: float


# Crea las tablas en la BD si no existen (basándose en los modelos definidos arriba)
Base.metadata.create_all(bind=engine)

# Inicializa la aplicación FastAPI
app = FastAPI(title="BookStore API")


# Dependencia de inyección: provee una sesión de BD por cada request
# yield → entrega la sesión al endpoint para que la use
# finally → garantiza que la sesión se cierre aunque ocurra un error
def get_db():
    db = SessionLocal()
    try:
        yield db  # El endpoint recibe y usa la sesión aquí
    finally:
        db.close()  # Se ejecuta siempre al terminar el request


# ==================== ENDPOINTS CRUD ====================
#
# Estándar de status_code en el decorador:
#   200 = OK (respuesta exitosa con datos)
#   201 = Created (recurso creado exitosamente)
#   204 = No Content (operación exitosa, sin datos en respuesta)
#
# Los errores se manejan con HTTPException dentro de la función:
#   404 = Not Found (recurso no existe)
#   422 = Validation Error (datos inválidos, lo lanza Pydantic automáticamente)

# GET /books → Listar todos los libros
@app.get("/books", status_code=200)
def get_all(db: Session = Depends(get_db)):
    return db.query(Book).all()


# ==================== FILTROS ====================
#
# IMPORTANTE: /books/filter y /books/paginate deben estar ANTES de /books/{book_id}
# porque FastAPI evalúa las rutas en orden. Si {book_id} está primero,
# interpreta "filter" y "paginate" como un ID y falla.
#
# ¿Qué es Query()?
# Query() es de FastAPI. Define parámetros que van en la URL después del "?".
# Ejemplo: GET /books/filter?author=martin&min_price=20
#
# ¿Qué significan las validaciones de Query?
#   ge = greater or equal (mayor o igual)  → ge=0 significa: valor >= 0
#   gt = greater than (mayor que)          → gt=0 significa: valor > 0
#   le = less or equal (menor o igual)     → le=100 significa: valor <= 100
#   lt = less than (menor que)             → lt=100 significa: valor < 100
#
# Si el usuario envía min_price=-5, FastAPI rechaza con 422 porque ge=0 exige >= 0.
#
# Query(None, ...) → el parámetro es opcional. Si no se envía, vale None.
# Query(10, ...)   → el parámetro tiene valor por defecto 10.

# GET /books/filter → Filtrar libros por autor, título y/o rango de precio
#
# Todos los parámetros son opcionales. Se pueden combinar:
#   GET /books/filter?author=martin
#   GET /books/filter?title=clean
#   GET /books/filter?min_price=20&max_price=50
#   GET /books/filter?author=martin&min_price=30
@app.get("/books/filter", status_code=200)
def filter_books(
    author: Optional[str] = Query(None, description="Filtrar por autor (búsqueda parcial)"),
    title: Optional[str] = Query(None, description="Filtrar por título (búsqueda parcial)"),
    min_price: Optional[float] = Query(None, ge=0, description="Precio mínimo"),
    max_price: Optional[float] = Query(None, ge=0, description="Precio máximo"),
    db: Session = Depends(get_db),
):
    query = db.query(Book)

    # ilike = LIKE de SQL pero sin importar mayúsculas/minúsculas
    # f"%{author}%" = busca el texto en cualquier posición del campo
    if author:
        query = query.filter(Book.author.ilike(f"%{author}%"))
    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))
    if min_price is not None:
        query = query.filter(Book.price >= min_price)
    if max_price is not None:
        query = query.filter(Book.price <= max_price)

    # Cuando se combinan filtros, funcionan como AND:
    # ?author=martin&min_price=40 → autor contiene "martin" Y precio >= 40
    return query.all()


# ==================== PAGINACIÓN ====================
#
# ¿Para qué sirve paginar?
# Si tienes 10,000 libros, devolver todos en una sola respuesta es lento
# y consume mucha memoria. La paginación divide los resultados en "páginas".
#
# ¿Cómo funciona?
#   page = número de página (empieza en 1)
#   size = cuántos resultados por página
#
# Internamente usa offset y limit de SQL:
#   offset = cuántos registros saltar = (page - 1) * size
#   limit  = cuántos registros devolver = size
#
# Ejemplo con 10 libros y size=3:
#   page=1 → offset=0,  limit=3 → libros 1, 2, 3
#   page=2 → offset=3,  limit=3 → libros 4, 5, 6
#   page=3 → offset=6,  limit=3 → libros 7, 8, 9
#   page=4 → offset=9,  limit=3 → libro 10
#   page=5 → offset=12, limit=3 → [] (vacío, no hay más)

# GET /books/paginate → Listar libros con paginación
@app.get("/books/paginate", status_code=200)
def paginate_books(
    page: int = Query(1, ge=1, description="Número de página (empieza en 1)"),
    size: int = Query(10, ge=1, le=100, description="Resultados por página (máx 100)"),
    db: Session = Depends(get_db),
):
    query = db.query(Book)

    # Cuenta el total ANTES de paginar
    total = query.count()

    # offset = cuántos registros saltar
    offset = (page - 1) * size
    books = query.offset(offset).limit(size).all()

    # Total de páginas redondeando hacia arriba
    total_pages = (total + size - 1) // size

    return {
        "data": books,
        "total": total,
        "page": page,
        "size": size,
        "pages": total_pages,
    }


# ==================== RUTAS DINÁMICAS ====================
# IMPORTANTE: Estas rutas van DESPUÉS de las rutas fijas (/books/filter, /books/paginate)
# porque {book_id} es un comodín que atrapa cualquier texto.

# GET /books/{id} → Buscar un libro por ID
@app.get("/books/{book_id}", status_code=200)
def get_by_id(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return book


# POST /books → Crear un nuevo libro
@app.post("/books", status_code=201)
def create(book: BookSchema, db: Session = Depends(get_db)):
    #new_book.id = None, new_book.created_at = None
    new_book = Book(title=book.title, author=book.author, price=book.price)
    # new_book.id = None (sigue sin ID, solo está en la sesión)
    db.add(new_book)
    # PostgreSQL ejecuta: INSERT INTO books (title, author, price) VALUES (...)
    # El libro YA existe en la BD con id=1, pero Python aún no lo sabe
    db.commit()
    # Ejecuta: SELECT * FROM books WHERE id=1
    # Ahora new_book.id = 1, new_book.created_at = 2026-02-24T..., etc.
    db.refresh(new_book)
    return new_book


# PUT /books/{id} → Actualizar todos los campos de un libro existente
@app.put("/books/{book_id}", status_code=200)
def update(book_id: int, book: BookSchema, db: Session = Depends(get_db)):
    existing = db.query(Book).filter(Book.id == book_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    existing.title = book.title
    existing.author = book.author
    existing.price = book.price
    db.commit()
    db.refresh(existing)
    return existing


# DELETE /books/{id} → Eliminar un libro
@app.delete("/books/{book_id}", status_code=204)
def delete(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    db.delete(book)
    db.commit()
    return