from sqlalchemy import ForeignKey, Index, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class Loan(Base):
    """Represents a checkout and optional return event for a book."""

    __tablename__ = "loans"
    __table_args__ = (
        Index("ix_loans_book_id", "book_id"),
        Index("ix_loans_borrowed_at", "borrowed_at"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int | None] = mapped_column(
        ForeignKey("books.id", ondelete="SET NULL"), nullable=True
    )
    book_title: Mapped[str] = mapped_column(Text)
    book_author: Mapped[str] = mapped_column(Text)
    borrower_name: Mapped[str] = mapped_column(Text)
    borrowed_at: Mapped[str] = mapped_column(
        Text, server_default=text("(strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))")
    )
    returned_at: Mapped[str | None] = mapped_column(Text, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "book_id": self.book_id,
            "book_title": self.book_title,
            "book_author": self.book_author,
            "borrower_name": self.borrower_name,
            "borrowed_at": self.borrowed_at,
            "returned_at": self.returned_at,
            "status": "returned" if self.returned_at is not None else "borrowed",
        }
