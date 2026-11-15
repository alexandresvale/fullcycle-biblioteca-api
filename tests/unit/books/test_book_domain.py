from uuid import uuid4

import pytest

from src.core.exceptions import DomainError
from src.modules.books.domain.entities.book import Book
from src.modules.books.domain.exceptions import BookUnavailableError


def test_book_initializes_available_copies_equal_to_total_and_normalizes_isbn() -> None:
    book = Book(
        title="  Clean Architecture  ",
        author="  Robert C. Martin  ",
        isbn="978-0-13-449416-6",
        total_copies=3,
    )

    assert book.title == "Clean Architecture"
    assert book.author == "Robert C. Martin"
    assert book.isbn == "9780134494166"
    assert book.total_copies == 3
    assert book.available_copies == 3
    assert book.has_available_copy() is True


def test_book_accepts_isbn_10_with_trailing_x() -> None:
    book = Book(
        title="Domain-Driven Design",
        author="Eric Evans",
        isbn="0-8044-2957-x",
        total_copies=1,
    )
    assert book.isbn == "080442957X"


def test_book_allocate_and_release_copy() -> None:
    book = Book(
        title="Refactoring",
        author="Martin Fowler",
        isbn="9780134757599",
        total_copies=1,
    )

    book.allocate_copy()
    assert book.available_copies == 0
    assert book.has_available_copy() is False

    with pytest.raises(BookUnavailableError):
        book.allocate_copy()

    book.release_copy()
    assert book.available_copies == 1

    with pytest.raises(DomainError):
        book.release_copy()


@pytest.mark.parametrize(
    ("title", "author", "isbn", "total_copies", "available_copies"),
    [
        ("", "Author", "9780134494166", 1, None),
        ("A" * 201, "Author", "9780134494166", 1, None),
        ("Title", "   ", "9780134494166", 1, None),
        ("Title", "A" * 151, "9780134494166", 1, None),
        ("Title", "Author", "12345", 1, None),
        ("Title", "Author", "9780134494166", 0, None),
        ("Title", "Author", "9780134494166", 2, -1),
        ("Title", "Author", "9780134494166", 2, 3),
    ],
)
def test_book_invariants_raise_domain_error(
    title: str,
    author: str,
    isbn: str,
    total_copies: int,
    available_copies: int | None,
) -> None:
    with pytest.raises(DomainError):
        Book(
            title=title,
            author=author,
            isbn=isbn,
            total_copies=total_copies,
            available_copies=available_copies,
        )


def test_reserve_allocate_and_release_copy_lifecycle() -> None:
    book = Book(
        title="Domain-Driven Design",
        author="Eric Evans",
        isbn="9780321125217",
        total_copies=2,
    )

    book.reserve_copy()
    assert book.available_copies == 1
    assert book.has_available_copy() is True

    book.allocate_copy()
    assert book.available_copies == 0
    assert book.has_available_copy() is False

    with pytest.raises(BookUnavailableError) as exc_info:
        book.reserve_copy()
    assert isinstance(exc_info.value, DomainError)

    book.release_copy()
    assert book.available_copies == 1
    book.release_copy()
    assert book.available_copies == 2

    with pytest.raises(DomainError):
        book.release_copy()


def test_encapsulation_prevents_invalid_direct_copy_mutation() -> None:
    book = Book(
        title="Refactoring",
        author="Martin Fowler",
        isbn="9780134757599",
        total_copies=2,
        available_copies=1,
        id=uuid4(),
    )

    with pytest.raises(DomainError):
        book.available_copies = -1
    assert book.available_copies == 1

    with pytest.raises(DomainError):
        book.available_copies = 3
    assert book.available_copies == 1

    with pytest.raises(DomainError):
        book.total_copies = 0
    assert book.total_copies == 2

    with pytest.raises(DomainError):
        book.available_copies = True  # type: ignore[assignment]
    assert book.available_copies == 1


def test_encapsulation_protects_title_author_and_isbn_mutations() -> None:
    book = Book(
        title="Refactoring",
        author="Martin Fowler",
        isbn="9780134757599",
        total_copies=2,
    )

    book.title = "  Refactoring (2nd Ed.)  "
    book.author = "  Martin Fowler  "
    book.isbn = "978-0-13-235088-4"
    assert book.title == "Refactoring (2nd Ed.)"
    assert book.author == "Martin Fowler"
    assert book.isbn == "9780132350884"

    with pytest.raises(DomainError):
        book.title = "   "
    assert book.title == "Refactoring (2nd Ed.)"

    with pytest.raises(DomainError):
        book.title = 123  # type: ignore[assignment]
    assert book.title == "Refactoring (2nd Ed.)"

    with pytest.raises(DomainError):
        book.author = ""
    assert book.author == "Martin Fowler"

    with pytest.raises(DomainError):
        book.isbn = "invalid-isbn"
    assert book.isbn == "9780132350884"

    with pytest.raises(DomainError):
        book.isbn = 9780132350884  # type: ignore[assignment]
    assert book.isbn == "9780132350884"
