from sqlalchemy import insert, literal, select
from werkzeug.security import generate_password_hash

from app import create_app
from database import database
from models import Book, User

SAMPLE_BOOKS = [
    ("A Brief History of Time", "Stephen Hawking", "Science", 1988),
    ("Silent Spring", "Rachel Carson", "Science", 1962),
    ("Cosmos", "Carl Sagan", "Science", 1980),
    ("The Hobbit", "J. R. R. Tolkien", "Fiction", 1937),
    ("Things Fall Apart", "Chinua Achebe", "Fiction", 1958),
    ("Beloved", "Toni Morrison", "Fiction", 1987),
    ("The Left Hand of Darkness", "Ursula K. Le Guin", "Fiction", 1969),
    ("The Guns of August", "Barbara W. Tuchman", "History", 1962),
    ("Postwar", "Tony Judt", "History", 2005),
    ("The Silk Roads", "Peter Frankopan", "History", 2015),
]


def seed(db):
    with db.begin():
        for title, author, category, year in SAMPLE_BOOKS:
            existing = select(Book.id).where(Book.title == title, Book.author == author)
            values = select(literal(title), literal(author), literal(category), literal(year))
            db.execute(insert(Book).from_select(
                ["title", "author", "category", "published_year"],
                values.where(~existing.exists()),
            ))

        existing_user = select(User.id).where(User.username == "librarian")
        user_values = select(
            literal("librarian"),
            literal("Head Librarian"),
            literal(generate_password_hash("library123")),
        )
        db.execute(insert(User).from_select(
            ["username", "display_name", "password_hash"],
            user_values.where(~existing_user.exists()),
        ))


if __name__ == "__main__":
    with create_app().app_context():
        seed(database())
    print("Sample books and demo staff account are ready.")
