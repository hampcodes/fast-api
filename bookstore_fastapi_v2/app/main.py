from fastapi import FastAPI
from app.database import engine, Base
from app.routes.author_routes import router as author_router
from app.routes.book_routes import router as book_router

# Crea las tablas en la BD si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(title="BookStore API v2")

# Registra las rutas de cada entidad
app.include_router(author_router)
app.include_router(book_router)
