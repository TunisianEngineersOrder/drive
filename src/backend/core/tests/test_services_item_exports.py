"""Tests for the item_exports service."""

import uuid
from io import BytesIO
from unittest import mock

from django.core.files.storage import default_storage

import pytest

from core import factories, models
from core.services.item_exports import export_descendants, iter_storage_chunks

pytestmark = pytest.mark.django_db


@pytest.fixture(name="stored_blob")
def fixture_stored_blob():
    """Save a blob in object storage and yield its key, cleaning up after."""
    key = f"test/iter_storage_chunks-{uuid.uuid4()}.bin"
    payload = b"abcdefghij" * 10
    default_storage.save(key, BytesIO(payload))
    try:
        yield key, payload
    finally:
        default_storage.delete(key)


def test_services_item_exports_iter_storage_chunks_returns_full_content(stored_blob):
    """Concatenated chunks rebuild the original payload."""
    key, payload = stored_blob

    assert b"".join(iter_storage_chunks(key)) == payload


def test_services_item_exports_iter_storage_chunks_respects_chunk_size(stored_blob):
    """A small chunk_size yields several chunks bounded by that size."""
    key, payload = stored_blob

    chunks = list(iter_storage_chunks(key, chunk_size=8))

    assert len(chunks) > 1
    assert all(len(chunk) <= 8 for chunk in chunks)
    assert b"".join(chunks) == payload


def test_services_item_exports_iter_storage_chunks_streams_without_full_download(stored_blob):
    """Chunks come from a streamed S3 response, not a full in-memory download."""
    key, payload = stored_blob

    with mock.patch(
        "storages.backends.s3.S3File.file",
        new_callable=mock.PropertyMock,
        side_effect=AssertionError("default_storage buffered the whole file in memory"),
    ):
        assert b"".join(iter_storage_chunks(key)) == payload


def test_services_item_exports_iter_storage_chunks_missing_object():
    """A key missing from object storage yields no chunks instead of raising."""
    key = f"test/iter_storage_chunks-missing-{uuid.uuid4()}.bin"

    assert not list(iter_storage_chunks(key))


def test_services_item_exports_iter_storage_chunks_empty_file():
    """An empty stored file yields no chunks."""
    key = f"test/iter_storage_chunks-empty-{uuid.uuid4()}.bin"
    default_storage.save(key, BytesIO(b""))

    try:
        chunks = list(iter_storage_chunks(key))
        assert not chunks
    finally:
        default_storage.delete(key)


def test_services_item_exports_export_descendants_yields_file_key_and_relative_archive_path():
    """A single ready file is emitted as one (file_key, archive_path) tuple."""
    folder = factories.ItemFactory(type=models.ItemTypeChoices.FOLDER)
    file_item = factories.ItemFactory(
        parent=folder,
        type=models.ItemTypeChoices.FILE,
        title="hello.txt",
        filename="hello.txt",
        update_upload_state=models.ItemUploadStateChoices.READY,
    )

    descendants = list(export_descendants(folder))

    assert descendants == [(file_item.file_key, "hello.txt")]


def test_services_item_exports_export_descendants_builds_hierarchical_archive_path():
    """Files nested in subfolders carry their folder path in archive_path."""
    root = factories.ItemFactory(type=models.ItemTypeChoices.FOLDER)
    sub = factories.ItemFactory(parent=root, type=models.ItemTypeChoices.FOLDER, title="sub")
    top_file = factories.ItemFactory(
        parent=root,
        type=models.ItemTypeChoices.FILE,
        title="top.txt",
        filename="top.txt",
        update_upload_state=models.ItemUploadStateChoices.READY,
    )
    nested_file = factories.ItemFactory(
        parent=sub,
        type=models.ItemTypeChoices.FILE,
        title="nested.txt",
        filename="nested.txt",
        update_upload_state=models.ItemUploadStateChoices.READY,
    )

    by_archive_path = {
        archive_path: file_key for file_key, archive_path in export_descendants(root)
    }

    assert by_archive_path == {
        "top.txt": top_file.file_key,
        "sub/": None,
        "sub/nested.txt": nested_file.file_key,
    }


@pytest.mark.parametrize(
    "upload_state",
    [
        models.ItemUploadStateChoices.PENDING,
        models.ItemUploadStateChoices.DUPLICATING,
    ],
)
def test_services_item_exports_export_descendants_skips_non_ready_files(upload_state):
    """Only files in the READY upload state are yielded."""
    folder = factories.ItemFactory(type=models.ItemTypeChoices.FOLDER)
    factories.ItemFactory(
        parent=folder,
        type=models.ItemTypeChoices.FILE,
        title="busy.txt",
        filename="busy.txt",
        upload_state=upload_state,
    )
    ready = factories.ItemFactory(
        parent=folder,
        type=models.ItemTypeChoices.FILE,
        title="ready.txt",
        filename="ready.txt",
        update_upload_state=models.ItemUploadStateChoices.READY,
    )

    descendants = list(export_descendants(folder))

    assert [file_key for file_key, _ in descendants] == [ready.file_key]


