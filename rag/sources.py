"""Source links for chat answers, LOCAL site only (owner request 2026-11-14).

search_vault gives each passage a short tag such as [S:bcd]. The tag is the
passage's row id in vault.db (chunks.id) written in the letters a-z, so it holds
no digits: the figure checks (rewrite.keeps_facts, verify.py) never mistake a
tag for a figure. The model writes the tag after the sentence that uses the
passage; the frontend shows the tag as a link to the book, and a click opens a
sidebar fed by the two routes below.

  GET /local/sources?tags=bcd,xyz -> {"sources": [{tag, book, chapter, pages}]}
  GET /local/source/{tag}         -> {tag, book, chapter, pageStart, pageEnd, page,
                                      passage, text, start, end}  (server.py adds `page`)

`text` is the chapter note without its front matter, and [start, end) is where
the passage sits inside it (both -1 when it cannot be found). `page` is the PDF
page that holds the passage, or None when the book's PDF is not on this
computer or the page has no text layer.

Off unless LOCAL_BOOKS=1, like the other /local routes.
"""
from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path

ENABLED = os.environ.get("LOCAL_BOOKS", "").strip() == "1"
VAULT = Path(os.environ.get("VAULT_PATH", r"C:\Users\Zaki_Mir\Desktop\Financial Texts"))

TAG_RE = re.compile(r"\[S:([a-z]{1,7})\]")
MAX_TAGS = 50
MAX_NOTE_CHARS = 400_000
_ALPHA = "abcdefghijklmnopqrstuvwxyz"


def encode(chunk_id: int) -> str:
    """A chunk id as letters: 0 -> "a", 25 -> "z", 26 -> "ba"."""
    if chunk_id < 0:
        raise ValueError("negative id")
    out = ""
    while True:
        chunk_id, r = divmod(chunk_id, 26)
        out = _ALPHA[r] + out
        if chunk_id == 0:
            return out


def decode(tag: str) -> int | None:
    """The chunk id of a tag, or None when the tag is not 1 to 7 letters a-z."""
    if not tag or len(tag) > 7 or any(c not in _ALPHA for c in tag):
        return None
    n = 0
    for c in tag:
        n = n * 26 + _ALPHA.index(c)
    return n


def tags_in(text: str) -> list[str]:
    """The tags in a text, in order, each once."""
    return list(dict.fromkeys(TAG_RE.findall(text or "")))


# --- the chapter note ----------------------------------------------------------
_FRONT_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)


def _front_matter(raw: str) -> tuple[dict, str]:
    """(fields, body) of a note. Values are plain strings with quotes removed."""
    m = _FRONT_RE.match(raw)
    if not m:
        return {}, raw
    fields = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, raw[m.end():].lstrip("\r\n")


def _note_path(source: str) -> Path | None:
    """The note file of a chunk's `source`, only inside the vault folder."""
    path = (VAULT / source).resolve()
    try:
        path.relative_to(VAULT.resolve())
    except ValueError:
        return None
    return path if path.is_file() else None


def _int(value) -> int | None:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _chapter_name(source: str, fields: dict) -> str:
    title = fields.get("chapter_title") or Path(source).stem
    return re.sub(r"\s+", " ", title.replace("\u20ac", " ").replace("\u00a0", " ")).strip()


# server.py sets this to a function that reads a PDF's own title, or returns "".
PDF_TITLE = None
# A vault title that is a file hash or a bare number is no title for a reader.
_NO_TITLE_RE = re.compile(r"[0-9a-f]{32}|\d{1,6}")


def _book_title(db: sqlite3.Connection, book_id: str | None, fallback: str) -> str:
    if book_id:
        row = db.execute("SELECT title FROM books WHERE book_id = ?", (book_id,)).fetchone()
        if row and row[0]:
            return row[0]
    return fallback


def better_title(row: dict) -> dict:
    """Pops the row's internal `pdf` key and, when the vault title is a hash or a
    bare number, puts the PDF's own title in `book`. Call it OUTSIDE the database
    lock: it may scan the Books folders and open the PDF."""
    pdf = row.pop("pdf", "")
    if pdf and PDF_TITLE is not None and _NO_TITLE_RE.fullmatch((row.get("book") or "").strip()):
        try:
            row["book"] = PDF_TITLE(pdf) or row["book"]
        except Exception:  # noqa: BLE001 - the vault title stays
            pass
    return row


