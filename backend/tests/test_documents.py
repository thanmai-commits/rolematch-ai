import asyncio
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import pytest
from docx import Document
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from rolematch.documents import Rejected, parse

pytestmark = pytest.mark.anyio


def pdf(pages=1, encrypted=False, blank=False, lines=("Linux",)):
    writer = PdfWriter()
    for _ in range(pages):
        page = writer.add_blank_page(400, 400)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    if not blank:
        content = DecodedStreamObject()
        content.set_data(
            b"BT /F1 8 Tf 10 390 Td 10 TL "
            + b" ".join(b"(" + line.encode() + b") Tj T*" for line in lines)
            + b" ET"
        )
        page[NameObject("/Contents")] = content
    if encrypted:
        writer.encrypt("test")
    buf = BytesIO()
    writer.write(buf)
    return buf.getvalue()


def word(extra=None):
    buf = BytesIO()
    doc = Document()
    doc.add_heading("Skills", level=1)
    doc.add_paragraph("Linux")
    doc.save(buf)
    if extra:
        with ZipFile(buf, "a", ZIP_DEFLATED) as z:
            z.writestr(*extra)
    return buf.getvalue()


@pytest.mark.parametrize(
    "kind,data",
    [
        ("pdf", b"%PDF-invalid"),
        ("pdf", pdf(51)),
        ("pdf", pdf(encrypted=True)),
        ("pdf", pdf(blank=True)),
        ("docx", word(("../evil.xml", "bad"))),
        ("docx", word(("zip.bin", b"a" * 300000))),
        ("docx", word(("bad.xml", b"<!DOCTYPE test><test/>"))),
        ("docx", word(("word/vbaProject.bin", "bad"))),
        ("txt", b"bad\x00"),
        ("txt", b"\xff"),
        ("txt", b"a" * 200001),
        ("txt", b"a" * 5242881),
    ],
)
async def test_rejected(kind, data):
    with pytest.raises(Rejected):
        await parse(kind, data)


@pytest.mark.parametrize(
    "kind,data", [("pdf", pdf()), ("docx", word()), ("txt", b"Skills\nLinux")]
)
async def test_parse(kind, data):
    result = await parse(kind, data)
    assert any("Linux" in p for p in result)


async def test_timeout():
    with pytest.raises(Rejected) as ex:
        await parse("pdf", pdf(), timeout=0.001)
    assert ex.value.status == 504


async def test_cancel(monkeypatch):
    workers = []
    spawn = asyncio.create_subprocess_exec

    async def capture(*args, **kwargs):
        workers.append(await spawn(*args, **kwargs))
        return workers[-1]

    monkeypatch.setattr(asyncio, "create_subprocess_exec", capture)
    task = asyncio.create_task(parse("docx", word()))
    await asyncio.sleep(0.02)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert workers and workers[0].returncode is not None


async def test_archive_limits():
    import random
    from zipfile import ZipInfo

    rng = random.Random(1)
    link = ZipInfo("fake.png")
    link.external_attr = 0o120777 << 16
    with pytest.raises(Rejected):
        await parse("docx", word((link, b"word/document.xml")))
    for count in (501, 27):
        buf = BytesIO(word())
        with ZipFile(buf, "a", ZIP_DEFLATED) as z:
            for n in range(count):
                z.writestr(
                    f"{n}.png",
                    b"abc" if count == 501 else rng.randbytes(16384) * 64,
                )
        assert len(buf.getvalue()) < 5242880
        with pytest.raises(Rejected) as ex:
            await parse("docx", buf.getvalue())
        assert ex.value.status == 413


async def test_memory_monitor(monkeypatch):
    from rolematch import documents

    monkeypatch.setattr(documents, "RSS_LIMIT", 1)
    with pytest.raises(Rejected) as ex:
        await parse("txt", b"Linux")
    assert ex.value.status == 413


async def test_parse_observation():
    from statistics import median
    from time import perf_counter

    lines = (
        ["Skills", "Linux, Python, SQL", "Experience"]
        + [
            f"Project {i} - monitored a synthetic platform and investigated service failures."
            for i in range(30)
        ]
        + ["Education", "Example University"]
    )
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = BytesIO()
    doc.save(buf)
    for kind, data in [
        ("txt", "\n".join(lines).encode()),
        ("pdf", pdf(lines=lines)),
        ("docx", buf.getvalue()),
    ]:
        samples = []
        for _ in range(5):
            start = perf_counter()
            result = await parse(kind, data)
            samples.append((perf_counter() - start) * 1000)
            assert "Linux" in "".join(result)
        print(f"{kind} {len(data)} bytes median {median(samples):.1f} ms")


async def test_hostile_relationship_and_nested_archive():
    for path, payload in [
        (
            "word/_rels/test.rels",
            b'<Relationships><Relationship TargetMode="External" Target="https://example.invalid"/></Relationships>',
        ),
        ("word/data.png", b"PK\x03\x04"),
        ("/absolute.xml", b"<ok/>"),
    ]:
        with pytest.raises(Rejected):
            await parse("docx", word((path, payload)))
