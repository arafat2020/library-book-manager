from app import create_app, database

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
    with db:
        for book in SAMPLE_BOOKS:
            db.execute(
                """
                INSERT INTO books (title, author, category, published_year)
                SELECT ?, ?, ?, ?
                WHERE NOT EXISTS (SELECT 1 FROM books WHERE title = ? AND author = ?)
                """,
                (*book, *book[:2]),
            )


if __name__ == "__main__":
    with create_app().app_context():
        seed(database())
    print("Sample books are ready.")