def _row(db: sqlite3.Connection, chunk_id: int):
    return db.execute("SELECT source, text, book_id FROM chunks WHERE id = ?", (chunk_id,)).fetchone()


def _read_note(source: str) -> tuple[dict, str]:
    path = _note_path(source)
    if path is None:
        return {}, ""
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")[:MAX_NOTE_CHARS]
    except OSError:
        return {}, ""
    return _front_matter(raw)


def label(db: sqlite3.Connection, tag: str) -> dict | None:
    """{tag, book, chapter, pages, pdf} for a link, or None for an unknown tag.
    The caller passes it through better_title(), which removes `pdf`."""
    cid = decode(tag)
    row = _row(db, cid) if cid is not None else None
    if not row:
        return None
    source, _text, book_id = row
    fields, _body = _read_note(source)
    start, end = _int(fields.get("page_start")), _int(fields.get("page_end"))
    pages = f"{start}-{end}" if start and end and end != start else (str(start) if start else "")
    folder = source.split("/")[1] if source.count("/") >= 2 else source
    return {"tag": tag, "book": _book_title(db, book_id, folder),
            "chapter": _chapter_name(source, fields), "pages": pages, "pdf": fields.get("source_pdf") or ""}


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def locate(body: str, passage: str) -> tuple[int, int]:
    """[start, end) of the passage inside the note body, or (-1, -1)."""
    if not body or not passage:
        return -1, -1
    i = body.find(passage)
    if i >= 0:
        return i, i + len(passage)
    # The chunk may differ in white space: match its first and last 60 characters.
    head, tail = passage.strip()[:60], passage.strip()[-60:]
    i = body.find(head) if head else -1
    if i < 0:
        return -1, -1
    j = body.find(tail, i)
    return (i, j + len(tail)) if j >= 0 else (i, min(len(body), i + len(passage)))


def best_page(pages: list[str], passage: str, first: int | None, last: int | None) -> int | None:
    """The PDF page (1-based) whose text holds most of the passage's pieces.

    The passage is cut into 40-character pieces; the page with the most pieces
    wins. The chapter's page range (with 2 pages of slack) is searched first,
    then the whole book. None when no page holds any piece."""
    flat = _squash(passage)
    if len(flat) < 40:
        return None
    pieces = [flat[i:i + 40] for i in range(0, len(flat) - 39, 80)][:20]
    squashed: dict[int, str] = {}

    def score(n: int) -> int:
        if n not in squashed:
            squashed[n] = _squash(pages[n - 1])
        return sum(1 for p in pieces if p in squashed[n])

    ranges = []
    if first and last and 1 <= first <= last:
        ranges.append(range(max(1, first - 2), min(len(pages), last + 2) + 1))
    ranges.append(range(1, len(pages) + 1))
    for pages_to_try in ranges:
        best, best_score = None, 0
        for n in pages_to_try:
            s = score(n)
            if s > best_score:
                best, best_score = n, s
        if best is not None:
            return best
    return None


def detail(db: sqlite3.Connection, tag: str) -> dict | None:
    """Everything the source sidebar shows for one tag, or None for an unknown tag.

    `page` is None here; the caller fills it with best_page() from the PDF named
    in `pdf` (kept apart so the PDF read does not hold the database lock)."""
    cid = decode(tag)
    row = _row(db, cid) if cid is not None else None
    if not row:
        return None
    source, passage, book_id = row
    fields, body = _read_note(source)
    first, last = _int(fields.get("page_start")), _int(fields.get("page_end"))
    start, end = locate(body, passage)
    folder = source.split("/")[1] if source.count("/") >= 2 else source
    return {"tag": tag, "book": _book_title(db, book_id, folder),
            "chapter": _chapter_name(source, fields),
            "pageStart": first, "pageEnd": last, "page": None, "pdf": fields.get("source_pdf") or "",
            "passage": passage,
            "text": body if start >= 0 else "", "start": start, "end": end}
