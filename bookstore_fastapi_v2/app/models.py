from typing import Optional, List
from sqlalchemy import String, Float, Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


# ==================== AUTHOR ====================

class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    # Relación uno a muchos: un autor tiene muchos libros
    # back_populates conecta ambos lados (Author.books ↔ Book.author)
    books: Mapped[List["Book"]] = relationship(back_populates="author")


# ==================== BOOK ====================

class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    genre: Mapped[str] = mapped_column(String(50), nullable=False)
    isbn: Mapped[str] = mapped_column(String(13), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, default=None)

    # Clave foránea: conecta cada libro con un autor
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"), nullable=False)

    # Relación inversa: book.author devuelve el objeto Author
    author: Mapped["Author"] = relationship(back_populates="books")
