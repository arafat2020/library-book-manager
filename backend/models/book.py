from sqlalchemy import Boolean, CheckConstraint, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint("is_borrowed IN (0, 1)"),
        CheckConstraint(
            "(is_borrowed = 0 AND borrower_name IS NULL) OR "
            "(is_borrowed = 1 AND borrower_name IS NOT NULL)"
        ),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    author: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(Text, server_default="")
    published_year: Mapped[int]
    is_borrowed: Mapped[bool] = mapped_column(Boolean, server_default=text("0"))
    borrower_name: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(
        Text, server_default=text("(strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))")
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "category": self.category,
            "published_year": self.published_year,
            "is_borrowed": self.is_borrowed,
            "borrower_name": self.borrower_name,
            "created_at": self.created_at,
        }
