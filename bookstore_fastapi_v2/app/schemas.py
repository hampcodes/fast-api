from typing import Optional
from pydantic import BaseModel, Field, field_validator, ConfigDict


# ==================== AUTHOR SCHEMAS ====================

class AuthorCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., max_length=100)


class AuthorPublic(BaseModel):
    id: int
    name: str
    email: str

    # Permite a Pydantic leer datos desde objetos SQLAlchemy (no solo diccionarios)
    model_config = ConfigDict(from_attributes=True)


# ==================== BOOK SCHEMAS ====================

# Para crear libros (POST): todos los campos obligatorios
class BookCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    price: float = Field(..., gt=0)
    year: int = Field(..., ge=1000, le=2100)
    genre: str = Field(..., min_length=2, max_length=50)
    isbn: str = Field(..., min_length=13, max_length=13)
    description: Optional[str] = None
    author_id: int

    # Validación personalizada: ISBN solo puede contener números
    @field_validator("isbn")
    @classmethod
    def isbn_must_be_digits(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("El ISBN debe contener solo números")
        return v


# Para actualizar libros (PUT): todos los campos opcionales
class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    price: Optional[float] = Field(None, gt=0)
    year: Optional[int] = Field(None, ge=1000, le=2100)
    genre: Optional[str] = Field(None, min_length=2, max_length=50)
    description: Optional[str] = None


# Para respuestas (GET): define qué campos ve el usuario
class BookPublic(BaseModel):
    id: int
    title: str
    price: float
    year: int
    genre: str
    isbn: str
    description: Optional[str] = None
    author: AuthorPublic  # Incluye los datos del autor en la respuesta

    model_config = ConfigDict(from_attributes=True)
