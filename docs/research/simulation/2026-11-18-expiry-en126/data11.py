"""Read-only sealed books and causal features required by this round only."""
import round11  # noqa: F401
import data8,signals8,families9


def load():
    books,bindings=data8.historical_books()
    import policies11
    for book in books.values():
        signals8.prepare(book); families9.prepare9(book)
    policies11.prepare(books)
    return books,bindings
