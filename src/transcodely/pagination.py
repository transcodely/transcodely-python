"""Cursor pagination helper.

Every ``list`` method returns a :class:`Page` you can iterate manually or via
``.auto_paging_iter()`` to walk every result lazily.

Cursors are opaque strings minted by the API (``pagination.next_cursor``, or
``next_page_token`` on the token-paged lists). Pass one back unchanged, with
the same filters, to get the next page; never build or parse one. An empty
cursor means there are no more pages.
"""

from __future__ import annotations

from collections.abc import Callable, Generator, Iterator
from dataclasses import dataclass
from typing import Generic, TypeVar

from .errors import APIError

T = TypeVar("T")


@dataclass
class PageContents(Generic[T]):
    items: list[T]
    next_cursor: str | None


class Page(Generic[T]):
    """A single page of results plus an opt-in iterator across all pages.

    ``start_cursor`` is the cursor the first page is fetched with (``None`` for
    the beginning of the list); list methods take it as ``cursor=``, so a walk
    saved as ``page.next_cursor`` can be resumed later.
    """

    def __init__(
        self,
        fetcher: Callable[[str | None], PageContents[T]],
        *,
        start_cursor: str | None = None,
    ) -> None:
        self._fetcher = fetcher
        self._start = start_cursor or None
        self._first: PageContents[T] | None = None

    @property
    def items(self) -> list[T]:
        return self._first_page().items

    @property
    def next_cursor(self) -> str | None:
        """Opaque cursor of the page after this one, ``None`` on the last page."""
        return self._first_page().next_cursor

    def __iter__(self) -> Iterator[T]:
        return iter(self._first_page().items)

    def auto_paging_iter(self) -> Generator[T, None, None]:
        """Yield every item, transparently fetching subsequent pages.

        Each page is requested with the cursor the previous page returned,
        unchanged; the walk ends on an empty cursor. A cursor the API already
        handed out in this walk raises :class:`~transcodely.APIError` instead
        of fetching the same pages forever.
        """
        cursor = self._start
        seen: set[str] = set() if cursor is None else {cursor}
        while True:
            page = self._fetcher(cursor)
            yield from page.items
            if not page.next_cursor:
                return
            if page.next_cursor in seen:
                raise APIError(
                    "the API returned a page cursor it had already returned in this "
                    "walk; stopping instead of fetching the same pages again",
                    code="pagination_cursor_repeated",
                )
            seen.add(page.next_cursor)
            cursor = page.next_cursor

    def _first_page(self) -> PageContents[T]:
        if self._first is None:
            self._first = self._fetcher(self._start)
        return self._first