def test_services_item_exports_export_descendants_skips_soft_deleted_descendants():
    """Descendants under a soft-deleted ancestor are excluded."""
    folder = factories.ItemFactory(type=models.ItemTypeChoices.FOLDER)
    factories.ItemFactory(
        parent=folder,
        type=models.ItemTypeChoices.FILE,
        title="keep.txt",
        filename="keep.txt",
        update_upload_state=models.ItemUploadStateChoices.READY,
    )
    deleted_sub = factories.ItemFactory(parent=folder, type=models.ItemTypeChoices.FOLDER)
    factories.ItemFactory(
        parent=deleted_sub,
        type=models.ItemTypeChoices.FILE,
        title="drop.txt",
        filename="drop.txt",
        update_upload_state=models.ItemUploadStateChoices.READY,
    )
    deleted_sub.soft_delete()

    descendants = list(export_descendants(folder))

    assert [archive_path for _, archive_path in descendants] == ["keep.txt"]


def _create_ready_file(parent, title, filename):
    """Create a file that can be exported."""
    return factories.ItemFactory(
        parent=parent,
        type=models.ItemTypeChoices.FILE,
        title=title,
        filename=filename,
        update_upload_state=models.ItemUploadStateChoices.READY,
    )


def test_services_item_exports_export_descendants_non_latin_titles():
    """Files whose names are the same once reduced to ASCII keep their own name."""
    folder = factories.ItemFactory(type=models.ItemTypeChoices.FOLDER)
    sub = factories.ItemFactory(parent=folder, type=models.ItemTypeChoices.FOLDER, title="وثائق")
    report = _create_ready_file(sub, "تقرير 2026.pdf", "2026.pdf")
    budget = _create_ready_file(sub, "ميزانية 2026.pdf", "2026.pdf")

    assert {path: key for key, path in export_descendants(folder)} == {
        "وثائق/": None,
        "وثائق/تقرير 2026.pdf": report.file_key,
        "وثائق/ميزانية 2026.pdf": budget.file_key,
    }


@pytest.mark.parametrize(
    "title,filename,expected_path",
    [
        # The extension is added when the title does not have it
        ("Annual report", "report.pdf", "Annual report.pdf"),
        ("Annual report v1.2", "report.pdf", "Annual report v1.2.pdf"),
        ("Annual report.PDF", "report.pdf", "Annual report.PDF"),
        ("README", "README", "README"),
        # The title can not escape the archive or its folder
        ("../../etc/passwd", "passwd", ".._.._etc_passwd"),
        ("..\\evil.txt", "evil.txt", ".._evil.txt"),
        ("..", "dots.txt", "untitled.txt"),
        ("..", "dots", "untitled"),
        # Characters refused by Windows
        ('a:b*c?"d"\x01.txt', "abcd.txt", "a_b_c__d__.txt"),
        ("name. ", "name", "name"),
    ],
)
def test_services_item_exports_export_descendants_safe_names(title, filename, expected_path):
    """The names in the archive are safe to extract and keep their extension."""
    folder = factories.ItemFactory(type=models.ItemTypeChoices.FOLDER)
    file_item = _create_ready_file(folder, title, filename)

    assert list(export_descendants(folder)) == [(file_item.file_key, expected_path)]


def test_services_item_exports_export_descendants_unique_names():
    """Two items never share the same path, even on a case insensitive filesystem."""
    root = factories.ItemFactory(type=models.ItemTypeChoices.FOLDER)
    files = [
        _create_ready_file(root, title, "report.txt")
        for title in ("report.txt", "Report.txt", "report")
    ]
    for title in ("a/b", "a:b"):
        sub = factories.ItemFactory(parent=root, type=models.ItemTypeChoices.FOLDER, title=title)
        files.append(_create_ready_file(sub, "nested.txt", "nested.txt"))

    descendants = list(export_descendants(root))

    # The order of the siblings is not guaranteed, neither is the one that gets a suffix
    assert sorted(path.lower() for _, path in descendants) == [
        "a_b/",
        "a_b/nested.txt",
        "a_b_01/",
        "a_b_01/nested.txt",
        "report.txt",
        "report_01.txt",
        "report_02.txt",
    ]
    assert {key for key, _ in descendants if key} == {item.file_key for item in files}
