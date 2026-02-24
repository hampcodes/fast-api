from datetime import datetime
from sqlalchemy import create_engine, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session, sessionmaker


# ==================== CONEXIÓN ====================

DATABASE_URL = "postgresql://postgres:admin@localhost:5433/bookstore_db"

engine = create_engine(DATABASE_URL)

# autoflush=False  → no envía cambios automáticamente antes de cada consulta
# autocommit=False → requiere commit() manual para confirmar cambios
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# ==================== BASE ====================
# Clase base con campos de auditoría que heredan todos los modelos

class Base(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now()
    )


# ==================== DEPENDENCIA ====================
# Provee una sesión de BD por cada request

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
