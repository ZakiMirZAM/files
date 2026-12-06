"""Tests for rag/sources.py: source tags and the source sidebar lookup."""
import sqlite3

import pytest

import rewrite
import sources


def test_encode_decode_round_trip():
    for n in (0, 1, 25, 26, 27, 675, 676, 196_702, 9_999_999):
        tag = sources.encode(n)
        assert tag.isalpha() and tag.islower()
        assert sources.decode(tag) == n


@pytest.mark.parametrize("bad", ["", "A", "ab1", "abcdefgh", "a-b", "../x"])
def test_decode_rejects_bad_tags(bad):
    assert sources.decode(bad) is None


def test_tags_in_keeps_order_once():
    text = "Variance squares deviations. [S:bcd] Then it averages them. [S:x] Again. [S:bcd] [S:BAD] [S:12]"
    assert sources.tags_in(text) == ["bcd", "x"]


def test_tags_hold_no_digits_so_figure_checks_ignore_them():
    draft = "ROIC is 14.20%. [S:bcd]"
    assert rewrite.keeps_facts(draft, "ROIC is 14.20%, a high return. [S:bcd]")
    # A rewrite that drops, adds or changes a tag is rejected.
    assert not rewrite.keeps_facts(draft, "ROIC is 14.20%, a high return here.")
    assert not rewrite.keeps_facts(draft, "ROIC is 14.20%, a high return. [S:bcd] [S:zz]")
    assert not rewrite.keeps_facts(draft, "ROIC is 14.20%, a high return. [S:bce]")


def test_locate_exact_and_whitespace_variant():
    body = "Intro text.\n\nVariance is the average squared deviation from the mean of the returns.\n\nMore."
    passage = "Variance is the average squared deviation from the mean of the returns."
    start, end = sources.locate(body, passage)
    assert body[start:end] == passage
    assert sources.locate(body, "Not in the note at all, nowhere in the text here.") == (-1, -1)
    assert sources.locate("", passage) == (-1, -1)


def test_best_page_prefers_the_page_with_the_passage():
    passage = ("The variance of a portfolio depends on the covariance between its assets, not only on "
               "the variance of each asset taken alone, and that is why diversification lowers risk.")
    pages = ["front matter", "unrelated text " * 20, "Some lead. " + passage.replace(" ", "\n", 3), "index"]
    assert sources.best_page(pages, passage, 2, 3) == 3
    # Outside the chapter range: the whole book is searched.
    assert sources.best_page(pages, passage, 1, 1) == 3
    assert sources.best_page(pages, "short", 1, 4) is None
    assert sources.best_page(["a", "b"], passage, 1, 2) is None


@pytest.fixture
def vault(tmp_path, monkeypatch):
    book = tmp_path / "Books" / "021"
    book.mkdir(parents=True)
    body = "# 3 Risk\n\n*From* **021**, pages 21–29.\n\nVariance is the average squared deviation from the mean.\n"
    (book / "Ch03 - 3 Risk.md").write_text(
        '---\nbook: "021"\nchapter_title: "3€€€Risk"\npage_start: 21\npage_end: 29\n'
        'source_pdf: "021.pdf"\n---\n\n' + body, encoding="utf-8")
    monkeypatch.setattr(sources, "VAULT", tmp_path)
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE chunks (id INTEGER PRIMARY KEY, category TEXT, source TEXT, text TEXT, book_id TEXT, context TEXT)")
    db.execute("CREATE TABLE books (book_id TEXT PRIMARY KEY, title TEXT, directories TEXT, n_chunks INTEGER)")
    db.execute("INSERT INTO books VALUES ('021', 'Zero to One', '021', 1)")
    db.execute("INSERT INTO chunks VALUES (30, '021', 'Books/021/Ch03 - 3 Risk.md', "
               "'Variance is the average squared deviation from the mean.', '021', '')")
    db.execute("INSERT INTO chunks VALUES (31, '021', 'Books/../../secret.md', 'x', '021', '')")
    return db, body


def test_label_and_detail(vault):
    db, body = vault
    tag = sources.encode(30)
    assert sources.better_title(sources.label(db, tag)) == {
        "tag": tag, "book": "Zero to One", "chapter": "3 Risk", "pages": "21-29"}
    d = sources.detail(db, tag)
    assert d["book"] == "Zero to One" and d["pageStart"] == 21 and d["pageEnd"] == 29
    assert d["pdf"] == "021.pdf" and d["page"] is None
    assert d["text"] == body
    assert d["text"][d["start"]:d["end"]] == "Variance is the average squared deviation from the mean."


def test_unknown_tag_and_path_escape(vault):
    db, _ = vault
    assert sources.label(db, sources.encode(999)) is None
    assert sources.detail(db, "zzzzzzz") is None
    # A source path that leaves the vault folder is never read.
    d = sources.detail(db, sources.encode(31))
    assert d["text"] == "" and d["pageStart"] is None
