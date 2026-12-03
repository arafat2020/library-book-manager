from .book_lookup import get_book


def read_book(book_id):
    return get_book(book_id).to_dict()
