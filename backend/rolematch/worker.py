"""Private subprocess entry point. stdin bytes in, bounded JSON out."""

import io
import json
import resource
import stat
import struct
import sys
import zipfile
import zlib

MAX_TEXT = 200_000
INFLATED = 25 * 1024**2


def check(ok):
    if not ok:
        raise ValueError


def limit(ok):
    if not ok:
        raise SystemExit(2)


def pdf(raw):
    from pypdf import PdfReader

    check(raw.startswith(b"%PDF-") and raw.rstrip().endswith(b"%%EOF"))
    reader = PdfReader(io.BytesIO(raw), strict=True)
    check(not reader.is_encrypted)
    limit(len(reader.pages) <= 50)
    for page in reader.pages:
        yield page.extract_text()


def validate_parts(raw):
    from lxml import etree

    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        limit(len(entries) <= 500)
        names = set()
        total = 0
        for entry in entries:
            name = entry.filename.casefold()
            check(name == entry.orig_filename.casefold() and name not in names)
            names.add(name)
            check(
                not name.startswith("/")
                and not any(
                    x in name for x in ("\\", ":", "%", "vba", "activex", "embeddings/")
                )
                and ".." not in name.split("/")
            )
            check(
                not stat.S_ISLNK(entry.external_attr >> 16) and not entry.flag_bits & 1
            )
            limit(entry.file_size <= min(INFLATED - total, entry.compress_size * 100))
            # ZipFile.read can truncate to the declared size. Verify the raw stream too.
            if entry.compress_type == zipfile.ZIP_DEFLATED:
                n, m = struct.unpack_from("<HH", raw, entry.header_offset + 26)
                start = entry.header_offset + 30 + n + m
                inflater = zlib.decompressobj(-15)
                size = len(
                    inflater.decompress(
                        raw[start : start + entry.compress_size], entry.file_size + 1
                    )
                )
                limit(
                    size == entry.file_size
                    and inflater.eof
                    and not inflater.unused_data
                )
            else:
                check(
                    entry.compress_type == zipfile.ZIP_STORED
                    and entry.file_size == entry.compress_size
                )
            data = archive.read(entry)
            total += len(data)
            limit(total <= INFLATED)
            check(not data.startswith((b"PK", b"\xd0\xcf\x11\xe0")))
            if entry.is_dir():
                continue
            if name.endswith((".xml", ".rels")):
                root = etree.fromstring(
                    data,
                    parser=etree.XMLParser(
                        resolve_entities=False, no_network=True, load_dtd=False
                    ),
                )
                check(not root.getroottree().docinfo.doctype)
                for node in root.iter():
                    check(node.get("TargetMode", "Internal") == "Internal")
                    check("macroenabled" not in node.get("ContentType", "").lower())
                    if name.endswith(".rels"):
                        check(
                            not any(
                                x in node.get("Target", "") for x in (":", "//", "\\")
                            )
                        )
            else:
                check(
                    name.endswith(
                        (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".emf", ".wmf")
                    )
                )
        check({"[content_types].xml", "word/document.xml", "_rels/.rels"} <= names)


def word(raw):
    from docx import Document
    from docx.text.paragraph import Paragraph

    check(raw.startswith(b"PK\x03\x04"))
    validate_parts(raw)
    doc = Document(io.BytesIO(raw))
    for node in doc.element.body.xpath(".//w:p"):
        yield Paragraph(node, doc).text


def extract(kind, raw):
    if kind == "txt":
        check(not raw.startswith((b"%PDF-", b"PK\x03\x04")))
        parts = [raw.decode("utf-8-sig")]
    else:
        parts = pdf(raw) if kind == "pdf" else word(raw)
    result = []
    length = 0
    for part in parts:
        length += len(part) + bool(result)
        limit(length <= MAX_TEXT)
        check(
            all(
                c in "\n\r\t" or (ord(c) >= 32 and not 127 <= ord(c) <= 159)
                for c in part
            )
        )
        result.append(part)
    if not any(p.strip() for p in result):
        raise SystemExit(4)
    return result


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (6, 7))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if sys.platform == "linux":
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2,) * 2)
    try:
        sys.stdout.write(json.dumps(extract(sys.argv[1], sys.stdin.buffer.read())))
    except MemoryError:
        sys.exit(2)
    except Exception:  # noqa: BLE001 - malformed third-party input never crosses IPC
        sys.exit(3)
