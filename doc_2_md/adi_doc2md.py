"""adi_doc2md.py - ADI-based document -> Markdown converter for P&C insurance submissions.

Python API only (no command-line tool):

    from adi_doc2md import convert, Settings
    result = convert("submission.msg")                  # settings from .env; or convert(path, Settings(...))
    result.write("out/")                                # .md, .adi.json, .index.json, images.adi.json, manifest.json
    result.documents[0].markdown                        # plain Markdown, no HTML
    result.documents[0].index.locate(120, 180)          # -> list[Citation]

Azure Document Intelligence (prebuilt-layout, Markdown output, called through its REST API with the
azure-ai-documentintelligence SDK) is the only OCR and layout engine. This file only:
  * converts inputs so ADI can read them (LibreOffice, email -> HTML, CSV/TXT -> HTML),
  * adds text markers to a COPY of the input so embedded-image positions survive ADI,
  * replaces those markers with ADI's OCR of the images (image blocks),
  * renders ADI's Markdown as plain Markdown without HTML (MARKDOWN_STYLE=clean, the default),
  * adds metadata and records every offset change, so each character traces back to its source.

Sections
    1  Configuration (all settings; every value can come from .env / the environment)
    2  Utilities, detection, OOXML helpers
    3  Images: normalization, hashing, ADI size limits
    4  LibreOffice
    5  ADI client, cache, fake client, result joining
    6  Data model
    7  Submission: unpack, convert, extract images (per format)
    8  Image filters, dedupe, batched OCR
    9  Markers in copies
    10 Assembly: placement, figure blocks, offset map
    11 Citation index
    12 Vision (optional)
    13 Outputs and convert() (the API)
    14 Tests (pytest adi_doc2md.py; fake ADI, no network)
"""

from __future__ import annotations

import base64
import bisect
import concurrent.futures
import contextlib
import copy
import csv
import difflib
import email
import hashlib
import html
import io
import json
import logging
import math
import os
import posixpath
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import zipfile
from dataclasses import dataclass, field, fields, replace
from email import policy as email_policy
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

# =========================================================================== #
# 1. CONFIGURATION
#    Every value reads an environment variable first (a .env file next to this
#    script is loaded if python-dotenv is installed), then falls back to the
#    default shown. Pass Settings(...) to convert() to override them for one run.
# =========================================================================== #
try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).with_name(".env"), override=False)
except ImportError:  # pragma: no cover - python-dotenv is optional
    pass


def _env_str(name: str, default: str) -> str:
    value = os.getenv(name)
    return default if value is None or value.strip() == "" else value.strip()


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    return default if value is None or value.strip() == "" else int(value.strip())


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    return default if value is None or value.strip() == "" else float(value.strip())


def _env_list(name: str, default: str) -> tuple[str, ...]:
    return tuple(v.strip() for v in _env_str(name, default).split(",") if v.strip())


# --- ADI connection (secrets: keep them in .env, never in code) ---------------
AZURE_DI_ENDPOINT = _env_str("AZURE_DI_ENDPOINT", "")
AZURE_DI_KEY = _env_str("AZURE_DI_KEY", "")
AZURE_DI_USE_ENTRA_ID = _env_bool("AZURE_DI_USE_ENTRA_ID", False)   # True: DefaultAzureCredential, no key

# --- ADI analysis --------------------------------------------------------------
ADI_MODEL_ID = _env_str("ADI_MODEL_ID", "prebuilt-layout")
ADI_API_VERSION = _env_str("ADI_API_VERSION", "2024-11-30")
ADI_OCR_HIGH_RESOLUTION = _env_bool("ADI_OCR_HIGH_RESOLUTION", False)  # extra cost; small print
ADI_MAX_FILE_BYTES = _env_int("ADI_MAX_FILE_BYTES", 500 * 1024 * 1024)  # S0 tier: 500 MB (F0: 4 MB)
ADI_MAX_PAGES = _env_int("ADI_MAX_PAGES", 2000)                         # S0 tier: 2000 (F0: 2)
ADI_SPLIT_PAGES = _env_int("ADI_SPLIT_PAGES", 500)                      # pages per chunk when splitting
ADI_MIN_IMAGE_PX = _env_int("ADI_MIN_IMAGE_PX", 50)                     # ADI image minimum side
ADI_MAX_IMAGE_PX = _env_int("ADI_MAX_IMAGE_PX", 10000)                  # ADI image maximum side
ADI_MAX_PAGE_INCHES = _env_float("ADI_MAX_PAGE_INCHES", 17.0)           # ADI PDF page maximum side
ADI_MAX_RETRIES = _env_int("ADI_MAX_RETRIES", 6)                        # 429 / 5xx retries
ADI_BACKOFF_BASE_S = _env_float("ADI_BACKOFF_BASE_S", 2.0)
ADI_BACKOFF_MAX_S = _env_float("ADI_BACKOFF_MAX_S", 60.0)
ADI_POLL_TIMEOUT_S = _env_int("ADI_POLL_TIMEOUT_S", 900)
ADI_MAX_CONCURRENCY = _env_int("ADI_MAX_CONCURRENCY", 4)                # parallel ADI calls
ADI_RECORD_DIR = _env_str("ADI_RECORD_DIR", "")                         # save live responses for FakeADIClient

# --- Vision model (off by default: the pipeline is then 100% ADI) ---------------
VISION_ENABLED = _env_bool("VISION_ENABLED", False)
VISION_SCOPE = _env_str("VISION_SCOPE", "charts")                      # charts | charts_photos | all
VISION_MODEL = _env_str("VISION_MODEL", "gpt-5.4")
VISION_DETAIL = _env_str("VISION_DETAIL", "original")
VISION_REASONING_EFFORT = _env_str("VISION_REASONING_EFFORT", "medium")
VISION_MIN_OCR_WORDS_FOR_TEXT_IMAGE = _env_int("VISION_MIN_OCR_WORDS_FOR_TEXT_IMAGE", 40)
VISION_MAX_RETRIES = _env_int("VISION_MAX_RETRIES", 3)
VISION_TIMEOUT_S = _env_float("VISION_TIMEOUT_S", 300.0)
VISION_MAX_CONCURRENCY = _env_int("VISION_MAX_CONCURRENCY", 4)
# OPENAI_API_KEY and OPENAI_BASE_URL are read by langchain-openai directly.

# --- Embedded images ------------------------------------------------------------
IMAGES_MIN_PX = _env_int("IMAGES_MIN_PX", 100)                          # shorter side below: decorative
IMAGES_REPEAT_THRESHOLD = _env_int("IMAGES_REPEAT_THRESHOLD", 3)        # header/footer/signature repeats
IMAGES_KNOWN_LOGOS = _env_list("IMAGES_KNOWN_LOGOS", "")                # comma list of 16-hex pHashes
IMAGES_PHASH_MAX_DISTANCE = _env_int("IMAGES_PHASH_MAX_DISTANCE", 4)    # Hamming distance = "same" pHash
IMAGES_KEEP_DECORATIVE = _env_bool("IMAGES_KEEP_DECORATIVE", False)
IMAGES_BATCH_SIZE = _env_int("IMAGES_BATCH_SIZE", 200)                  # images (pages) per OCR PDF
IMAGES_BATCH_MODE = _env_str("IMAGES_BATCH_MODE", "pdf")                # pdf | single

# --- Markers ----------------------------------------------------------------------
MARKER_PREFIXES = _env_list("MARKER_PREFIXES", "IMGREF,IMGMRK,QZIMGREF")  # first one absent from the docs

# --- HTML and email -------------------------------------------------------------
# Remote images (<img src="https://...">, linked Office pictures) are never fetched; they are
# recorded in the manifest as unsupported.
EMAIL_SIGNATURE_PATTERNS = _env_list(
    "EMAIL_SIGNATURE_PATTERNS",
    r"""class=["']?[^"'>]*signature,id=["']?signature,(?m)^--\s*$,<br\s*/?>\s*--\s*<br""",
)

# --- Network policy ----------------------------------------------------------------
# Data goes only to ADI (AZURE_DI_ENDPOINT) and, when vision is on, the LLM (OPENAI_BASE_URL,
# default api.openai.com). While convert() runs, every other host lookup in this process is
# refused, so no library can reach anything else. LangSmith tracing is off for vision calls.
NETWORK_GUARD = _env_bool("NETWORK_GUARD", True)
NETWORK_ALLOWED_EXTRA_HOSTS = _env_list("NETWORK_ALLOWED_EXTRA_HOSTS", "")  # e.g. your HTTPS proxy host

# --- Recursion limits (archives, email attachments, embedded objects) -----------
MAX_DEPTH = _env_int("MAX_DEPTH", 5)
MAX_FILES = _env_int("MAX_FILES", 500)
MAX_UNPACKED_BYTES = _env_int("MAX_UNPACKED_BYTES", 1024 * 1024 * 1024)

# --- LibreOffice ------------------------------------------------------------------
SOFFICE_PATH = _env_str("SOFFICE_PATH", "")                             # empty: search PATH / usual places
SOFFICE_TIMEOUT_S = _env_int("SOFFICE_TIMEOUT_S", 180)

# --- Final Markdown ------------------------------------------------------------------
# clean: plain Markdown, no HTML (pipe tables, merged cells repeated, [x]/[ ] checkboxes, labelled
#        image/figure blocks, --- page breaks). adi: ADI's Markdown as returned (HTML tables etc.).
MARKDOWN_STYLE = _env_str("MARKDOWN_STYLE", "clean")
MARKDOWN_PAGE_HEADERS_FOOTERS = _env_bool("MARKDOWN_PAGE_HEADERS_FOOTERS", True)  # keep as *Page header: ...*
MARKDOWN_WRITE_RAW = _env_bool("MARKDOWN_WRITE_RAW", False)   # also write <name>.adi.md (ADI-style, with HTML)

# --- Placement fallback -----------------------------------------------------------
TEXT_MATCH_MIN_RATIO = _env_float("TEXT_MATCH_MIN_RATIO", 0.6)          # DOCX paragraph text match

# --- Cache, output, logging -------------------------------------------------------
CACHE_ENABLED = _env_bool("CACHE_ENABLED", True)
CACHE_DIR = _env_str("CACHE_DIR", "~/.cache/adi_doc2md")
OUTPUT_DIR = _env_str("OUTPUT_DIR", "./out")
WORK_DIR = _env_str("WORK_DIR", "")                                     # empty: a new temp dir per run
KEEP_WORK_DIR = _env_bool("KEEP_WORK_DIR", False)
LOG_LEVEL = _env_str("LOG_LEVEL", "INFO")                               # level of the "adi_doc2md" logger


@dataclass(frozen=True)
class Settings:
    """One run's settings. Defaults come from the configuration block above."""

    adi_endpoint: str = AZURE_DI_ENDPOINT
    adi_key: str = AZURE_DI_KEY
    adi_use_entra_id: bool = AZURE_DI_USE_ENTRA_ID
    adi_model_id: str = ADI_MODEL_ID
    adi_api_version: str = ADI_API_VERSION
    adi_ocr_high_resolution: bool = ADI_OCR_HIGH_RESOLUTION
    adi_max_file_bytes: int = ADI_MAX_FILE_BYTES
    adi_max_pages: int = ADI_MAX_PAGES
    adi_split_pages: int = ADI_SPLIT_PAGES
    adi_min_image_px: int = ADI_MIN_IMAGE_PX
    adi_max_image_px: int = ADI_MAX_IMAGE_PX
    adi_max_page_inches: float = ADI_MAX_PAGE_INCHES
    adi_max_retries: int = ADI_MAX_RETRIES
    adi_backoff_base_s: float = ADI_BACKOFF_BASE_S
    adi_backoff_max_s: float = ADI_BACKOFF_MAX_S
    adi_poll_timeout_s: int = ADI_POLL_TIMEOUT_S
    adi_max_concurrency: int = ADI_MAX_CONCURRENCY
    adi_record_dir: str = ADI_RECORD_DIR

    vision_enabled: bool = VISION_ENABLED
    vision_scope: str = VISION_SCOPE
    vision_model: str = VISION_MODEL
    vision_detail: str = VISION_DETAIL
    vision_reasoning_effort: str = VISION_REASONING_EFFORT
    vision_min_ocr_words_for_text_image: int = VISION_MIN_OCR_WORDS_FOR_TEXT_IMAGE
    vision_max_retries: int = VISION_MAX_RETRIES
    vision_timeout_s: float = VISION_TIMEOUT_S
    vision_max_concurrency: int = VISION_MAX_CONCURRENCY

    images_min_px: int = IMAGES_MIN_PX
    images_repeat_threshold: int = IMAGES_REPEAT_THRESHOLD
    images_known_logos: tuple[str, ...] = IMAGES_KNOWN_LOGOS
    images_phash_max_distance: int = IMAGES_PHASH_MAX_DISTANCE
    images_keep_decorative: bool = IMAGES_KEEP_DECORATIVE
    images_batch_size: int = IMAGES_BATCH_SIZE
    images_batch_mode: str = IMAGES_BATCH_MODE

    marker_prefixes: tuple[str, ...] = MARKER_PREFIXES

    email_signature_patterns: tuple[str, ...] = EMAIL_SIGNATURE_PATTERNS

    network_guard: bool = NETWORK_GUARD
    network_allowed_extra_hosts: tuple[str, ...] = NETWORK_ALLOWED_EXTRA_HOSTS

    max_depth: int = MAX_DEPTH
    max_files: int = MAX_FILES
    max_unpacked_bytes: int = MAX_UNPACKED_BYTES

    soffice_path: str = SOFFICE_PATH
    soffice_timeout_s: int = SOFFICE_TIMEOUT_S

    text_match_min_ratio: float = TEXT_MATCH_MIN_RATIO

    markdown_style: str = MARKDOWN_STYLE
    markdown_page_headers_footers: bool = MARKDOWN_PAGE_HEADERS_FOOTERS
    markdown_write_raw: bool = MARKDOWN_WRITE_RAW

    cache_enabled: bool = CACHE_ENABLED
    cache_dir: str = CACHE_DIR
    work_dir: str = WORK_DIR
    keep_work_dir: bool = KEEP_WORK_DIR

    def public(self) -> dict[str, Any]:
        """Settings for the manifest, without secrets."""
        out = {}
        for f in fields(self):
            if f.name in ("adi_key",):
                continue
            v = getattr(self, f.name)
            out[f.name] = list(v) if isinstance(v, tuple) else v
        return out


log = logging.getLogger("adi_doc2md")
log.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

# =========================================================================== #
# 2. Utilities, detection, OOXML helpers
# =========================================================================== #
TOOL_VERSION = "1.0.0"
PIPELINE_VERSION = "2"          # part of every cache key; bump when outputs change


class DocError(Exception):
    """A per-file failure: recorded in the manifest, the submission continues."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def natural_key(s: str) -> list:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def safe_name(name: str, default: str = "file") -> str:
    name = name.replace("\\", "/").rsplit("/", 1)[-1]
    name = re.sub(r"[^\w.\-]+", "_", name, flags=re.UNICODE).strip("._")
    return (name or default)[:150]


def esc_attr(value: Any) -> str:
    return html.escape(str(value), quote=True)


def col_letter(col0: int) -> str:
    s, n = "", col0 + 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    tmp.replace(path)


def decode_text(raw: bytes) -> str:
    """Decode text bytes: BOM / UTF-8 first, then charset-normalizer, then cp1252."""
    for bom, enc in ((b"\xef\xbb\xbf", "utf-8-sig"), (b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16")):
        if raw.startswith(bom):
            return raw.decode(enc, errors="replace")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        pass
    try:
        from charset_normalizer import from_bytes

        best = from_bytes(raw).best()
        if best is not None:
            return str(best)
    except ImportError:
        pass
    return raw.decode("cp1252", errors="replace")


# --- type detection (magic bytes first, then extension) ------------------------
OLE_MAGIC = b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1"
IMAGE_KINDS = {"jpeg", "png", "bmp", "tiff", "heif", "gif", "webp"}
ADI_NATIVE_IMAGES = {"jpeg", "png", "bmp", "tiff", "heif"}
DOCX_KINDS = {"docx", "docm", "dotx"}
XLSX_KINDS = {"xlsx", "xltx"}
PPTX_KINDS = {"pptx", "pptm", "ppsx", "potx"}
SOFFICE_TO_DOCX = {"doc", "rtf", "odt"}
SOFFICE_TO_XLSX = {"xls", "xlsm", "xlsb", "ods"}
SOFFICE_TO_PPTX = {"ppt", "pps", "odp"}


def _u16(s: str) -> bytes:
    return s.encode("utf-16-le")


def detect_type(path: Path) -> str:
    ext = path.suffix.lower()
    with open(path, "rb") as f:
        head = f.read(8192)
    if head.startswith(b"%PDF"):
        return "pdf"
    if head[:3] == b"\xff\xd8\xff":
        return "jpeg"
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if head[:4] in (b"II*\x00", b"MM\x00*"):
        return "tiff"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    if head[4:8] == b"ftyp" and head[8:12] in (b"heic", b"heix", b"hevc", b"hevx", b"mif1", b"msf1", b"heif"):
        return "heif"
    if head[:2] == b"BM" and len(head) >= 14 and (ext in (".bmp", ".dib")
                                                  or struct.unpack("<I", head[2:6])[0] == path.stat().st_size):
        return "bmp"
    if head[:4] in (b"PK\x03\x04", b"PK\x05\x06"):
        return _detect_zip(path, ext)
    if head[:8] == OLE_MAGIC:
        return _detect_ole(path, ext)
    if head.lstrip()[:5] == b"{\\rtf":
        return "rtf"
    if b"%PDF-" in head[:1024]:            # PDF with junk before the header (still a PDF to ADI)
        return "pdf"
    by_ext = {".eml": "eml", ".html": "html", ".htm": "html", ".xhtml": "html", ".csv": "csv",
              ".tsv": "tsv", ".tab": "tsv", ".txt": "txt", ".text": "txt", ".log": "txt",
              ".md": "md", ".markdown": "md"}
    if ext in by_ext:
        return by_ext[ext]
    low = head.lstrip().lower()
    if low.startswith(b"<!doctype html") or low.startswith(b"<html"):
        return "html"
    top = head.split(b"\n\n", 1)[0].split(b"\r\n\r\n", 1)[0]
    if re.search(rb"(?im)^from:", top) and re.search(rb"(?im)^(subject|date|message-id|mime-version):", top):
        return "eml"
    return "unknown"


def _detect_zip(path: Path, ext: str) -> str:
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            ct = z.read("[Content_Types].xml").decode("utf-8", "replace") if "[Content_Types].xml" in names else ""
            mimetype = z.read("mimetype").decode("ascii", "replace").strip() if "mimetype" in names else ""
    except (zipfile.BadZipFile, OSError, KeyError):
        return "corrupt_zip"
    if any(n.startswith("word/") for n in names):
        if ext in (".docm", ".dotm") or "ms-word.document.macroEnabled" in ct:
            return "docm"
        return "dotx" if ext == ".dotx" or "wordprocessingml.template" in ct else "docx"
    if any(n.startswith("xl/") for n in names):
        if "xl/workbook.bin" in names or ext == ".xlsb":
            return "xlsb"
        if ext == ".xlsm" or "ms-excel.sheet.macroEnabled" in ct:
            return "xlsm"
        return "xltx" if ext == ".xltx" or "spreadsheetml.template" in ct else "xlsx"
    if any(n.startswith("ppt/") for n in names):
        if ext == ".pptm" or "macroEnabled" in ct:
            return "pptm"
        if ext == ".ppsx" or "presentationml.slideshow" in ct:
            return "ppsx"
        return "potx" if ext == ".potx" or "presentationml.template" in ct else "pptx"
    if mimetype.startswith("application/vnd.oasis.opendocument."):
        sub = mimetype.rsplit(".", 1)[-1]
        return {"text": "odt", "spreadsheet": "ods", "presentation": "odp"}.get(sub, "zip")
    return "zip"


def _detect_ole(path: Path, ext: str) -> str:
    data = path.read_bytes()
    if _u16("EncryptedPackage") in data:
        return "encrypted_office"
    if _u16("__substg1.0_") in data:
        return "msg"
    if _u16("WordDocument") in data:
        return "doc"
    if _u16("Workbook") in data:
        return "xls"
    if _u16("PowerPoint Document") in data:
        return "pps" if ext == ".pps" else "ppt"
    return {".doc": "doc", ".xls": "xls", ".ppt": "ppt", ".pps": "pps", ".msg": "msg"}.get(ext, "ole_unknown")


# --- OOXML helpers ------------------------------------------------------------------
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "v": "urn:schemas-microsoft-com:vml",
    "o": "urn:schemas-microsoft-com:office:office",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "xdr": "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing",
    "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "pr": "http://schemas.openxmlformats.org/package/2006/relationships",
}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

DOCX_MAIN_CT = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
XLSX_MAIN_CT = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"
PPTX_MAIN_CT = "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"
MAIN_CT_FIX = {   # macro / template / slideshow variants -> the plain type ADI accepts
    "application/vnd.ms-word.document.macroEnabled.main+xml": DOCX_MAIN_CT,
    "application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml": DOCX_MAIN_CT,
    "application/vnd.ms-word.template.macroEnabledTemplate.main+xml": DOCX_MAIN_CT,
    "application/vnd.openxmlformats-officedocument.spreadsheetml.template.main+xml": XLSX_MAIN_CT,
    "application/vnd.ms-excel.sheet.macroEnabled.main+xml": XLSX_MAIN_CT,
    "application/vnd.ms-excel.template.macroEnabled.main+xml": XLSX_MAIN_CT,
    "application/vnd.ms-powerpoint.presentation.macroEnabled.main+xml": PPTX_MAIN_CT,
    "application/vnd.openxmlformats-officedocument.presentationml.slideshow.main+xml": PPTX_MAIN_CT,
    "application/vnd.openxmlformats-officedocument.presentationml.template.main+xml": PPTX_MAIN_CT,
    "application/vnd.ms-powerpoint.slideshow.macroEnabled.main+xml": PPTX_MAIN_CT,
    "application/vnd.ms-powerpoint.template.macroEnabled.main+xml": PPTX_MAIN_CT,
}


def q(prefix: str, tag: str) -> str:
    return f"{{{NS[prefix]}}}{tag}"


def _etree():
    from lxml import etree

    return etree


def xml_parse(data: bytes):
    etree = _etree()
    parser = etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True, remove_blank_text=False)
    return etree.fromstring(data, parser)


def nearest(el, tags: set[str] | str):
    tags = {tags} if isinstance(tags, str) else tags
    for anc in el.iterancestors():
        if anc.tag in tags:
            return anc
    return None


def in_fallback(el) -> bool:
    return nearest(el, q("mc", "Fallback")) is not None


def resolve_part(base_dir: str, target: str) -> str:
    if target.startswith("/"):
        return posixpath.normpath(target.lstrip("/"))
    return posixpath.normpath(posixpath.join(base_dir, target))


class OOXMLPackage:
    """A DOCX/XLSX/PPTX zip: parsed parts are cached; modified parts are re-serialized on save."""

    def __init__(self, path: Path):
        self.path = path
        self.zip = zipfile.ZipFile(path)
        self.names = set(self.zip.namelist())
        self._trees: dict[str, Any] = {}
        self._rels: dict[str, dict[str, dict]] = {}
        self.modified: set[str] = set()

    def read(self, name: str) -> bytes:
        return self.zip.read(name)

    def tree(self, name: str):
        if name not in self._trees:
            self._trees[name] = xml_parse(self.zip.read(name))
        return self._trees[name]

    def rels(self, part: str) -> dict[str, dict]:
        if part in self._rels:
            return self._rels[part]
        d, b = posixpath.split(part)
        rp = posixpath.join(d, "_rels", b + ".rels")
        out: dict[str, dict] = {}
        if rp in self.names:
            for rel in xml_parse(self.zip.read(rp)).iter(q("pr", "Relationship")):
                external = rel.get("TargetMode") == "External"
                tgt = rel.get("Target", "")
                out[rel.get("Id")] = {"type": rel.get("Type", "").rsplit("/", 1)[-1],
                                      "target": tgt if external else resolve_part(d, tgt),
                                      "external": external}
        self._rels[part] = out
        return out

    def xml_text(self, prefixes: tuple[str, ...]) -> str:
        return "".join(self.zip.read(n).decode("utf-8", "replace") for n in sorted(self.names)
                       if n.endswith(".xml") and n.startswith(prefixes))

    def save(self) -> tuple[bytes, list[str]]:
        """Write a copy: modified parts re-serialized, main content type normalized. Deterministic."""
        etree = _etree()
        notes: list[str] = []
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zo:
            for info in self.zip.infolist():
                if info.filename in self.modified:
                    data = etree.tostring(self._trees[info.filename], xml_declaration=True,
                                          encoding="UTF-8", standalone=True)
                else:
                    data = self.zip.read(info)
                if info.filename == "[Content_Types].xml":
                    text = data.decode("utf-8")
                    for old, new in MAIN_CT_FIX.items():
                        if old in text:
                            text = text.replace(old, new)
                            notes.append(f"content type {old} -> {new}")
                    data = text.encode("utf-8")
                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = info.external_attr
                zo.writestr(zi, data)
        return out.getvalue(), notes

    def close(self) -> None:
        self.zip.close()


def docx_para_text(p) -> str:
    return "".join(t.text or "" for t in p.iter(q("w", "t")))


# --- network guard -------------------------------------------------------------------
class NetworkBlocked(OSError):
    """A connection to a host other than ADI or the LLM was attempted."""


def allowed_hosts(s: Settings) -> list[str]:
    hosts: set[str] = set()
    if s.adi_endpoint:
        hosts.add(urllib.parse.urlparse(s.adi_endpoint).hostname or "")
    if s.adi_use_entra_id:     # Entra ID token endpoints, for ADI auth only
        hosts.add(urllib.parse.urlparse(os.getenv("AZURE_AUTHORITY_HOST", "https://login.microsoftonline.com")).hostname or "")
        hosts.add("169.254.169.254")                      # managed identity (IMDS)
    if s.vision_enabled:
        base = os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        hosts.add(urllib.parse.urlparse(base).hostname or "")
    hosts.update(h.lower() for h in s.network_allowed_extra_hosts)
    return sorted(h.lower().rstrip(".") for h in hosts if h)


_GUARD_LOCK = threading.Lock()
_GUARD_STATE: dict[str, Any] = {"depth": 0, "real": None, "allowed": set(), "blocked": []}


@contextlib.contextmanager
def network_guard(s: Settings):
    """Refuse DNS lookups (and so connections) to any host but ADI / the LLM while active.

    Every Python HTTP stack (requests/urllib3, httpx, asyncio) resolves through socket.getaddrinfo,
    so this covers the ADI SDK, langchain/OpenAI, LangSmith, telemetry and anything else imported.
    """
    if not s.network_guard:
        yield []
        return
    allowed = allowed_hosts(s)
    with _GUARD_LOCK:
        if _GUARD_STATE["depth"] == 0:
            real = socket.getaddrinfo
            _GUARD_STATE["real"] = real

            def guarded(host, *args, **kwargs):
                name = host.decode("idna") if isinstance(host, bytes) else host
                if name is None or str(name).lower().rstrip(".") in _GUARD_STATE["allowed"]:
                    return real(host, *args, **kwargs)
                _GUARD_STATE["blocked"].append(str(name))
                raise NetworkBlocked(f"network access to {name!r} blocked: only ADI and the LLM are allowed")

            socket.getaddrinfo = guarded
        _GUARD_STATE["depth"] += 1
        _GUARD_STATE["allowed"] |= set(allowed)
    try:
        yield allowed
    finally:
        with _GUARD_LOCK:
            _GUARD_STATE["depth"] -= 1
            if _GUARD_STATE["depth"] == 0:
                socket.getaddrinfo = _GUARD_STATE["real"]
                _GUARD_STATE["allowed"] = set()


# =========================================================================== #
# 3. Images: normalization, hashing, ADI size limits
# =========================================================================== #
def _pil():
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = 400_000_000
    return Image


def metafile_kind(data: bytes) -> Optional[str]:
    if len(data) >= 44 and data[40:44] == b" EMF":
        return "emf"
    if data[:4] == b"\xd7\xcd\xc6\x9a" or data[:4] in (b"\x01\x00\x09\x00", b"\x02\x00\x09\x00"):
        return "wmf"
    return None


def to_rgb(im):
    Image = _pil()
    import numpy as np

    if im.mode in ("I;16", "I;16B", "I;16L", "I", "F"):
        a = np.asarray(im, dtype=np.float64)
        top = a.max() or 1.0
        im = Image.fromarray((a / top * 255.0).clip(0, 255).astype("uint8"), "L")
    if im.mode == "CMYK":
        im = im.convert("RGB")
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.getchannel("A"))
        return bg
    return im if im.mode == "RGB" else im.convert("RGB")


def png_bytes(im) -> bytes:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=False)
    return buf.getvalue()


def pixel_sha256(im) -> str:
    """Hash of decoded pixels: the same picture re-encoded or recompressed still matches."""
    return sha256_bytes(f"{im.width}x{im.height}:".encode() + im.tobytes())


_DCT_CACHE: dict[int, Any] = {}


def _dct_matrix(n: int):
    import numpy as np

    if n not in _DCT_CACHE:
        k = np.arange(n)[:, None]
        i = np.arange(n)[None, :]
        m = np.cos(np.pi * (2 * i + 1) * k / (2 * n)) * math.sqrt(2.0 / n)
        m[0, :] /= math.sqrt(2.0)
        _DCT_CACHE[n] = m
    return _DCT_CACHE[n]


def phash(im) -> str:
    """64-bit perceptual hash (DCT of a 32x32 greyscale image, top-left 8x8 vs median)."""
    import numpy as np

    Image = _pil()
    g = np.asarray(im.convert("L").resize((32, 32), Image.Resampling.LANCZOS), dtype=np.float64)
    d = _dct_matrix(32) @ g @ _dct_matrix(32).T
    low = d[:8, :8].flatten()
    bits = low > np.median(low)
    return f"{int(''.join('1' if b else '0' for b in bits), 2):016x}"


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def fit_for_adi(im, s: Settings):
    """Pad tiny images and downscale oversize ones to ADI's limits. Returns (image, scale, padded)."""
    Image = _pil()
    w, h = im.size
    scale = 1.0
    if max(w, h) > s.adi_max_image_px:
        scale = s.adi_max_image_px / max(w, h)
        im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)
        w, h = im.size
    padded = False
    if min(w, h) < s.adi_min_image_px:
        canvas = Image.new("RGB", (max(w, s.adi_min_image_px), max(h, s.adi_min_image_px)), (255, 255, 255))
        canvas.paste(im, (0, 0))      # top-left: coordinates of the original stay valid
        im, padded = canvas, True
    return im, scale, padded


def images_to_pdf(pngs: list[bytes], s: Settings) -> bytes:
    """One image per page, lossless, each page within ADI's page-size limit."""
    import pymupdf

    Image = _pil()
    doc = pymupdf.open()
    for png in pngs:
        im = Image.open(io.BytesIO(png))
        im, _, _ = fit_for_adi(to_rgb(im), s)
        w, h = im.size
        dpi = max(72.0, math.ceil(max(w, h) / s.adi_max_page_inches))
        page = doc.new_page(width=w * 72.0 / dpi, height=h * 72.0 / dpi)
        page.insert_image(page.rect, stream=png_bytes(im))
    data = doc.tobytes(garbage=3, deflate=True, no_new_id=True)
    doc.close()
    return data


# =========================================================================== #
# 4. LibreOffice
# =========================================================================== #
SOFFICE_TARGETS = {"docx": "docx:MS Word 2007 XML", "xlsx": "xlsx:Calc MS Excel 2007 XML",
                   "pptx": "pptx:Impress MS PowerPoint 2007 XML", "png": "png"}


def soffice_binary(s: Settings) -> Optional[str]:
    for c in (s.soffice_path, shutil.which("soffice"), shutil.which("libreoffice"),
              "/Applications/LibreOffice.app/Contents/MacOS/soffice", "/usr/bin/soffice",
              "/usr/lib/libreoffice/program/soffice", r"C:\Program Files\LibreOffice\program\soffice.exe"):
        if c and Path(c).exists():
            return c
    return None


def soffice_convert(src: Path, target: str, out_dir: Path, s: Settings) -> Path:
    """Headless, isolated profile, one process per conversion, killed on timeout."""
    exe = soffice_binary(s)
    if not exe:
        raise DocError(f"LibreOffice (soffice) not found; needed to convert {src.name} to {target}")
    out_dir.mkdir(parents=True, exist_ok=True)
    profile = Path(tempfile.mkdtemp(prefix="lo_profile_"))
    cmd = [exe, f"-env:UserInstallation={profile.as_uri()}", "--headless", "--norestore", "--nologo",
           "--nodefault", "--nofirststartwizard", "--convert-to", SOFFICE_TARGETS[target],
           "--outdir", str(out_dir), str(src)]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            start_new_session=(os.name != "nt"))
    try:
        _, err = proc.communicate(timeout=s.soffice_timeout_s)
    except subprocess.TimeoutExpired:
        if os.name != "nt":
            os.killpg(proc.pid, signal.SIGKILL)
        else:
            proc.kill()
        proc.communicate()
        raise DocError(f"LibreOffice timed out after {s.soffice_timeout_s}s converting {src.name}")
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    out = out_dir / f"{src.stem}.{target}"
    if not out.exists() or out.stat().st_size == 0:
        raise DocError(f"LibreOffice produced no {target} for {src.name}: "
                       f"{(err or b'').decode('utf-8', 'replace')[-400:]}")
    return out


def metafile_to_png(data: bytes, kind: str, work: Path, s: Settings) -> Optional[bytes]:
    if not soffice_binary(s):
        return None
    d = Path(tempfile.mkdtemp(prefix="mf_", dir=work))
    src = d / f"image.{kind}"
    src.write_bytes(data)
    try:
        return soffice_convert(src, "png", d / "out", s).read_bytes()
    except DocError as exc:
        log.debug("metafile conversion failed: %s", exc)
        return None


# =========================================================================== #
# 5. ADI client, cache, fake client, result joining
# =========================================================================== #
@dataclass
class ADIResponse:
    result: dict                 # analyzeResult as a dict (camelCase keys, as the REST API returns it)
    result_id: Optional[str]     # operation id, for get_analyze_result_figure
    cached: bool = False


class ADIClient:
    """Thin wrapper over azure-ai-documentintelligence with 429/5xx backoff."""

    def __init__(self, s: Settings):
        from azure.ai.documentintelligence import DocumentIntelligenceClient

        if not s.adi_endpoint:
            raise DocError("AZURE_DI_ENDPOINT is not set")
        if s.adi_use_entra_id:
            from azure.identity import DefaultAzureCredential

            # service credentials only: no Azure CLI / PowerShell / azd / browser sign-in fallbacks
            cred = DefaultAzureCredential(exclude_cli_credential=True, exclude_powershell_credential=True,
                                          exclude_developer_cli_credential=True,
                                          exclude_interactive_browser_credential=True)
        else:
            from azure.core.credentials import AzureKeyCredential

            if not s.adi_key:
                raise DocError("AZURE_DI_KEY is not set (or set AZURE_DI_USE_ENTRA_ID=true)")
            cred = AzureKeyCredential(s.adi_key)
        self.s = s
        self.client = DocumentIntelligenceClient(
            s.adi_endpoint, cred, api_version=s.adi_api_version,
            retry_total=s.adi_max_retries, retry_backoff_factor=s.adi_backoff_base_s,
            retry_backoff_max=s.adi_backoff_max_s)

    def _retry(self, fn: Callable[[], Any]) -> Any:
        from azure.core.exceptions import HttpResponseError, ServiceRequestError

        for attempt in range(self.s.adi_max_retries + 1):
            try:
                return fn()
            except HttpResponseError as exc:
                status = getattr(exc, "status_code", None)
                if status not in (429, 500, 502, 503, 504) or attempt == self.s.adi_max_retries:
                    raise
                ra = exc.response.headers.get("Retry-After") if exc.response is not None else None
                delay = float(ra) if ra and ra.strip().isdigit() else \
                    min(self.s.adi_backoff_base_s * 2 ** attempt, self.s.adi_backoff_max_s)
                log.warning("ADI %s; retrying in %.0fs", status, delay)
                time.sleep(delay)
            except ServiceRequestError:
                if attempt == self.s.adi_max_retries:
                    raise
                time.sleep(min(self.s.adi_backoff_base_s * 2 ** attempt, self.s.adi_backoff_max_s))
        raise RuntimeError("unreachable")

    def analyze(self, data: bytes, *, want_figures: bool) -> ADIResponse:
        from azure.ai.documentintelligence.models import (AnalyzeOutputOption, DocumentAnalysisFeature,
                                                          DocumentContentFormat, StringIndexType)

        features = [DocumentAnalysisFeature.OCR_HIGH_RESOLUTION] if self.s.adi_ocr_high_resolution else None
        output = [AnalyzeOutputOption.FIGURES] if want_figures else None

        def call():
            poller = self.client.begin_analyze_document(
                self.s.adi_model_id, io.BytesIO(data), content_type="application/octet-stream",
                output_content_format=DocumentContentFormat.MARKDOWN,
                string_index_type=StringIndexType.UNICODE_CODE_POINT,   # offsets == Python str indices
                features=features, output=output)
            result = poller.result(timeout=self.s.adi_poll_timeout_s)
            rid = None
            try:
                rid = poller.details.get("operation_id")
            except Exception:  # noqa: BLE001
                pass
            return ADIResponse(result.as_dict(), rid)

        return self._retry(call)

    def get_figure(self, result_id: str, figure_id: str) -> Optional[bytes]:
        def call():
            return b"".join(self.client.get_analyze_result_figure(
                model_id=self.s.adi_model_id, result_id=result_id, figure_id=figure_id))

        return self._retry(call)


class FakeADIClient:
    """Offline ADI: replays recorded analyzeResult JSON or calls a responder.

    replay_dir: files named <sha256 of the request bytes>.json holding {"analyzeResult": {...}}
                (ADI_RECORD_DIR writes them from live runs).
    responder:  callable(data: bytes, want_figures: bool) -> analyzeResult dict (tests).
    """

    def __init__(self, responder: Optional[Callable[[bytes, bool], dict]] = None,
                 replay_dir: Optional[str | Path] = None):
        self.responder = responder
        self.replay_dir = Path(replay_dir) if replay_dir else None
        self.calls: list[dict] = []
        self.figure_calls: list[tuple[str, str]] = []
        self._lock = threading.Lock()

    def analyze(self, data: bytes, *, want_figures: bool) -> ADIResponse:
        sha = sha256_bytes(data)
        with self._lock:
            self.calls.append({"sha256": sha, "bytes": len(data), "want_figures": want_figures})
        if self.replay_dir and (self.replay_dir / f"{sha}.json").exists():
            rec = json.loads((self.replay_dir / f"{sha}.json").read_text(encoding="utf-8"))
            return ADIResponse(rec.get("analyzeResult", rec), rec.get("resultId"))
        if self.responder is None:
            raise DocError(f"FakeADIClient: no recorded response for {sha}")
        return ADIResponse(self.responder(data, want_figures), f"fake-{sha[:12]}")

    def get_figure(self, result_id: str, figure_id: str) -> Optional[bytes]:
        self.figure_calls.append((result_id, figure_id))
        return None


@dataclass
class Stats:
    adi_calls: int = 0
    adi_cache_hits: int = 0
    adi_pages_billed: int = 0
    adi_pages_total: int = 0
    vision_calls: int = 0
    vision_cache_hits: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def as_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k != "lock"}


class CachedADI:
    """Cache key = sha256(input or its source material) + model + API version + features + outputs."""

    def __init__(self, client: Any, s: Settings, stats: Stats):
        self.client, self.s, self.stats = client, s, stats
        self.dir = Path(os.path.expanduser(s.cache_dir)) / "adi"

    def key(self, material: str, want_figures: bool) -> str:
        return sha256_text(json.dumps({
            "material": material, "model": self.s.adi_model_id, "api": self.s.adi_api_version,
            "features": ["ocrHighResolution"] if self.s.adi_ocr_high_resolution else [],
            "output": ["figures"] if want_figures else [], "format": "markdown",
            "index": "unicodeCodePoint", "pipeline": PIPELINE_VERSION}, sort_keys=True))

    def analyze(self, data: bytes, *, want_figures: bool, material: Optional[str] = None) -> ADIResponse:
        key = self.key(material or sha256_bytes(data), want_figures)
        path = self.dir / f"{key}.json"
        if self.s.cache_enabled and path.exists():
            rec = json.loads(path.read_text(encoding="utf-8"))
            with self.stats.lock:
                self.stats.adi_cache_hits += 1
                self.stats.adi_pages_total += len(rec["analyzeResult"].get("pages") or [])
            return ADIResponse(rec["analyzeResult"], rec.get("resultId"), cached=True)
        resp = self.client.analyze(data, want_figures=want_figures)
        n_pages = len(resp.result.get("pages") or [])
        with self.stats.lock:
            self.stats.adi_calls += 1
            self.stats.adi_pages_billed += n_pages
            self.stats.adi_pages_total += n_pages
        rec = {"analyzeResult": resp.result, "resultId": resp.result_id}
        if self.s.cache_enabled:
            write_json(path, rec)
        if self.s.adi_record_dir:
            write_json(Path(self.s.adi_record_dir) / f"{sha256_bytes(data)}.json", rec)
        return resp

    def get_figure(self, result_id: str, figure_id: str, material: str) -> Optional[bytes]:
        path = self.dir / "figures" / f"{sha256_text(material + '|' + figure_id)}.png"
        if self.s.cache_enabled and path.exists():
            return path.read_bytes()
        try:
            data = self.client.get_figure(result_id, figure_id)
        except Exception as exc:  # noqa: BLE001 - results expire after 24h; caller crops locally
            log.debug("figure %s unavailable: %s", figure_id, exc)
            return None
        if data and self.s.cache_enabled:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        return data


PAGE_JOIN = "\n\n<!-- PageBreak -->\n\n"


def _shift(obj: Any, doff: int, poff: int) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "span" and isinstance(v, dict) and "offset" in v:
                v["offset"] += doff
            elif k == "spans" and isinstance(v, list):
                for sp in v:
                    sp["offset"] += doff
            elif k == "pageNumber" and isinstance(v, int):
                obj[k] = v + poff
            else:
                _shift(v, doff, poff)
    elif isinstance(obj, list):
        for v in obj:
            _shift(v, doff, poff)


def join_results(parts: list[tuple[dict, int, Optional[str]]]) -> dict:
    """Join analyzeResults of page-range splits: (result, first_page_index0, result_id).

    Offsets and page numbers are shifted; element references (/paragraphs/N) re-indexed.
    The joins are recorded in "_splits" so the joined content stays traceable.
    """
    joined: dict[str, Any] = {k: v for k, v in parts[0][0].items() if not isinstance(v, list) and k != "content"}
    content = ""
    lists: dict[str, list] = {}
    splits = []
    for i, (res, first_page, rid) in enumerate(parts):
        res = copy.deepcopy(res)
        if i:
            content += PAGE_JOIN
        doff = len(content)
        counts = {k: len(v) for k, v in lists.items()}
        _shift(res, doff, first_page)
        for fig in res.get("figures") or []:
            if isinstance(fig.get("id"), str) and "." in fig["id"]:
                pg, n = fig["id"].split(".", 1)
                if pg.isdigit():
                    fig["_originalId"] = fig["id"]
                    fig["id"] = f"{int(pg) + first_page}.{n}"
            fig["_resultId"] = rid
        for sec in res.get("sections") or []:
            sec["elements"] = [re.sub(r"^/(\w+)/(\d+)$", lambda m: f"/{m.group(1)}/{int(m.group(2)) + counts.get(m.group(1), 0)}", e)
                               for e in sec.get("elements") or []]
        content += res.get("content") or ""
        for k, v in res.items():
            if isinstance(v, list):
                lists.setdefault(k, []).extend(v)
        splits.append({"first_page": first_page + 1, "pages": len(res.get("pages") or []),
                       "content_offset": doff, "result_id": rid})
    joined["content"] = content
    joined.update(lists)
    joined["_splits"] = splits
    return joined


# =========================================================================== #
# 6. Data model
# =========================================================================== #
@dataclass
class ImageRecord:
    image_id: str
    num: int
    source_file: str
    doc_id: str
    container_path: str
    anchor: dict
    zone: str                         # body | header | footer | slide | layout_master | background | sheet | html | signature
    marker: Optional[str] = None
    px: Optional[list[int]] = None
    sha256_pixels: Optional[str] = None
    phash: Optional[str] = None
    status: str = "pending"           # ocr | decorative | duplicate | too_small | unsupported
    duplicate_of: Optional[str] = None
    reason: Optional[str] = None
    ocr: Optional[dict] = None        # batch, page, spans, word_count, min_conf, mean_conf
    placement: Optional[dict] = None  # doc_id, method, final_start, final_end
    vision: Optional[dict] = None
    png: Optional[bytes] = field(default=None, repr=False)
    context: dict = field(default_factory=dict, repr=False)   # neighbouring paragraph text, etc.

    def to_json(self) -> dict:
        out = {k: v for k, v in self.__dict__.items() if k not in ("png", "context", "num")}
        if out.get("ocr"):
            out["ocr"] = {k: v for k, v in out["ocr"].items() if k != "text"}
        return out


@dataclass
class Insertion:
    """A thing placed into a document's Markdown: an image or an embedded child document."""

    kind: str                         # image | embedded_doc
    ref_id: str                       # image_id or embed id
    num: int
    anchor: dict
    marker: Optional[str] = None
    target: Any = field(default=None, repr=False)  # where the marker goes in the copy
    context: dict = field(default_factory=dict, repr=False)
    child_doc: Optional[str] = None
    container_path: Optional[str] = None


@dataclass
class Doc:
    doc_id: str
    name: str
    path_in_submission: str
    work_path: Path
    depth: int
    parent: Optional[str] = None
    container_path: Optional[str] = None
    base_dir: Optional[Path] = None   # for relative <img src> in HTML
    kind: str = "unknown"
    route: str = ""
    adi_kind: Optional[str] = None    # pdf | image | docx | xlsx | pptx | html
    status: str = "pending"           # ok | container | error
    error: Optional[str] = None
    notes: list[str] = field(default_factory=list)
    children: list[str] = field(default_factory=list)
    source_sha256: str = ""
    out_name: str = ""
    page_count: Optional[int] = None
    scanned_pages: list[int] = field(default_factory=list)
    sheets: list[dict] = field(default_factory=list)
    slides: int = 0
    charts: list[dict] = field(default_factory=list)
    insertions: list[Insertion] = field(default_factory=list)
    timings: dict = field(default_factory=dict)
    # in-memory state
    pkg: Optional[OOXMLPackage] = field(default=None, repr=False)
    html_text: Optional[str] = field(default=None, repr=False)
    is_email_body: bool = False
    adi_bytes: Optional[bytes] = field(default=None, repr=False)
    adi_material: str = ""
    adi: Optional[ADIResponse] = field(default=None, repr=False)
    vision_figures: dict = field(default_factory=dict, repr=False)   # ADI figure id -> vision output
    markdown: Optional[str] = field(default=None, repr=False)
    raw_markdown: Optional[str] = field(default=None, repr=False)   # ADI-style (with HTML), before clean-up
    index: Optional["CitationIndex"] = field(default=None, repr=False)

    def manifest(self) -> dict:
        return {
            "doc_id": self.doc_id, "name": self.name, "path_in_submission": self.path_in_submission,
            "parent": self.parent, "container_path": self.container_path, "depth": self.depth,
            "type": self.kind, "route": self.route, "adi_input": self.adi_kind, "status": self.status,
            "error": self.error, "notes": self.notes, "children": self.children,
            "source_sha256": self.source_sha256, "page_count": self.page_count,
            "scanned_pages": self.scanned_pages, "sheets": self.sheets or None,
            "adi_cached": self.adi.cached if self.adi else None,
            "adi_pages": len(self.adi.result.get("pages") or []) if self.adi else 0,
            "outputs": {"markdown": f"{self.out_name}.md",
                        "adi_json": f"{self.out_name}.adi.json" if self.adi else None,
                        "index": f"{self.out_name}.index.json"} if self.markdown is not None else None,
            "embedded": [{"embed_id": i.ref_id, "child_doc": i.child_doc, "container_path": i.container_path,
                          "anchor": i.anchor} for i in self.insertions if i.kind == "embedded_doc"],
            "timings": self.timings,
        }


# =========================================================================== #
# 7. Submission: unpack, convert, extract images
# =========================================================================== #
CHROME_ZONES = {"header", "footer", "signature"}


class _ImgFinder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.found: list[tuple[tuple[int, int], str, dict]] = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.found.append((self.getpos(), self.get_starttag_text() or "", dict(attrs)))

    handle_startendtag = handle_starttag


class Submission:
    def __init__(self, s: Settings, adi_client: Any = None, vision_model: Any = None):
        self.s = s
        self.stats = Stats()
        self._adi_client = adi_client
        self._cadi: Optional[CachedADI] = None
        self.vision_model = vision_model
        self.work = Path(s.work_dir) if s.work_dir else Path(tempfile.mkdtemp(prefix="adi_doc2md_"))
        self.work.mkdir(parents=True, exist_ok=True)
        self.docs: dict[str, Doc] = {}
        self.images: list[ImageRecord] = []
        self.image_by_id: dict[str, ImageRecord] = {}
        self.charts: list[dict] = []
        self.errors: list[dict] = []
        self.image_batches: list[dict] = []
        self.timings: dict[str, float] = {}
        self.root: Optional[str] = None
        self.unpacked_bytes = 0
        self.marker_prefix = ""
        self._seq = 0
        self._out_names: set[str] = set()

    # --- ADI access ----------------------------------------------------------
    @property
    def cadi(self) -> CachedADI:
        if self._cadi is None:
            self._cadi = CachedADI(self._adi_client or ADIClient(self.s), self.s, self.stats)
        return self._cadi

    def next_num(self) -> int:
        self._seq += 1
        return self._seq

    def error(self, doc: Optional[Doc], msg: str, **extra) -> None:
        self.errors.append({"doc_id": doc.doc_id if doc else None,
                            "file": doc.path_in_submission if doc else None, "error": msg, **extra})

    # --- documents -------------------------------------------------------------
    def add_file(self, src: Path, name: str, parent: Optional[Doc] = None, container_path: Optional[str] = None,
                 data: Optional[bytes] = None, base_dir: Optional[Path] = None) -> Optional[Doc]:
        depth = parent.depth + 1 if parent else 0
        path_in = f"{parent.path_in_submission} > {name}" if parent else name
        if len(self.docs) >= self.s.max_files:
            self.error(parent, f"max_files ({self.s.max_files}) reached; skipped {path_in}")
            return None
        if depth > self.s.max_depth:
            self.error(parent, f"max_depth ({self.s.max_depth}) exceeded; skipped {path_in}")
            return None
        if parent is not None:
            size = len(data) if data is not None else src.stat().st_size
            if self.unpacked_bytes + size > self.s.max_unpacked_bytes:
                self.error(parent, f"max_unpacked_bytes reached; skipped {path_in}")
                return None
            self.unpacked_bytes += size
        doc_id = f"doc_{len(self.docs) + 1:04d}"
        dst = self.work / "src" / doc_id / safe_name(name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if data is not None:
            dst.write_bytes(data)
        else:
            shutil.copyfile(src, dst)                       # never touch the user's original
        doc = Doc(doc_id, name, path_in, dst, depth, parent.doc_id if parent else None, container_path,
                  base_dir=base_dir)
        doc.source_sha256 = sha256_bytes(dst.read_bytes())
        doc.out_name = self._unique_out_name(name)
        self.docs[doc_id] = doc
        if parent:
            parent.children.append(doc_id)
        else:
            self.root = doc_id
        t0 = time.perf_counter()
        try:
            doc.kind = detect_type(dst)
            self._route(doc)
            if doc.status == "pending":
                doc.status = "ok"
        except DocError as exc:
            doc.status, doc.error = "error", str(exc)
            self.error(doc, str(exc))
        except Exception as exc:  # noqa: BLE001 - one bad file never fails the submission
            log.exception("failed: %s", path_in)
            doc.status, doc.error = "error", f"{type(exc).__name__}: {exc}"
            self.error(doc, doc.error)
        doc.timings["ingest_s"] = round(time.perf_counter() - t0, 3)
        return doc

    def _unique_out_name(self, name: str) -> str:
        base = safe_name(name)
        out, n = base, 2
        while out.lower() in self._out_names:
            out, n = f"{base}__{n}", n + 1
        self._out_names.add(out.lower())
        return out

    def _route(self, doc: Doc) -> None:
        k, s = doc.kind, self.s
        if k == "encrypted_office":
            raise DocError("encrypted Office file (EncryptedPackage); not sent to ADI")
        if k == "corrupt_zip":
            raise DocError("corrupt ZIP container")
        if k in ("unknown", "ole_unknown"):
            raise DocError("unknown or unsupported file type; not sent to ADI")
        if k == "pdf":
            self._ingest_pdf(doc)
        elif k in IMAGE_KINDS:
            self._ingest_image(doc)
        elif k in DOCX_KINDS | SOFFICE_TO_DOCX:
            path = doc.work_path
            if k in SOFFICE_TO_DOCX:
                path = soffice_convert(doc.work_path, "docx", doc.work_path.parent / "conv", s)
            doc.adi_kind, doc.route = "docx", (f"{k}->libreoffice->docx" if k in SOFFICE_TO_DOCX else k) + "+markers"
            self._ingest_docx(doc, path)
        elif k in XLSX_KINDS | SOFFICE_TO_XLSX:
            path, route = doc.work_path, k
            if k in SOFFICE_TO_XLSX:
                if k == "xlsm" and not soffice_binary(s):
                    doc.notes.append("LibreOffice not found: xlsm sent as xlsx with a normalized content type")
                    route = "xlsm->xlsx(content-type)"
                else:
                    path = soffice_convert(doc.work_path, "xlsx", doc.work_path.parent / "conv", s)
                    route = f"{k}->libreoffice->xlsx"
            doc.adi_kind, doc.route = "xlsx", route
            self._ingest_xlsx(doc, path)
        elif k in PPTX_KINDS | SOFFICE_TO_PPTX:
            path = doc.work_path
            if k in SOFFICE_TO_PPTX:
                path = soffice_convert(doc.work_path, "pptx", doc.work_path.parent / "conv", s)
            doc.adi_kind, doc.route = "pptx", (f"{k}->libreoffice->pptx" if k in SOFFICE_TO_PPTX else k) + "+markers"
            self._ingest_pptx(doc, path)
        elif k == "html":
            doc.adi_kind, doc.route = "html", "html+markers"
            self._ingest_html(doc, decode_text(doc.work_path.read_bytes()), doc.base_dir, {})
        elif k == "eml":
            self._ingest_eml(doc)
        elif k == "msg":
            self._ingest_msg(doc)
        elif k in ("csv", "tsv"):
            self._ingest_csv(doc)
        elif k in ("txt", "md"):
            text = decode_text(doc.work_path.read_bytes())
            doc.adi_kind, doc.route = "html", f"{k}->html(pre)"
            doc.html_text = (f"<!DOCTYPE html><html><head><meta charset=\"utf-8\"><title>{html.escape(doc.name)}"
                             f"</title></head><body><pre>{html.escape(text)}</pre></body></html>")
        elif k == "zip":
            self._ingest_zip(doc)
        else:
            raise DocError(f"no route for type {k}")

    # --- PDF ---------------------------------------------------------------------
    def _ingest_pdf(self, doc: Doc) -> None:
        import pymupdf

        data = doc.work_path.read_bytes()
        try:
            pdf = pymupdf.open(stream=data, filetype="pdf")
        except Exception as exc:  # noqa: BLE001
            raise DocError(f"corrupt PDF: {exc}") from exc
        if pdf.needs_pass:
            raise DocError("encrypted PDF (password required); not sent to ADI")
        doc.adi_kind, doc.route = "pdf", "pdf"
        doc.page_count = pdf.page_count
        for i, page in enumerate(pdf):
            if not page.get_text("text").strip():
                doc.scanned_pages.append(i + 1)
        try:
            names = pdf.embfile_names()
        except Exception:  # noqa: BLE001
            names = []
        for name in names:
            try:
                blob = pdf.embfile_get(name)
                info = pdf.embfile_info(name)
                fname = info.get("filename") or name
            except Exception as exc:  # noqa: BLE001
                self.error(doc, f"embedded file {name}: {exc}")
                continue
            self._add_embedded(doc, blob, fname, f"pdf:embedded/{fname}", {"kind": "pdf_attachment", "name": fname})
        pdf.close()
        doc.adi_bytes = data
        doc.adi_material = f"{doc.source_sha256}|pdf"

    # --- standalone images ---------------------------------------------------------
    def _ingest_image(self, doc: Doc) -> None:
        Image = _pil()
        data = doc.work_path.read_bytes()
        doc.adi_kind, doc.route = "image", doc.kind
        doc.page_count = 1
        doc.scanned_pages = [1]
        if doc.kind in ("gif", "webp"):
            im = Image.open(io.BytesIO(data))
            frames = getattr(im, "n_frames", 1)
            if frames > 1:
                doc.notes.append(f"{frames} frames; first frame used")
            im.seek(0)
            im, scale, padded = fit_for_adi(to_rgb(im), self.s)
            data = png_bytes(im)
            doc.route = f"{doc.kind}->png"
            self._note_fit(doc, scale, padded)
        elif doc.kind != "heif":
            try:
                im = Image.open(io.BytesIO(data))
                if getattr(im, "n_frames", 1) == 1:
                    w, h = im.size
                    if max(w, h) > self.s.adi_max_image_px or min(w, h) < self.s.adi_min_image_px:
                        im, scale, padded = fit_for_adi(to_rgb(im), self.s)
                        data = png_bytes(im)
                        doc.route += "->png(fit)"
                        self._note_fit(doc, scale, padded)
                else:
                    doc.page_count = im.n_frames
                    doc.scanned_pages = list(range(1, im.n_frames + 1))
            except Exception as exc:  # noqa: BLE001
                raise DocError(f"cannot read image: {exc}") from exc
        if len(data) > self.s.adi_max_file_bytes:
            raise DocError(f"image is {len(data)} bytes, over ADI's limit {self.s.adi_max_file_bytes}")
        doc.adi_bytes = data
        doc.adi_material = f"{doc.source_sha256}|{doc.route}|{self.s.adi_min_image_px}|{self.s.adi_max_image_px}"

    @staticmethod
    def _note_fit(doc: Doc, scale: float, padded: bool) -> None:
        if scale != 1.0:
            doc.notes.append(f"downscaled by {scale:.4f} to fit ADI limits (polygons are in scaled pixels)")
        if padded:
            doc.notes.append("padded (right/bottom) to ADI minimum size")

    # --- embedded images (shared by all container formats) ----------------------------
    def _add_image(self, doc: Doc, data: bytes, container_path: str, anchor: dict, zone: str,
                   context: Optional[dict] = None, target: Any = None) -> ImageRecord:
        num = self.next_num()
        rec = ImageRecord(f"img_{num:04d}", num, doc.name, doc.doc_id, container_path, anchor, zone,
                          context=context or {})
        if data[:2] == b"\x1f\x8b":            # .emz / .wmz
            import gzip

            try:
                data = gzip.decompress(data)
            except OSError:
                pass
        mk = metafile_kind(data)
        if mk:
            png = metafile_to_png(data, mk, self.work, self.s)
            if png is None:
                rec.status, rec.reason = "unsupported", f"{mk.upper()} needs LibreOffice for conversion"
            data = png or data
        if rec.status == "pending":
            try:
                Image = _pil()
                im = Image.open(io.BytesIO(data))
                im.seek(0)
                im.load()
                im = to_rgb(im)
                rec.px = [im.width, im.height]
                rec.sha256_pixels = pixel_sha256(im)
                rec.phash = phash(im)
                rec.png = png_bytes(im)        # full resolution, never a thumbnail
            except Exception as exc:  # noqa: BLE001
                rec.status, rec.reason = "unsupported", f"cannot decode image: {exc}"
        self.images.append(rec)
        self.image_by_id[rec.image_id] = rec
        doc.insertions.append(Insertion("image", rec.image_id, num, anchor, target=target,
                                        context=context or {}, container_path=container_path))
        return rec

    def _add_embedded(self, doc: Doc, data: bytes, name: str, container_path: str, anchor: dict,
                      context: Optional[dict] = None, target: Any = None) -> None:
        num = self.next_num()
        child = self.add_file(Path(name), name, doc, container_path, data=data)
        doc.insertions.append(Insertion("embedded_doc", f"emb_{num:04d}", num, anchor, target=target,
                                        context=context or {}, child_doc=child.doc_id if child else None,
                                        container_path=container_path))

    def _add_chart(self, doc: Doc, pkg: OOXMLPackage, part: Optional[str], anchor: dict) -> None:
        ranges: list[str] = []
        title = None
        if part and part in pkg.names:
            root = pkg.tree(part)
            ranges = sorted({f.text for f in root.iter(q("c", "f")) if f.text})
            t = root.find(f".//{q('c', 'title')}")
            if t is not None:
                title = "".join(x.text or "" for x in t.iter(q("a", "t"))) or None
        rec = {"chart_id": f"chart_{len(self.charts) + 1:04d}", "doc_id": doc.doc_id, "source_file": doc.name,
               "container_path": part, "anchor": anchor, "title": title, "source_ranges": ranges,
               "note": "native Office chart: data lives in cells / chart XML; not OCR'd in v1"}
        self.charts.append(rec)
        doc.charts.append(rec)

    def _ole_payload(self, data: bytes, name: str) -> tuple[bytes, str]:
        """Extract the real file from an OLE embedding (.bin). Returns (bytes, file name)."""
        if data[:4] == b"PK\x03\x04" or data[:4] == b"%PDF":
            return data, name
        if data[:8] != OLE_MAGIC:
            return data, name
        try:
            import olefile
        except ImportError:
            if _u16("WordDocument") in data:
                return data, Path(name).stem + ".doc"
            if _u16("Workbook") in data:
                return data, Path(name).stem + ".xls"
            raise DocError(f"OLE embedding {name}: install olefile to extract its payload")
        ole = olefile.OleFileIO(data)
        try:
            streams = ["/".join(p) for p in ole.listdir()]
            if "Package" in streams:
                return ole.openstream("Package").read(), Path(name).stem + ".bin"
            if "CONTENTS" in streams:
                return ole.openstream("CONTENTS").read(), Path(name).stem + ".pdf"
            if "\x01Ole10Native" in streams:
                raw = ole.openstream("\x01Ole10Native").read()
                return self._ole10native(raw, name)
            if "WordDocument" in streams:
                return data, Path(name).stem + ".doc"
            if "Workbook" in streams or "Book" in streams:
                return data, Path(name).stem + ".xls"
            if "PowerPoint Document" in streams:
                return data, Path(name).stem + ".ppt"
            if "EncryptedPackage" in streams:
                return data, Path(name).stem + ".encrypted"
        finally:
            ole.close()
        raise DocError(f"OLE embedding {name}: no known payload stream")

    @staticmethod
    def _ole10native(raw: bytes, name: str) -> tuple[bytes, str]:
        def cstr(i: int) -> tuple[str, int]:
            j = raw.index(b"\x00", i)
            return raw[i:j].decode("latin-1"), j + 1

        i = 4 + 2                                          # total size, flags
        label, i = cstr(i)
        _src, i = cstr(i)
        i += 8                                             # two unknown longs
        _tmp, i = cstr(i)
        size = struct.unpack("<I", raw[i:i + 4])[0]
        return raw[i + 4:i + 4 + size], (label or name)

    def _embedding(self, doc: Doc, pkg: OOXMLPackage, part: str, anchor: dict, context: dict, target: Any) -> None:
        try:
            data, name = self._ole_payload(pkg.read(part), posixpath.basename(part))
        except DocError as exc:
            self.error(doc, str(exc), container_path=part)
            return
        self._add_embedded(doc, data, name, part, anchor, context, target)

    # --- DOCX ------------------------------------------------------------------------
    def _ingest_docx(self, doc: Doc, path: Path) -> None:
        pkg = OOXMLPackage(path)
        doc.pkg = pkg
        if "word/document.xml" not in pkg.names:
            raise DocError("DOCX has no word/document.xml")
        parts = ["word/document.xml"]
        for kind in ("header", "footer"):
            parts += sorted((n for n in pkg.names if re.fullmatch(rf"word/{kind}\d*\.xml", n)), key=natural_key)
        embedded_seen: set[str] = set()
        for part in parts:
            zone = "body" if part == "word/document.xml" else ("header" if "header" in part else "footer")
            root, rels = pkg.tree(part), pkg.rels(part)
            paras = list(root.iter(q("w", "p")))
            pidx = {p: i for i, p in enumerate(paras)}
            texts = [docx_para_text(p) for p in paras]
            tags = (q("a", "blip"), q("v", "imagedata"), q("w", "object"), q("c", "chart"))
            for el in root.iter(*tags):
                if in_fallback(el):
                    continue
                if el.tag == q("v", "imagedata") and nearest(el, q("w", "object")) is not None:
                    continue                                   # preview picture of an OLE object
                p = nearest(el, q("w", "p"))
                run = nearest(el, q("w", "r"))
                pi = pidx.get(p, -1)
                anchor = {"kind": "docx_paragraph", "paragraph_index": pi, "part": zone, "part_name": part}
                ctx = {"text": texts[pi] if pi >= 0 else "",
                       "prev": next((texts[j] for j in range(pi - 1, -1, -1) if texts[j].strip()), ""),
                       "next": next((texts[j] for j in range(pi + 1, len(texts)) if texts[j].strip()), "")}
                target = ("docx", part, run, p)
                if el.tag == q("c", "chart"):
                    rel = rels.get(el.get(q("r", "id")))
                    self._add_chart(doc, pkg, rel["target"] if rel else None, anchor)
                elif el.tag == q("w", "object"):
                    ole = el.find(f".//{q('o', 'OLEObject')}")
                    rel = rels.get(ole.get(q("r", "id"))) if ole is not None else None
                    if rel and not rel["external"] and rel["target"] in pkg.names:
                        embedded_seen.add(rel["target"])
                        self._embedding(doc, pkg, rel["target"], anchor, ctx, target)
                else:
                    rid = (el.get(q("r", "embed")) or el.get(q("r", "link"))) if el.tag == q("a", "blip") \
                        else el.get(q("r", "id"))
                    rel = rels.get(rid)
                    if not rel:
                        continue
                    if rel["external"] or rel["target"] not in pkg.names:
                        rec = self._add_image(doc, b"", rel["target"], anchor, zone, ctx)
                        rec.status, rec.reason = "unsupported", "linked (external) image not embedded in the file"
                        continue
                    self._add_image(doc, pkg.read(rel["target"]), rel["target"], anchor, zone, ctx, target)
        self._orphan_embeddings(doc, pkg, "word/embeddings/", embedded_seen)

    def _orphan_embeddings(self, doc: Doc, pkg: OOXMLPackage, prefix: str, seen: set[str]) -> None:
        for name in sorted(n for n in pkg.names if n.startswith(prefix) and n not in seen):
            self._embedding(doc, pkg, name, {"kind": "unanchored_embedding", "part": name}, {}, None)

    # --- PPTX ------------------------------------------------------------------------
    def _ingest_pptx(self, doc: Doc, path: Path) -> None:
        pkg = OOXMLPackage(path)
        doc.pkg = pkg
        pres = "ppt/presentation.xml"
        if pres not in pkg.names:
            raise DocError("PPTX has no ppt/presentation.xml")
        prels = pkg.rels(pres)
        slides = [prels[s.get(q("r", "id"))]["target"] for s in pkg.tree(pres).iter(q("p", "sldId"))
                  if s.get(q("r", "id")) in prels]
        doc.slides = len(slides)
        shape_tags = {q("p", "pic"), q("p", "sp"), q("p", "graphicFrame"), q("p", "cxnSp")}
        seen: set[str] = set()
        for sn, part in enumerate(slides, 1):
            root, rels = pkg.tree(part), pkg.rels(part)
            hidden = root.get("show") == "0"
            for el in root.iter(q("a", "blip"), q("p", "oleObj"), q("c", "chart")):
                if in_fallback(el):
                    continue
                if el.tag == q("a", "blip") and nearest(el, q("p", "oleObj")) is not None:
                    continue
                background = nearest(el, q("p", "bg")) is not None
                shape = None if background else nearest(el, shape_tags)
                anchor = {"kind": "pptx_slide", "slide": sn, "part": part, "box": _shape_box(shape),
                          "hidden": hidden}
                target = ("pptx", part, shape) if shape is not None else None
                if el.tag == q("c", "chart"):
                    rel = rels.get(el.get(q("r", "id")))
                    self._add_chart(doc, pkg, rel["target"] if rel else None, anchor)
                elif el.tag == q("p", "oleObj"):
                    rel = rels.get(el.get(q("r", "id")))
                    if rel and not rel["external"] and rel["target"] in pkg.names:
                        seen.add(rel["target"])
                        self._embedding(doc, pkg, rel["target"], anchor, {}, target)
                else:
                    rel = rels.get(el.get(q("r", "embed")) or el.get(q("r", "link")))
                    if not rel:
                        continue
                    zone = "background" if background else "slide"
                    if rel["external"] or rel["target"] not in pkg.names:
                        rec = self._add_image(doc, b"", rel["target"], anchor, zone)
                        rec.status, rec.reason = "unsupported", "linked (external) image not embedded in the file"
                        continue
                    self._add_image(doc, pkg.read(rel["target"]), rel["target"], anchor, zone, {}, target)
        layouts = sorted((n for n in pkg.names if re.fullmatch(r"ppt/(slideLayouts/slideLayout|slideMasters/slideMaster)\d+\.xml", n)),
                         key=natural_key)
        for part in layouts:
            rels = pkg.rels(part)
            for el in pkg.tree(part).iter(q("a", "blip")):
                rel = rels.get(el.get(q("r", "embed")))
                if rel and not rel["external"] and rel["target"] in pkg.names and not in_fallback(el):
                    self._add_image(doc, pkg.read(rel["target"]), rel["target"],
                                    {"kind": "pptx_layout", "part": part}, "layout_master")
        self._orphan_embeddings(doc, pkg, "ppt/embeddings/", seen)

    # --- XLSX ------------------------------------------------------------------------
    def _ingest_xlsx(self, doc: Doc, path: Path) -> None:
        pkg = OOXMLPackage(path)
        doc.pkg = pkg
        wbp = "xl/workbook.xml"
        if wbp not in pkg.names:
            raise DocError("XLSX has no xl/workbook.xml")
        wrels = pkg.rels(wbp)
        seen: set[str] = set()
        for si, sh in enumerate(pkg.tree(wbp).iter(q("s", "sheet"))):
            rel = wrels.get(sh.get(q("r", "id")))
            name, state = sh.get("name", f"Sheet{si + 1}"), sh.get("state", "visible")
            part = rel["target"] if rel else None
            doc.sheets.append({"index": si, "name": name, "state": state, "part": part})
            if not part or part not in pkg.names:
                continue
            srels = pkg.rels(part)
            for drel in srels.values():
                if drel["type"] != "drawing" or drel["target"] not in pkg.names:
                    continue
                dpart = drel["target"]
                drels = pkg.rels(dpart)
                for anc in pkg.tree(dpart):
                    frm = anc.find(q("xdr", "from"))
                    col = int(frm.findtext(q("xdr", "col")) or 0) if frm is not None else 0
                    row = int(frm.findtext(q("xdr", "row")) or 0) if frm is not None else 0
                    cell = f"{col_letter(col)}{row + 1}"
                    anchor = {"kind": "xlsx_cell", "sheet": name, "sheet_index": si, "cell": cell,
                              "row": row, "col": col, "ref": f"{name}!{cell}"}
                    for el in anc.iter(q("a", "blip"), q("c", "chart")):
                        if in_fallback(el):
                            continue
                        if el.tag == q("c", "chart"):
                            crel = drels.get(el.get(q("r", "id")))
                            self._add_chart(doc, pkg, crel["target"] if crel else None, anchor)
                            continue
                        irel = drels.get(el.get(q("r", "embed")) or el.get(q("r", "link")))
                        if not irel:
                            continue
                        if irel["external"] or irel["target"] not in pkg.names:
                            rec = self._add_image(doc, b"", irel["target"], anchor, "sheet")
                            rec.status, rec.reason = "unsupported", "linked (external) image not embedded in the file"
                            continue
                        self._add_image(doc, pkg.read(irel["target"]), irel["target"], anchor, "sheet")
            for ole in pkg.tree(part).iter(q("s", "oleObject")):
                orel = srels.get(ole.get(q("r", "id")))
                if not orel or orel["external"] or orel["target"] not in pkg.names:
                    continue
                frm = ole.find(f".//{q('s', 'from')}")
                col = int(frm.findtext(q("xdr", "col")) or 0) if frm is not None else 0
                row = int(frm.findtext(q("xdr", "row")) or 0) if frm is not None else 0
                cell = f"{col_letter(col)}{row + 1}"
                seen.add(orel["target"])
                self._embedding(doc, pkg, orel["target"],
                                {"kind": "xlsx_cell", "sheet": name, "sheet_index": si, "cell": cell,
                                 "row": row, "col": col, "ref": f"{name}!{cell}"}, {}, None)
        self._orphan_embeddings(doc, pkg, "xl/embeddings/", seen)

    # --- HTML ------------------------------------------------------------------------
    def _ingest_html(self, doc: Doc, text: str, base_dir: Optional[Path], cid_map: dict[str, tuple[bytes, str]]) -> set[str]:
        """Find <img> tags; resolve their bytes; record images. Returns the Content-IDs used."""
        doc.html_text = text
        finder = _ImgFinder()
        try:
            finder.feed(text)
            finder.close()
        except Exception as exc:  # noqa: BLE001
            doc.notes.append(f"HTML parse warning: {exc}")
        line_starts = [0] + [m.end() for m in re.finditer(r"\n", text)]
        sig_start = len(text) + 1
        if doc.is_email_body:
            for pat in self.s.email_signature_patterns:
                try:
                    m = re.search(pat if pat.startswith("(?") else f"(?i){pat}", text)
                except re.error:
                    continue
                if m:
                    sig_start = min(sig_start, m.start())
        used_cids: set[str] = set()
        cursor = 0
        for idx, ((line, col), tag_text, attrs) in enumerate(finder.found):
            off = line_starts[line - 1] + col if line - 1 < len(line_starts) else -1
            if not tag_text or text[off:off + len(tag_text)] != tag_text:
                off = text.find(tag_text, cursor)
            if off < 0:
                continue
            cursor = off + len(tag_text)
            src = (attrs.get("src") or "").strip()
            zone = "signature" if off > sig_start else "html"
            anchor: dict[str, Any] = {"kind": "html_img", "element_index": idx, "src": src[:200] if not src.startswith("data:") else "data:"}
            data, cpath, err = self._resolve_src(src, base_dir, cid_map)
            if src.lower().startswith("cid:"):
                cid = urllib.parse.unquote(src[4:]).strip("<> ").lower()
                used_cids.add(cid)
                anchor = {"kind": "email_cid", "content_id": cid, "element_index": idx}
            target = ("html", off, off + len(tag_text))
            if data is None:
                rec = self._add_image(doc, b"", cpath or src[:200], anchor, zone, {"alt": attrs.get("alt", "")})
                rec.status, rec.reason = "unsupported", err
                continue
            self._add_image(doc, data, cpath, anchor, zone, {"alt": attrs.get("alt", "")}, target)
        return used_cids

    def _resolve_src(self, src: str, base_dir: Optional[Path],
                     cid_map: dict[str, tuple[bytes, str]]) -> tuple[Optional[bytes], str, str]:
        low = src.lower()
        if not src:
            return None, "", "img without src"
        if low.startswith("data:"):
            header, _, payload = src.partition(",")
            try:
                data = base64.b64decode(payload, validate=False) if ";base64" in header.lower() \
                    else urllib.parse.unquote_to_bytes(payload)
                return data, f"data-uri:{header[5:60]}", ""
            except Exception as exc:  # noqa: BLE001
                return None, "data-uri", f"bad data URI: {exc}"
        if low.startswith("cid:"):
            cid = urllib.parse.unquote(src[4:]).strip("<> ").lower()
            hit = cid_map.get(cid)
            return (hit[0], f"cid:{cid}", "") if hit else (None, f"cid:{cid}", "Content-ID not found in email")
        if (re.match(r"^[a-z][a-z0-9+.\-]*:", low) and not low.startswith("file:///")) or src.startswith(("//", "\\\\")):
            # http(s), ftp, protocol-relative //host, UNC \\server, file://host: never contacted
            return None, src[:200], "external URL not fetched (data goes only to ADI and the LLM)"
        if base_dir is None:
            return None, src[:200], "relative image path without a base folder"
        rel = urllib.parse.unquote(src[7:] if low.startswith("file://") else src.split("?", 1)[0])
        try:
            p = (base_dir / rel).resolve()
            base = base_dir.resolve()
            if base not in p.parents or not p.is_file():
                return None, rel, "local image not found inside the document's folder"
            return p.read_bytes(), rel, ""
        except OSError as exc:
            return None, rel, f"local image unreadable: {exc}"

    # --- email -----------------------------------------------------------------------
    @staticmethod
    def _email_html(headers: dict[str, str], body_html: Optional[str], body_text: Optional[str],
                    attachments: list[str]) -> str:
        rows = "".join(f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>"
                       for k, v in headers.items() if v)
        if attachments:
            rows += f"<tr><th>Attachments</th><td>{html.escape('; '.join(attachments))}</td></tr>"
        head = f"<table class=\"email-headers\">{rows}</table><hr/>"
        if body_html:
            body_html = re.sub(r"(<meta[^>]*charset\s*=\s*[\"']?)[\w-]+", r"\1utf-8", body_html, flags=re.I)
            m = re.search(r"<body[^>]*>", body_html, flags=re.I)
            if m:
                return body_html[:m.end()] + head + body_html[m.end():]
            return f"<!DOCTYPE html><html><head><meta charset=\"utf-8\"></head><body>{head}{body_html}</body></html>"
        return (f"<!DOCTYPE html><html><head><meta charset=\"utf-8\"></head><body>{head}"
                f"<pre>{html.escape(body_text or '')}</pre></body></html>")

    def _finish_email(self, doc: Doc, headers: dict[str, str], body_html: Optional[str], body_text: Optional[str],
                      cid_map: dict[str, tuple[bytes, str]], attachments: list[tuple[str, bytes]]) -> None:
        doc.adi_kind = "html"
        doc.is_email_body = True
        names = [n for n, _ in attachments]
        page = self._email_html(headers, body_html, body_text, names)
        used = self._ingest_html(doc, page, None, cid_map)
        for cid, (data, fname) in cid_map.items():          # inline parts the body never shows
            if cid not in used:
                attachments.append((fname or f"{cid}.bin", data))
        for i, (fname, data) in enumerate(attachments):
            self.add_file(Path(fname), fname, doc, f"attachment[{i}]:{fname}", data=data)

    def _ingest_eml(self, doc: Doc) -> None:
        doc.route = "eml->html+markers"
        msg = email.message_from_bytes(doc.work_path.read_bytes(), policy=email_policy.default)
        headers = {k: str(msg.get(k, "") or "") for k in ("From", "Date", "To", "Cc", "Subject")}
        html_part = msg.get_body(preferencelist=("html",))
        text_part = msg.get_body(preferencelist=("plain",))
        body_html = html_part.get_content() if html_part is not None else None
        body_text = text_part.get_content() if text_part is not None else None
        cid_map: dict[str, tuple[bytes, str]] = {}
        attachments: list[tuple[str, bytes]] = []

        def walk(part):
            if part.get_content_type() == "message/rfc822":
                inner = part.get_payload(0) if part.is_multipart() else part.get_content()
                fname = part.get_filename() or f"{safe_name(str(inner.get('Subject', 'message')))}.eml"
                attachments.append((fname if fname.lower().endswith(".eml") else fname + ".eml", inner.as_bytes()))
                return
            if part.is_multipart():
                for sub in part.iter_parts():
                    walk(sub)
                return
            if part is html_part or part is text_part:
                return
            data = part.get_payload(decode=True) or b""
            fname = part.get_filename()
            cid = (part.get("Content-ID") or "").strip().strip("<>").lower()
            if cid and part.get_content_maintype() == "image":
                cid_map[cid] = (data, fname or f"{safe_name(cid)}.{part.get_content_subtype()}")
            elif fname or part.get_content_disposition() in ("attachment", "inline"):
                ext = "." + part.get_content_subtype() if part.get_content_subtype() else ".bin"
                attachments.append((fname or f"part{len(attachments) + 1}{ext}", data))

        walk(msg)
        self._finish_email(doc, headers, body_html, body_text, cid_map, attachments)

    def _ingest_msg(self, doc: Doc) -> None:
        try:
            import extract_msg
        except ImportError as exc:
            raise DocError("install extract-msg to read .msg files") from exc
        doc.route = "msg->html+markers"
        m = extract_msg.openMsg(str(doc.work_path))
        try:
            headers = {"From": str(m.sender or ""), "Date": str(m.date or ""), "To": str(m.to or ""),
                       "Cc": str(m.cc or ""), "Subject": str(m.subject or "")}
            body_html = None
            try:
                raw = m.htmlBody
                if raw:
                    body_html = decode_text(raw) if isinstance(raw, bytes) else str(raw)
            except Exception as exc:  # noqa: BLE001
                doc.notes.append(f"HTML body unavailable: {exc}")
            body_text = m.body if not body_html else None
            cid_map: dict[str, tuple[bytes, str]] = {}
            attachments: list[tuple[str, bytes]] = []
            for i, att in enumerate(m.attachments):
                fname = (getattr(att, "longFilename", None) or getattr(att, "shortFilename", None)
                         or getattr(att, "displayName", None) or f"attachment{i + 1}")
                data = att.data
                if not isinstance(data, (bytes, bytearray)):
                    try:
                        data = data.exportBytes()               # embedded .msg
                        if not fname.lower().endswith(".msg"):
                            fname += ".msg"
                    except Exception as exc:  # noqa: BLE001
                        self.error(doc, f"attachment {fname}: cannot extract ({exc})")
                        continue
                cid = (getattr(att, "contentId", None) or getattr(att, "cid", None) or "").strip().strip("<>").lower()
                if cid and body_html and f"cid:{cid}" in body_html.lower():
                    cid_map[cid] = (bytes(data), fname)
                else:
                    attachments.append((fname, bytes(data)))
        finally:
            m.close()
        self._finish_email(doc, headers, body_html, body_text, cid_map, attachments)

    # --- CSV / TSV -----------------------------------------------------------------------
    def _ingest_csv(self, doc: Doc) -> None:
        text = decode_text(doc.work_path.read_bytes())
        if doc.kind == "tsv":
            delim = "\t"
        else:
            try:
                delim = csv.Sniffer().sniff(text[:65536], delimiters=",;\t|").delimiter
            except csv.Error:
                delim = ","
        rows = list(csv.reader(io.StringIO(text), delimiter=delim))
        body = "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rows)
        doc.adi_kind, doc.route = "html", f"{doc.kind}->html(table, delimiter={delim!r})"
        doc.html_text = (f"<!DOCTYPE html><html><head><meta charset=\"utf-8\"><title>{html.escape(doc.name)}</title>"
                         f"</head><body><table>{body}</table></body></html>")

    # --- ZIP -----------------------------------------------------------------------------
    def _ingest_zip(self, doc: Doc) -> None:
        doc.route, doc.status = "zip:unpack", "container"
        root = self.work / "unpacked" / doc.doc_id
        with zipfile.ZipFile(doc.work_path) as z:
            for info in sorted(z.infolist(), key=lambda i: i.filename):
                if info.is_dir():
                    continue
                raw = info.filename.replace("\\", "/")
                norm = posixpath.normpath(raw)
                base = posixpath.basename(norm)
                if norm.startswith(("__MACOSX/",)) or base in (".DS_Store", "Thumbs.db"):
                    continue
                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    self.error(doc, f"symlink in zip rejected: {raw}")
                    continue
                if norm.startswith(("../", "/")) or norm == ".." or re.match(r"^[A-Za-z]:", norm):
                    self.error(doc, f"zip-slip path rejected: {raw}")
                    continue
                if info.flag_bits & 0x1:
                    self.error(doc, f"encrypted zip member skipped: {raw}")
                    continue
                if self.unpacked_bytes + info.file_size > self.s.max_unpacked_bytes:
                    self.error(doc, f"max_unpacked_bytes reached at {raw}; remaining members skipped")
                    break
                data = z.read(info)
                dst = root / norm
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)                       # siblings stay together for HTML <img src>
                self.add_file(dst, base, doc, norm, data=data, base_dir=dst.parent)

    # ===================================================================== #
    # 8. Image filters, dedupe, batched OCR
    # ===================================================================== #
    def classify_images(self) -> None:
        s = self.s
        hashed = [r for r in self.images if r.phash]
        known = [k.lower() for k in s.images_known_logos if re.fullmatch(r"[0-9a-fA-F]{16}", k)]
        for rec in self.images:
            if rec.status != "pending":
                continue
            if not s.images_keep_decorative:
                if rec.px and min(rec.px) < s.images_min_px:
                    rec.status, rec.reason = "too_small", f"shorter side {min(rec.px)}px < {s.images_min_px}px"
                    continue
                if rec.zone in ("layout_master", "background"):
                    rec.status, rec.reason = "decorative", f"slide {rec.zone.replace('_', '/')} image"
                    continue
                if rec.zone in CHROME_ZONES:
                    count = sum(1 for o in hashed if hamming(o.phash, rec.phash) <= s.images_phash_max_distance)
                    if count >= s.images_repeat_threshold:
                        rec.status, rec.reason = "decorative", f"{rec.zone} image repeated {count}x in the submission"
                        continue
                if any(hamming(rec.phash, k) <= s.images_phash_max_distance for k in known):
                    rec.status, rec.reason = "decorative", "matches images_known_logos"
                    continue
            rec.status = "ocr"
        first: dict[str, str] = {}           # exact dedupe on decoded pixels, submission-wide
        for rec in self.images:
            if rec.status != "ocr":
                continue
            if rec.sha256_pixels in first:
                rec.status, rec.duplicate_of = "duplicate", first[rec.sha256_pixels]
            else:
                first[rec.sha256_pixels] = rec.image_id

    def ocr_images(self) -> None:
        todo = [r for r in self.images if r.status == "ocr"]
        if not todo:
            return
        size = 1 if self.s.images_batch_mode == "single" else max(1, self.s.images_batch_size)
        batches = [todo[i:i + size] for i in range(0, len(todo), size)]

        def run(bi: int, batch: list[ImageRecord]) -> dict:
            material = f"images|{self.s.images_batch_mode}|" + "|".join(r.sha256_pixels for r in batch)
            if self.s.images_batch_mode == "single":
                im, _, _ = fit_for_adi(_pil().open(io.BytesIO(batch[0].png)), self.s)
                data = png_bytes(im)
            else:
                data = images_to_pdf([r.png for r in batch], self.s)
            resp = self.cadi.analyze(data, want_figures=False, material=material)
            return {"batch": bi, "mode": self.s.images_batch_mode, "image_ids": [r.image_id for r in batch],
                    "cached": resp.cached, "result_id": resp.result_id, "analyzeResult": resp.result}

        results: list[Optional[dict]] = [None] * len(batches)
        with concurrent.futures.ThreadPoolExecutor(max(1, self.s.adi_max_concurrency)) as ex:
            futs = {ex.submit(run, bi, b): bi for bi, b in enumerate(batches)}
            for fut in concurrent.futures.as_completed(futs):
                bi = futs[fut]
                try:
                    results[bi] = fut.result()
                except Exception as exc:  # noqa: BLE001
                    for r in batches[bi]:
                        r.status, r.reason = "unsupported", f"ADI image OCR failed: {exc}"
                    self.errors.append({"doc_id": None, "file": "images", "error": f"image batch {bi}: {exc}"})
        for bi, res in enumerate(results):
            if res is None:
                continue
            self.image_batches.append(res)
            result = res["analyzeResult"]
            pages = {p.get("pageNumber"): p for p in result.get("pages") or []}
            content = result.get("content") or ""
            for k, rec in enumerate(batches[bi], 1):
                page = pages.get(k) or {}
                spans = [(sp["offset"], sp["offset"] + sp["length"]) for sp in page.get("spans") or []]
                confs = [w.get("confidence") for w in page.get("words") or [] if w.get("confidence") is not None]
                rec.ocr = {"batch": bi, "page": k, "spans": spans, "chars": sum(e - s for s, e in spans),
                           "text": "".join(content[s:e] for s, e in spans),
                           "word_count": len(page.get("words") or []),
                           "min_conf": round(min(confs), 4) if confs else None,
                           "mean_conf": round(sum(confs) / len(confs), 4) if confs else None}

    # ===================================================================== #
    # 9. Markers in copies
    # ===================================================================== #
    def _placed(self, ins: Insertion) -> bool:
        if ins.kind != "image":
            return True
        rec = self.image_by_id[ins.ref_id]
        return rec.status in ("ocr", "duplicate")

    def choose_marker_prefix(self) -> None:
        corpus = []
        for d in self.docs.values():
            if d.pkg is not None:
                corpus.append(d.pkg.xml_text(("word/", "ppt/", "xl/")))
            if d.html_text:
                corpus.append(d.html_text)
        text = "\n".join(corpus)
        for prefix in self.s.marker_prefixes:
            if not re.search(rf"{re.escape(prefix)}\d{{4,}}X", text):
                self.marker_prefix = prefix
                return
        raise DocError("every marker prefix already occurs in the documents; add one to MARKER_PREFIXES")

    def marker_for(self, num: int) -> str:
        return f"{self.marker_prefix}{num:04d}X"

    def prepare_adi_inputs(self) -> None:
        self.choose_marker_prefix()
        for doc in self.docs.values():
            if doc.status == "error" or doc.adi_kind is None:
                continue
            try:
                for ins in doc.insertions:
                    if ins.target is not None and self._placed(ins) and doc.adi_kind in ("docx", "pptx", "html"):
                        ins.marker = self.marker_for(ins.num)
                        if ins.kind == "image":
                            self.image_by_id[ins.ref_id].marker = ins.marker
                markers = [i.marker for i in doc.insertions if i.marker]
                if doc.adi_kind == "docx":
                    self._mark_docx(doc)
                elif doc.adi_kind == "pptx":
                    self._mark_pptx(doc)
                if doc.adi_kind in ("docx", "pptx", "xlsx"):
                    doc.adi_bytes, notes = doc.pkg.save()
                    doc.notes += notes
                elif doc.adi_kind == "html":
                    text = doc.html_text or ""
                    for ins in sorted((i for i in doc.insertions if i.marker), key=lambda i: -i.target[1]):
                        _, a, b = ins.target
                        text = text[:a] + f"<span>{ins.marker}</span>" + text[b:]
                    doc.adi_bytes = text.encode("utf-8")
                if not doc.adi_material:
                    doc.adi_material = f"{doc.source_sha256}|{doc.route}|{','.join(markers)}"
                if doc.adi_bytes is not None and len(doc.adi_bytes) > self.s.adi_max_file_bytes and doc.adi_kind != "pdf":
                    raise DocError(f"{len(doc.adi_bytes)} bytes is over ADI's limit and cannot be split")
            except DocError as exc:
                doc.status, doc.error = "error", str(exc)
                self.error(doc, str(exc))

    def _mark_docx(self, doc: Doc) -> None:
        etree = _etree()
        last: dict[Any, Any] = {}
        for ins in doc.insertions:
            if not ins.marker:
                continue
            _, part, run, para = ins.target
            r = etree.Element(q("w", "r"))
            t = etree.SubElement(r, q("w", "t"))
            t.set(XML_SPACE, "preserve")
            t.text = f" {ins.marker} "
            if run is not None:
                last.get(run, run).addnext(r)
                last[run] = r
            elif para is not None:
                para.append(r)
            else:
                continue
            doc.pkg.modified.add(part)

    def _mark_pptx(self, doc: Doc) -> None:
        last: dict[Any, Any] = {}
        next_id: dict[str, int] = {}
        for ins in doc.insertions:
            if not ins.marker:
                continue
            _, part, shape = ins.target
            root = doc.pkg.tree(part)
            if part not in next_id:
                ids = [int(e.get("id")) for e in root.iter(q("p", "cNvPr")) if (e.get("id") or "").isdigit()]
                next_id[part] = max(ids, default=1) + 1
            box = ins.anchor.get("box") or {"x": 0, "y": 0, "cx": 914400, "cy": 914400}
            sp = xml_parse(_PPTX_MARKER_SHAPE.format(id=next_id[part], marker=ins.marker, **box).encode())
            next_id[part] += 1
            last.get(shape, shape).addnext(sp)
            last[shape] = sp
            doc.pkg.modified.add(part)

    # --- ADI on documents -------------------------------------------------------------
    def analyze_documents(self) -> None:
        todo = [d for d in self.docs.values() if d.status != "error" and d.adi_bytes is not None]

        def run(doc: Doc) -> None:
            t0 = time.perf_counter()
            want = self.s.vision_enabled and doc.adi_kind in ("pdf", "image")
            if doc.adi_kind == "pdf":
                doc.adi = self._analyze_pdf(doc, want)
            else:
                doc.adi = self.cadi.analyze(doc.adi_bytes, want_figures=want, material=doc.adi_material)
            if doc.page_count is None:
                doc.page_count = len(doc.adi.result.get("pages") or [])
            doc.timings["adi_s"] = round(time.perf_counter() - t0, 3)

        with concurrent.futures.ThreadPoolExecutor(max(1, self.s.adi_max_concurrency)) as ex:
            futs = {ex.submit(run, d): d for d in todo}
            for fut in concurrent.futures.as_completed(futs):
                doc = futs[fut]
                try:
                    fut.result()
                except Exception as exc:  # noqa: BLE001
                    code = getattr(getattr(exc, "error", None), "code", None)
                    msg = f"ADI failed{f' ({code})' if code else ''}: {exc}"
                    doc.status, doc.error = "error", msg
                    self.error(doc, msg)

    def _analyze_pdf(self, doc: Doc, want_figures: bool) -> ADIResponse:
        import pymupdf

        data = doc.adi_bytes
        n = doc.page_count or 0
        if len(data) <= self.s.adi_max_file_bytes and n <= self.s.adi_max_pages:
            return self.cadi.analyze(data, want_figures=want_figures, material=doc.adi_material)
        src = pymupdf.open(stream=data, filetype="pdf")
        ranges: list[tuple[int, int]] = []
        step = max(1, min(self.s.adi_split_pages, self.s.adi_max_pages))
        stack = [(a, min(a + step, n) - 1) for a in range(0, n, step)][::-1]
        chunks: list[tuple[int, int, bytes]] = []
        while stack:
            a, b = stack.pop()
            part = pymupdf.open()
            part.insert_pdf(src, from_page=a, to_page=b)
            blob = part.tobytes(garbage=3, deflate=True, no_new_id=True)
            part.close()
            if len(blob) > self.s.adi_max_file_bytes:
                if a == b:
                    raise DocError(f"page {a + 1} alone is over ADI's file size limit; cannot split further")
                mid = (a + b) // 2
                stack += [(mid + 1, b), (a, mid)]
                continue
            chunks.append((a, b, blob))
            ranges.append((a, b))
        src.close()
        parts = []
        cached = True
        for a, b, blob in chunks:
            r = self.cadi.analyze(blob, want_figures=want_figures, material=f"{doc.adi_material}|pages{a + 1}-{b + 1}")
            cached &= r.cached
            parts.append((r.result, a, r.result_id))
        doc.notes.append(f"split into {len(chunks)} ADI calls: " + ", ".join(f"{a + 1}-{b + 1}" for a, b in ranges))
        return ADIResponse(join_results(parts), None, cached)

    # ===================================================================== #
    # 10. Assembly: placement, figure blocks, offset map
    # ===================================================================== #
    def assemble(self) -> None:
        for doc in self.docs.values():
            try:
                if doc.adi is not None and doc.status != "error":
                    self._assemble_doc(doc)
                elif doc.status == "container":
                    self._assemble_container(doc)
            except Exception as exc:  # noqa: BLE001
                log.exception("assembly failed: %s", doc.path_in_submission)
                doc.status, doc.error = "error", f"assembly failed: {exc}"
                self.error(doc, doc.error)

    def _front_matter(self, doc: Doc) -> str:
        res = doc.adi.result if doc.adi else {}
        lines = ["---",
                 f"source_file: {json.dumps(doc.name, ensure_ascii=False)}",
                 f"source_path: {json.dumps(doc.path_in_submission, ensure_ascii=False)}",
                 f"doc_id: {doc.doc_id}",
                 f"type: {doc.kind}",
                 f"route: {json.dumps(doc.route)}",
                 f"markdown_style: {self.s.markdown_style}",
                 f"page_count: {doc.page_count if doc.page_count is not None else 'null'}"]
        if doc.adi:
            lines += [f"adi_model: {res.get('modelId') or self.s.adi_model_id}",
                      f"adi_api_version: {res.get('apiVersion') or self.s.adi_api_version}",
                      f"adi_features: {json.dumps(['ocrHighResolution'] if self.s.adi_ocr_high_resolution else [])}"]
        lines.append(f"scanned_pages: {json.dumps(doc.scanned_pages)}")
        if doc.parent:
            lines.append(f"parent_doc: {doc.parent}")
        lines.append("---")
        return "\n".join(lines) + "\n\n"

    def _anchor_label(self, anchor: dict) -> str:
        k = anchor.get("kind")
        if k == "docx_paragraph":
            part = anchor.get("part")
            prefix = "" if part == "body" else f"{posixpath.splitext(posixpath.basename(anchor.get('part_name', '')))[0]}:"
            return f"{prefix}p{anchor.get('paragraph_index')}"
        if k == "pptx_slide":
            return f"slide{anchor.get('slide')}"
        if k == "pptx_layout":
            return posixpath.basename(anchor.get("part", ""))
        if k == "xlsx_cell":
            return anchor.get("ref", "")
        if k == "html_img":
            return f"img{anchor.get('element_index')}"
        if k == "email_cid":
            return f"cid:{anchor.get('content_id')}"
        if k == "pdf_attachment":
            return f"attachment:{anchor.get('name')}"
        return k or ""

    def _block(self, b: "MarkdownBuilder", ins: Insertion) -> None:
        """Append one figure block (image, duplicate reference or embedded-document reference)."""
        label = self._anchor_label(ins.anchor)
        if ins.kind == "embedded_doc":
            child = self.docs.get(ins.child_doc) if ins.child_doc else None
            attrs = f'data-embedded-doc="{esc_attr(child.out_name + ".md") if child else ""}" ' \
                    f'data-doc-id="{esc_attr(ins.child_doc or "")}" data-source="{esc_attr(ins.container_path or "")}" ' \
                    f'data-anchor="{esc_attr(label)}"'
            b.meta(f"<figure {attrs}></figure>")
            return
        rec = self.image_by_id[ins.ref_id]
        if rec.status == "duplicate":
            b.meta(f'<figure data-image-id="{rec.image_id}" data-duplicate-of="{rec.duplicate_of}" '
                   f'data-anchor="{esc_attr(label)}"></figure>')
            return
        ocr = rec.ocr or {}
        conf = f' data-min-conf="{ocr["min_conf"]:.2f}"' if ocr.get("min_conf") is not None else ""
        b.meta(f'<figure data-image-id="{rec.image_id}" data-source="{esc_attr(rec.container_path)}" '
               f'data-anchor="{esc_attr(label)}" data-ocr="adi"{conf}>\n')
        batch = ocr.get("batch")
        content = self._batch_content(batch) if batch is not None else ""
        for s_, e_ in ocr.get("spans") or []:
            b.add(content[s_:e_], f"adi_image:{rec.image_id}", s_, e_)
        if rec.vision and rec.vision.get("markdown"):
            b.meta("\n")
            vm = rec.vision["markdown"]
            b.add(vm, f"vision:{rec.image_id}", 0, len(vm))
        b.meta("\n</figure>")

    def _batch_content(self, bi: int) -> str:
        for res in self.image_batches:
            if res["batch"] == bi:
                return res["analyzeResult"].get("content") or ""
        return ""

    def _assemble_doc(self, doc: Doc) -> None:
        res = doc.adi.result
        content = res.get("content") or ""
        mre = re.compile(rf"{re.escape(self.marker_prefix)}\d{{4,}}X") if self.marker_prefix else None
        occurrences: dict[str, list[int]] = {}
        if mre:
            for m in mre.finditer(content):
                occurrences.setdefault(m.group(0), []).append(m.start())
        edits: list[tuple[int, tuple, Insertion, str]] = []   # (position in ADI content, sort key, insertion, method)
        removals: list[tuple[int, int]] = []
        unplaced: list[Insertion] = []
        pending = [i for i in doc.insertions if self._placed(i)]
        page_ends = _page_ends(res)

        for order, ins in enumerate(pending):
            if ins.kind == "vision_pdf":                        # inside ADI's own <figure>
                edits.append((ins.target, (0, 0, order), ins, "vision"))
                continue
            method, pos = None, None
            hits = occurrences.get(ins.marker or "", [])
            for h in hits:
                removals.append(_marker_range(content, h, len(ins.marker)))
            if ins.marker and len(hits) == 1:
                pos, method = _marker_target(content, hits[0], len(ins.marker)), "marker"
            elif doc.adi_kind == "docx" and ins.anchor.get("kind") == "docx_paragraph":
                pos = self._text_match(res, ins)
                method = "text_match" if pos is not None else None
            if pos is None and doc.adi_kind == "pptx" and ins.anchor.get("kind") == "pptx_slide":
                pos = page_ends.get(ins.anchor["slide"])
                method = "page_end" if pos is not None else None
            if pos is None and doc.adi_kind == "xlsx" and ins.anchor.get("kind") == "xlsx_cell":
                page = self._sheet_page(doc, ins.anchor["sheet_index"], len(res.get("pages") or []))
                pos = page_ends.get(page) if page else None
                method = "page_end" if pos is not None else None
            if pos is None:
                unplaced.append(ins)
                continue
            sort_key = (ins.anchor.get("row", 0), ins.anchor.get("col", 0), order) if method == "page_end" and \
                doc.adi_kind == "xlsx" else (0, 0, order)
            edits.append((pos, sort_key, ins, method))

        # stray markers (should not happen): removed so none survive
        known = {i.marker for i in pending if i.marker}
        for mk, hits in occurrences.items():
            if mk not in known:
                for h in hits:
                    removals.append(_marker_range(content, h, len(mk)))

        b = MarkdownBuilder()
        b.meta(self._front_matter(doc))
        events: list[tuple[int, int, Any]] = [(s_, 1, ("remove", e_)) for s_, e_ in sorted(set(removals))]
        events += [(pos, 0, ("insert", key, ins, method)) for pos, key, ins, method in edits]
        events.sort(key=lambda e: (e[0], e[1], e[2][1] if e[2][0] == "insert" else (0, 0, 0)))
        cur = 0
        placements = []
        for pos, _, ev in events:
            if pos > cur:
                b.add(content[cur:pos], "adi_doc", cur, pos)
                cur = pos
            if ev[0] == "remove":
                cur = max(cur, ev[1])
                continue
            _, _, ins, method = ev
            if ins.kind == "vision_pdf":
                vm = ins.context["vision"]["markdown"]
                b.meta("\n")
                b.add(vm, f"vision:{ins.ref_id}", 0, len(vm))
                b.meta("\n")
                continue
            b.meta("\n\n")
            start = b.length
            self._block(b, ins)
            placements.append(self._placement(doc, ins, method, start, b.length))
            b.meta("\n\n")
        if cur < len(content):
            b.add(content[cur:], "adi_doc", cur, len(content))

        if unplaced:
            images = [i for i in unplaced if i.kind == "image"]
            embeds = [i for i in unplaced if i.kind == "embedded_doc"]
            for title, group in (("Unplaced images", images), ("Embedded documents", embeds)):
                if not group:
                    continue
                b.meta(f"\n\n## {title}\n")
                for ins in group:
                    b.meta(f"\n<!-- anchor: {json.dumps(ins.anchor, ensure_ascii=False, default=str)} -->\n")
                    start = b.length
                    self._block(b, ins)
                    placements.append(self._placement(doc, ins, "unplaced", start, b.length))
                    b.meta("\n")
        md = b.text()
        if mre and mre.search(md):
            doc.notes.append("ERROR: marker text left in the final Markdown")
            self.error(doc, "marker text left in the final Markdown")
        self._finalize(doc, md, b.map, placements)

    def _finalize(self, doc: Doc, md: str, omap: list[list], placements: list[dict]) -> None:
        """Every document type ends here: optional clean-up to plain Markdown, then the citation index."""
        if self.s.markdown_style == "clean":
            doc.raw_markdown = md
            body_start = len(self._front_matter(doc))
            md, omap, placements = to_clean_markdown(md, omap, placements, body_start, self.s)
            for p in placements:
                if p["kind"] == "image" and self.image_by_id[p["ref_id"]].placement:
                    self.image_by_id[p["ref_id"]].placement.update(final_start=p["final_start"],
                                                                   final_end=p["final_end"])
            left = re.search(r"<(/?[A-Za-z][\w-]*)[^<>]*>", md[body_start:])
            if left:
                doc.notes.append(f"HTML-like text left in clean Markdown: {left.group(0)[:60]!r}")
        doc.markdown = md
        doc.index = CitationIndex.build(self, doc, omap, placements)

    def _placement(self, doc: Doc, ins: Insertion, method: str, start: int, end: int) -> dict:
        p = {"ref_id": ins.ref_id, "kind": ins.kind, "method": method, "doc_id": doc.doc_id,
             "final_start": start, "final_end": end, "anchor": ins.anchor}
        if ins.kind == "image":
            self.image_by_id[ins.ref_id].placement = {k: p[k] for k in ("doc_id", "method", "final_start", "final_end")}
        return p

    def _sheet_page(self, doc: Doc, sheet_index: int, n_pages: int) -> Optional[int]:
        if n_pages == len(doc.sheets):
            return sheet_index + 1
        visible = [s_["index"] for s_ in doc.sheets if s_["state"] == "visible"]
        if n_pages == len(visible) and sheet_index in visible:
            return visible.index(sheet_index) + 1
        return None

    def _text_match(self, res: dict, ins: Insertion) -> Optional[int]:
        paras = res.get("paragraphs") or []
        if not paras:
            return None
        normed = [_norm_text(p.get("content", ""), self.marker_prefix) for p in paras]
        ctx = ins.context

        def best(target: str) -> Optional[int]:
            t = _norm_text(target, self.marker_prefix)
            if not t:
                return None
            scores = [difflib.SequenceMatcher(None, t, n, autojunk=False).ratio() if n else 0.0 for n in normed]
            i = max(range(len(scores)), key=lambda k: scores[k])
            return i if scores[i] >= self.s.text_match_min_ratio else None

        for key, after in (("text", True), ("prev", True), ("next", False)):
            i = best(ctx.get(key, ""))
            if i is not None:
                spans = paras[i].get("spans") or []
                if not spans:
                    continue
                return spans[-1]["offset"] + spans[-1]["length"] if after else spans[0]["offset"]
        return None

    def _assemble_container(self, doc: Doc) -> None:
        b = MarkdownBuilder()
        b.meta(self._front_matter(doc))
        b.meta(f"# {doc.name}\n\nContainer with {len(doc.children)} file(s):\n\n")
        for cid in doc.children:
            child = self.docs[cid]
            target = f"{child.out_name}.md" if child.status != "error" else "-"
            b.meta(f'<figure data-embedded-doc="{esc_attr(target)}" data-doc-id="{cid}" '
                   f'data-source="{esc_attr(child.container_path or "")}"></figure>\n')
        self._finalize(doc, b.text(), b.map, [])

    # ===================================================================== #
    # 12. Vision (optional)
    # ===================================================================== #
    def vision_pass(self) -> None:
        if not self.s.vision_enabled:
            return
        jobs: list[dict] = []
        for rec in self.images:
            if rec.status != "ocr" or not rec.png:
                continue
            if (rec.ocr or {}).get("word_count", 0) >= self.s.vision_min_ocr_words_for_text_image:
                rec.vision = {"skipped": "text image (ADI OCR word count over threshold)"}
                continue
            jobs.append({"kind": "image", "rec": rec, "png": rec.png, "ocr": (rec.ocr or {}).get("text", ""),
                         "caption": rec.context.get("alt", ""), "around": rec.context.get("text", "")
                         or rec.context.get("prev", "")})
        for doc in self.docs.values():
            if doc.adi is None or doc.adi_kind not in ("pdf", "image"):
                continue
            res = doc.adi.result
            content = res.get("content") or ""
            for fig in res.get("figures") or []:
                spans = fig.get("spans") or []
                if not spans:
                    continue
                a, z = spans[0]["offset"], spans[-1]["offset"] + spans[-1]["length"]
                words = [w for p in res.get("pages") or [] for w in p.get("words") or []
                         if a <= w["span"]["offset"] < z]
                if len(words) >= self.s.vision_min_ocr_words_for_text_image:
                    continue
                png = self._figure_crop(doc, fig)
                if not png:
                    continue
                jobs.append({"kind": "figure", "doc": doc, "fig": fig, "png": png, "ocr": content[a:z],
                             "caption": (fig.get("caption") or {}).get("content", ""),
                             "around": _paragraph_before(res, a)})
        if not jobs:
            return
        model = self.vision_model or build_vision_model(self.s)
        with concurrent.futures.ThreadPoolExecutor(max(1, self.s.vision_max_concurrency)) as ex:
            outs = list(ex.map(lambda j: self._vision_one(model, j), jobs))
        for job, out in zip(jobs, outs):
            if out is None:
                continue
            if job["kind"] == "image":
                job["rec"].vision = out
            else:
                job["doc"].vision_figures[job["fig"]["id"]] = out

    def _figure_crop(self, doc: Doc, fig: dict) -> Optional[bytes]:
        rid = fig.get("_resultId") or doc.adi.result_id
        fid = fig.get("_originalId") or fig.get("id")
        if rid and fid and not doc.adi.cached:
            data = self.cadi.get_figure(rid, fid, doc.adi_material)
            if data:
                return data
        regions = fig.get("boundingRegions") or []
        if not regions:
            return None
        reg = regions[0]
        poly = reg.get("polygon") or []
        xs, ys = poly[0::2], poly[1::2]
        if not xs:
            return None
        page = next((p for p in doc.adi.result.get("pages") or [] if p.get("pageNumber") == reg["pageNumber"]), {})
        try:
            if doc.adi_kind == "pdf":
                import pymupdf

                k = 72.0 if page.get("unit") == "inch" else 1.0
                pdf = pymupdf.open(stream=doc.adi_bytes, filetype="pdf")
                rect = pymupdf.Rect(min(xs) * k, min(ys) * k, max(xs) * k, max(ys) * k)
                pix = pdf[reg["pageNumber"] - 1].get_pixmap(clip=rect, dpi=300)
                data = pix.tobytes("png")
                pdf.close()
                return data
            im = _pil().open(io.BytesIO(doc.adi_bytes))
            im.seek(reg["pageNumber"] - 1)
            return png_bytes(to_rgb(im).crop((int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1)))
        except Exception as exc:  # noqa: BLE001
            log.debug("local figure crop failed: %s", exc)
            return None

    def _vision_one(self, model: Any, job: dict) -> Optional[dict]:
        png = job["png"]
        key = sha256_text(json.dumps({"img": sha256_bytes(png), "model": self.s.vision_model, "ocr": job["ocr"],
                                      "prompt": VISION_PROMPT_VERSION, "detail": self.s.vision_detail}))
        path = Path(os.path.expanduser(self.s.cache_dir)) / "vision" / f"{key}.json"
        if self.s.cache_enabled and path.exists():
            raw = json.loads(path.read_text(encoding="utf-8"))
            with self.stats.lock:
                self.stats.vision_cache_hits += 1
        else:
            try:
                raw = call_vision(model, png, job["ocr"], job["caption"], job["around"], self.s)
            except Exception as exc:  # noqa: BLE001
                self.errors.append({"doc_id": None, "file": "vision", "error": f"vision call failed: {exc}"})
                return None
            with self.stats.lock:
                self.stats.vision_calls += 1
            if self.s.cache_enabled:
                write_json(path, raw)
        return finish_vision(raw, job["ocr"], self.s)

    # ===================================================================== #
    # pipeline
    # ===================================================================== #
    def run(self, path: Path) -> None:
        def timed(name: str, fn: Callable[[], None]) -> None:
            t0 = time.perf_counter()
            fn()
            self.timings[name] = round(time.perf_counter() - t0, 3)

        timed("ingest", lambda: self.add_file(path, path.name, base_dir=path.parent.resolve()))
        timed("classify_images", self.classify_images)
        timed("prepare_adi_inputs", self.prepare_adi_inputs)
        timed("adi_documents", self.analyze_documents)
        timed("adi_images", self.ocr_images)
        timed("vision", self.vision_pass)
        timed("vision_in_pdf_figures", self._insert_pdf_vision)
        timed("assemble", self.assemble)

    def _insert_pdf_vision(self) -> None:
        """Vision output for PDF/image figures goes inside ADI's own <figure> (before </figure>)."""
        for doc in self.docs.values():
            if doc.adi is None or not doc.vision_figures:
                continue
            res = doc.adi.result
            content = res.get("content") or ""
            for fig in res.get("figures") or []:
                out = doc.vision_figures.get(fig.get("id"))
                if not out or not out.get("markdown"):
                    continue
                spans = fig.get("spans") or []
                a, z = spans[0]["offset"], spans[-1]["offset"] + spans[-1]["length"]
                close = content.rfind("</figure>", a, z + len("</figure>"))
                pos = close if close >= 0 else z
                doc.insertions.append(Insertion("vision_pdf", fig["id"], 0, {"kind": "adi_figure", "figure_id": fig["id"]},
                                                target=pos, context={"vision": out}))

    def manifest(self) -> dict:
        def tree(doc_id: str) -> dict:
            d = self.docs[doc_id]
            return {"doc_id": d.doc_id, "name": d.name, "type": d.kind, "status": d.status,
                    "children": [tree(c) for c in d.children]}

        return {
            "tool": "adi_doc2md", "version": TOOL_VERSION, "root": self.root,
            "tree": tree(self.root) if self.root else None,
            "documents": [d.manifest() for d in self.docs.values()],
            "images": [r.to_json() for r in self.images],
            "image_batches": [{k: v for k, v in b.items() if k != "analyzeResult"} for b in self.image_batches],
            "native_charts": self.charts, "errors": self.errors,
            "adi": {"model": self.s.adi_model_id, "api_version": self.s.adi_api_version, **self.stats.as_dict()},
            "vision": {"enabled": self.s.vision_enabled, "scope": self.s.vision_scope, "model": self.s.vision_model
                       if self.s.vision_enabled else None},
            "marker_prefix": self.marker_prefix, "timings": self.timings, "settings": self.s.public(),
        }

    def cleanup(self) -> None:
        for d in self.docs.values():
            if d.pkg is not None:
                d.pkg.close()
        if not self.s.keep_work_dir and not self.s.work_dir:
            shutil.rmtree(self.work, ignore_errors=True)


_PPTX_MARKER_SHAPE = (
    '<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
    '<p:nvSpPr><p:cNvPr id="{id}" name="{marker}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
    '<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
    '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
    '<p:txBody><a:bodyPr wrap="none"/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US"/>'
    '<a:t>{marker}</a:t></a:r></a:p></p:txBody></p:sp>')


def _shape_box(shape) -> Optional[dict]:
    if shape is None:
        return None
    for xfrm in shape.iter(q("a", "xfrm"), q("p", "xfrm")):
        off, ext = xfrm.find(q("a", "off")), xfrm.find(q("a", "ext"))
        if off is not None and ext is not None:
            return {"x": int(off.get("x", 0)), "y": int(off.get("y", 0)),
                    "cx": int(ext.get("cx", 0)), "cy": int(ext.get("cy", 0))}
    return None


def _page_ends(res: dict) -> dict[int, int]:
    out = {}
    for p in res.get("pages") or []:
        spans = p.get("spans") or []
        if spans:
            out[p["pageNumber"]] = max(sp["offset"] + sp["length"] for sp in spans)
    return out


def _marker_range(content: str, start: int, length: int) -> tuple[int, int]:
    """The marker plus the single spaces our marker run added around it."""
    a, z = start, start + length
    if a > 0 and content[a - 1] == " ":
        a -= 1
    if z < len(content) and content[z] == " ":
        z += 1
    return a, z


def _marker_target(content: str, start: int, length: int) -> int:
    """Where the block goes for a marker found at `start`: in place, after an HTML comment,
    or after a table (a block inside a table row would break the table)."""
    cs = content.rfind("<!--", 0, start)
    if cs >= 0 and content.rfind("-->", cs, start) < 0:
        ce = content.find("-->", start)
        if ce >= 0:
            return ce + 3
    depth = 0
    for m in re.finditer(r"<(/?)table\b[^>]*>", content[:start], re.I):
        depth += -1 if m.group(1) else 1
    if depth > 0:                                        # inside an HTML table: block goes after it
        for m in re.finditer(r"<(/?)table\b[^>]*>", content[start:], re.I):
            depth += -1 if m.group(1) else 1
            if depth == 0:
                return start + m.end()
        return len(content)
    ls = content.rfind("\n", 0, start) + 1
    if content[ls:start].lstrip().startswith("|"):
        pos = content.find("\n", start)
        while pos >= 0 and content[pos + 1:].lstrip(" ").startswith("|"):
            pos = content.find("\n", pos + 1)
        return len(content) if pos < 0 else pos + 1
    a, _ = _marker_range(content, start, length)
    return a


def _norm_text(text: str, prefix: str) -> str:
    if prefix:
        text = re.sub(rf"{re.escape(prefix)}\d{{4,}}X", " ", text)
    return " ".join(re.sub(r"[^\w]+", " ", text.lower()).split())


def _paragraph_before(res: dict, offset: int) -> str:
    best = ""
    for p in res.get("paragraphs") or []:
        spans = p.get("spans") or []
        if spans and spans[-1]["offset"] + spans[-1]["length"] <= offset and p.get("role") not in ("pageHeader", "pageFooter", "pageNumber"):
            best = p.get("content", "")
    return best


class MarkdownBuilder:
    """Builds the final Markdown and its offset map: (final_start, final_end, origin, origin_start, origin_end)."""

    def __init__(self):
        self.parts: list[str] = []
        self.map: list[list] = []
        self.length = 0

    def add(self, text: str, origin: str, ostart: Optional[int], oend: Optional[int]) -> None:
        if not text:
            return
        start = self.length
        self.parts.append(text)
        self.length += len(text)
        last = self.map[-1] if self.map else None
        if last and last[2] == origin and last[1] == start and (
                origin == "inserted_meta" or (last[4] is not None and last[4] == ostart)):
            last[1] = self.length
            last[4] = oend
        else:
            self.map.append([start, self.length, origin, ostart, oend])

    def meta(self, text: str) -> None:
        self.add(text, "inserted_meta", None, None)

    def text(self) -> str:
        return "".join(self.parts)




# --- clean Markdown (no HTML) -----------------------------------------------------
# ADI's Markdown uses HTML for tables, figures and page furniture. With MARKDOWN_STYLE=clean the
# final Markdown is re-rendered without any HTML. Every output character is tracked back to the
# ADI-style Markdown it came from (piece kinds: copy = exact, derived = same meaning, gen = label),
# and the offset map is re-composed, so locate() keeps returning the source words.
_CLEAN_TOKEN = re.compile(
    r"<!--.*?-->|</?[A-Za-z][\w:-]*(?:\s[^<>]*)?/?>|&(?:amp|lt|gt|quot|apos|nbsp|#\d+|#x[0-9a-fA-F]+);"
    r"|☒|☐|:selected:|:unselected:", re.S)
_CHECKS = {"☒": "[x]", ":selected:": "[x]", "☐": "[ ]", ":unselected:": "[ ]"}
_HTML_TAGS = {   # only these are treated as tags; any other <...> is document text (e.g. <Insured Name>)
    "a", "b", "body", "br", "caption", "code", "col", "colgroup", "div", "em", "figcaption", "figure", "font",
    "h1", "h2", "h3", "h4", "h5", "h6", "head", "hr", "html", "i", "img", "li", "mark", "ol", "p", "pre", "s",
    "section", "small", "span", "strike", "strong", "sub", "sup", "table", "tbody", "td", "tfoot", "th",
    "thead", "tr", "u", "ul"}


class _CleanWriter:
    def __init__(self):
        self.parts: list[str] = []
        self.pieces: list[list] = []     # [out_start, out_end, kind, raw_start, raw_end]
        self.n = 0

    def _put(self, text: str, kind: str, a: int, b: int) -> None:
        if text:
            self.pieces.append([self.n, self.n + len(text), kind, a, b])
            self.parts.append(text)
            self.n += len(text)

    def copy(self, raw: str, a: int, b: int) -> None:
        self._put(raw[a:b], "copy", a, b)

    def derived(self, text: str, a: int, b: int) -> None:
        self._put(text, "derived", a, b)

    def gen(self, text: str, at: int) -> None:
        self._put(text, "gen", at, at)

    def text(self) -> str:
        return "".join(self.parts)


def _attrs(tag: str) -> dict[str, str]:
    return {k.lower(): html.unescape(v) for k, v in re.findall(r'([\w-]+)\s*=\s*"([^"]*)"', tag)}


def _plain(fragment: str) -> str:
    """Text of an HTML fragment on one line (table cells, captions)."""
    s = re.sub(r"<br\s*/?>", " ", fragment, flags=re.I)
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s).replace("\xa0", " ")
    for k, v in _CHECKS.items():
        s = s.replace(k, v)
    return " ".join(s.split())


def _match_close(raw: str, start: int, end: int, tag: str) -> int:
    depth = 0
    for m in re.finditer(rf"<(/?){tag}\b[^>]*>", raw[start:end], re.I):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end()
    return end


def _clean_range(raw: str, a: int, b: int, w: _CleanWriter, s: Settings, in_block: bool) -> None:
    pos = a
    while pos < b:
        m = _CLEAN_TOKEN.search(raw, pos, b)
        if not m:
            w.copy(raw, pos, b)
            return
        if m.start() > pos:
            w.copy(raw, pos, m.start())
        tok, low, ts = m.group(0), m.group(0).lower(), m.start()
        pos = m.end()
        name = re.match(r"</?([A-Za-z][\w:-]*)", tok)
        if name and name.group(1).lower() not in _HTML_TAGS:
            w.copy(raw, ts, m.end())                      # not HTML: keep as text
            continue
        if tok.startswith("<!--"):
            _clean_comment(raw, m, w, s)
        elif low.startswith("<table"):
            end = _match_close(raw, ts, b, "table")
            _clean_table(raw, ts, end, w)
            pos = end
        elif low.startswith("<figure"):
            end = _match_close(raw, ts, b, "figure")
            _clean_figure(raw, m, end, w, s, in_block)
            pos = end
        elif low.startswith("<figcaption"):
            close = raw.find("</figcaption>", m.end(), b)
            close = b if close < 0 else close
            at = _attrs(tok)
            if at.get("data-origin") == "vision":
                w.gen(f"\n\n*Vision reading ({at.get('data-model', 'model')}): ", ts)
                _clean_range(raw, m.end(), close, w, s, True)
                w.gen("*\n", close)
            else:
                w.gen("\n\n**Caption:** ", ts)
                _clean_range(raw, m.end(), close, w, s, True)
                w.gen("\n\n", close)
            pos = min(b, close + len("</figcaption>"))
        elif re.match(r"<br\b", low):
            w.gen("\n", ts)
        elif tok in _CHECKS:
            w.derived(_CHECKS[tok], ts, m.end())
        elif tok.startswith("&"):
            w.derived(html.unescape(tok).replace("\xa0", " "), ts, m.end())
        elif re.match(r"</?(p|div|li|ul|ol|h\d)\b", low):
            w.gen("\n", ts)                               # block tags: keep the line break, drop the tag
        # any other tag: dropped, its text is kept


def _clean_comment(raw: str, m: re.Match, w: _CleanWriter, s: Settings) -> None:
    tok, ts = m.group(0), m.start()
    body = tok[4:-3].strip()
    if body == "PageBreak":
        w.gen("\n\n---\n\n", ts)
        return
    hm = re.match(r'Page(Header|Footer)\s*=\s*"', body)
    if hm and s.markdown_page_headers_footers:
        vs = ts + tok.index('"') + 1
        ve = ts + tok.rindex('"')
        w.gen(f"\n\n*Page {hm.group(1).lower()}: ", ts)
        w.derived(_plain(raw[vs:ve]), vs, ve)
        w.gen("*\n\n", m.end())
        return
    if body.startswith("anchor:"):
        try:
            anchor = json.loads(body[len("anchor:"):].strip())
            desc = ", ".join(f"{k}={v}" for k, v in anchor.items() if v not in (None, "", []))
        except ValueError:
            desc = body[len("anchor:"):].strip()
        w.gen(f"\n*Original position: {desc}*\n", ts)
    # PageNumber and any other comment: dropped


def _clean_table(raw: str, a: int, z: int, w: _CleanWriter) -> None:
    inner = raw[a:z]
    rows: list[list[tuple]] = []
    for tr in re.finditer(r"<tr\b[^>]*>(.*?)</tr\s*>", inner, re.S | re.I):
        cells = []
        for c in re.finditer(r"<(td|th)\b([^>]*)>(.*?)</\1\s*>", tr.group(1), re.S | re.I):
            ca, cb = a + tr.start(1) + c.start(3), a + tr.start(1) + c.end(3)
            rs = re.search(r'rowspan\s*=\s*"?(\d+)', c.group(2), re.I)
            cs = re.search(r'colspan\s*=\s*"?(\d+)', c.group(2), re.I)
            cells.append((_plain(c.group(3)).replace("|", "\\|"), ca, cb,
                          max(1, int(rs.group(1))) if rs else 1, max(1, int(cs.group(1))) if cs else 1))
        rows.append(cells)
    if not any(rows):
        return
    grid: dict[tuple[int, int], tuple] = {}
    for r, cells in enumerate(rows):
        col = 0
        for cell in cells:
            while (r, col) in grid:
                col += 1
            for dr in range(cell[3]):
                for dc in range(cell[4]):
                    if r + dr < len(rows):
                        grid[(r + dr, col + dc)] = cell          # merged cells: value repeated
            col += cell[4]
    ncols = max(c for _, c in grid) + 1
    w.gen("\n\n", a)
    cap = re.search(r"<caption\b[^>]*>(.*?)</caption\s*>", inner, re.S | re.I)
    if cap and _plain(cap.group(1)):
        w.gen("**Table:** ", a)
        w.derived(_plain(cap.group(1)), a + cap.start(1), a + cap.end(1))
        w.gen("\n\n", a)
    for r in range(len(rows)):
        w.gen("|", a)
        for c in range(ncols):
            cell = grid.get((r, c))
            w.gen(" ", a)
            if cell and cell[0]:
                w.derived(cell[0], cell[1], cell[2])
            w.gen(" |", a)
        w.gen("\n", a)
        if r == 0:
            w.gen("|" + "---|" * ncols + "\n", a)
    w.gen("\n", z)


def _clean_figure(raw: str, m: re.Match, end: int, w: _CleanWriter, s: Settings, in_block: bool) -> None:
    at, ts = _attrs(m.group(0)), m.start()
    inner_a = m.end()
    close = raw.rfind("</figure>", inner_a, end)
    inner_b = close if close >= 0 else end
    anchor = f" | anchor: {at['data-anchor']}" if at.get("data-anchor") else ""
    if "data-embedded-doc" in at:
        doc = at["data-embedded-doc"] or "(not converted)"
        src = f" | source: {at['data-source']}" if at.get("data-source") else ""
        w.gen(f"\n\n**[Embedded document: {doc}{src}{anchor}]**\n\n", ts)
        return
    if "data-duplicate-of" in at:
        w.gen(f"\n\n**[Image {at.get('data-image-id')}: same image as {at['data-duplicate-of']}{anchor}]**\n\n", ts)
        return
    if "data-image-id" in at:
        iid = at["data-image-id"]
        head = [f"Image {iid}"] + ([f"source: {at['data-source']}"] if at.get("data-source") else [])
        head += [anchor[3:]] if anchor else []
        head += [f"OCR min confidence: {at['data-min-conf']}"] if at.get("data-min-conf") else []
        w.gen("\n\n**[" + " | ".join(head) + "]**\n\n", ts)
        _clean_range(raw, inner_a, inner_b, w, s, True)
        w.gen(f"\n\n**[End of image {iid}]**\n\n", end)
        return
    if in_block:                       # ADI <figure> inside an image's OCR: unwrap
        _clean_range(raw, inner_a, inner_b, w, s, True)
        return
    w.gen("\n\n**[Figure]**\n\n", ts)
    _clean_range(raw, inner_a, inner_b, w, s, True)
    w.gen("\n\n**[End of figure]**\n\n", end)


def _squeeze(w: _CleanWriter) -> tuple[str, list[list]]:
    """Collapse runs of blank lines to one blank line and drop leading blank lines of the body."""
    text = w.text()
    dels = [(m.start() + 1, m.end() - 1) for m in re.finditer(r"\n(?:[ \t]*\n){2,}", text)]
    out_parts, pieces, n, di = [], [], 0, 0
    for os_, oe, kind, a, b in w.pieces:
        kept: list[tuple[int, int]] = []
        cur = os_
        while di < len(dels) and dels[di][1] <= os_:
            di += 1
        j = di
        while j < len(dels) and dels[j][0] < oe:
            ds, de = max(dels[j][0], os_), min(dels[j][1], oe)
            if ds > cur:
                kept.append((cur, ds))
            cur = max(cur, de)
            j += 1
        if cur < oe:
            kept.append((cur, oe))
        if kind == "copy":
            for ks, ke in kept:
                seg = text[ks:ke]
                pieces.append([n, n + len(seg), kind, a + (ks - os_), a + (ke - os_)])
                out_parts.append(seg)
                n += len(seg)
        else:
            seg = "".join(text[ks:ke] for ks, ke in kept)
            if seg:
                pieces.append([n, n + len(seg), kind, a, b])
                out_parts.append(seg)
                n += len(seg)
    return "".join(out_parts), pieces


def to_clean_markdown(raw: str, raw_map: list[list], placements: list[dict], body_start: int,
                      s: Settings) -> tuple[str, list[list], list[dict]]:
    """ADI-style Markdown (with HTML) -> plain Markdown, plus the re-composed offset map and placements."""
    w = _CleanWriter()
    w.copy(raw, 0, body_start)                         # front matter, verbatim
    _clean_range(raw, body_start, len(raw), w, s, False)
    text, pieces = _squeeze(w)
    text = text.rstrip("\n") + "\n"
    starts = [seg[0] for seg in raw_map]
    new_map: list[list] = []

    def add(fs: int, fe: int, origin: str, os_: Optional[int], oe: Optional[int]) -> None:
        fe = min(fe, len(text))
        if fe <= fs:
            return
        last = new_map[-1] if new_map else None
        if last and last[2] == origin and last[1] == fs and (
                origin == "inserted_meta" or (last[4] is not None and last[4] == os_)):
            last[1], last[4] = fe, oe
        else:
            new_map.append([fs, fe, origin, os_, oe])

    def overlapping(x0: int, x1: int):
        i = max(0, bisect.bisect_right(starts, x0) - 1)
        while i < len(raw_map) and raw_map[i][0] < max(x1, x0 + 1):
            seg = raw_map[i]
            i += 1
            if seg[1] > x0:
                yield seg

    def origin_at(seg: list, x: int) -> Optional[int]:
        return seg[3] + (x - seg[0]) if seg[3] is not None else None

    for os_, oe, kind, a, b in pieces:
        if kind == "gen":
            add(os_, oe, "inserted_meta", None, None)
        elif kind == "copy":
            for seg in overlapping(a, b):
                x0, x1 = max(a, seg[0]), min(b, seg[1])
                add(os_ + (x0 - a), os_ + (x1 - a), seg[2], origin_at(seg, x0), origin_at(seg, x1))
        else:
            best = max((seg for seg in overlapping(a, b) if seg[2] != "inserted_meta"),
                       key=lambda seg: min(b, seg[1]) - max(a, seg[0]), default=None)
            if best is None:
                add(os_, oe, "inserted_meta", None, None)
            else:
                x0, x1 = max(a, best[0]), min(b, best[1])
                add(os_, oe, best[2], origin_at(best, x0), origin_at(best, x1))

    new_placements = []
    for p in placements:
        hits = [(os_, oe) for os_, oe, kind, a, b in pieces
                if a >= p["final_start"] and b <= p["final_end"] and (a < p["final_end"] or kind == "gen")]
        q = dict(p)
        q["final_start"] = min(h[0] for h in hits) if hits else None
        q["final_end"] = min(max(h[1] for h in hits), len(text)) if hits else None
        new_placements.append(q)
    return text, new_map, new_placements


# =========================================================================== #
# 11. Citation index
# =========================================================================== #
@dataclass
class Citation:
    final_start: int
    final_end: int
    origin: str                          # adi_doc | adi_image:<id> | vision:<id> | inserted_meta
    origin_start: Optional[int]
    origin_end: Optional[int]
    doc_id: str
    source_file: Optional[str] = None
    unit: Optional[str] = None           # page | slide | sheet | image
    page: Optional[int] = None           # ADI page number (doc pages, or the batch page for images)
    label: Optional[str] = None          # sheet name, slide number, image anchor
    image_id: Optional[str] = None
    container_path: Optional[str] = None
    anchor: Optional[dict] = None
    polygons: list[dict] = field(default_factory=list)
    words: list[dict] = field(default_factory=list)
    min_conf: Optional[float] = None
    mean_conf: Optional[float] = None
    estimated: Optional[bool] = None     # vision values

    def as_dict(self) -> dict:
        return dict(self.__dict__)


class _WordIndex:
    def __init__(self, result: dict):
        self.words = []
        self.pages = []
        for p in result.get("pages") or []:
            for sp in p.get("spans") or []:
                self.pages.append((sp["offset"], sp["offset"] + sp["length"], p.get("pageNumber")))
            for w in p.get("words") or []:
                sp = w.get("span") or {}
                if "offset" in sp:
                    self.words.append((sp["offset"], sp["offset"] + sp.get("length", 0), p.get("pageNumber"), w))
        self.words.sort(key=lambda t: t[0])
        self.starts = [t[0] for t in self.words]
        self.pages.sort()

    def lookup(self, a: int, b: int) -> tuple[list[int], list[tuple[int, dict]]]:
        pages = sorted({pn for s_, e_, pn in self.pages if s_ < b and e_ > a} or
                       {pn for s_, e_, pn in self.pages if s_ <= a <= e_})
        i = max(0, bisect.bisect_right(self.starts, a) - 1)
        hits = []
        while i < len(self.words) and self.words[i][0] < b:
            s_, e_, pn, w = self.words[i]
            if e_ > a:
                hits.append((pn, w))
            i += 1
        return pages, hits


class CitationIndex:
    """Final-Markdown offset -> origin span -> ADI element -> page/slide/sheet, polygon, confidences."""

    def __init__(self, data: dict, adi_doc: Optional[dict], batches: dict[int, dict]):
        self.data = data
        self.offset_map = [tuple(x) for x in data["offset_map"]]
        self._starts = [x[0] for x in self.offset_map]
        self._doc_words = _WordIndex(adi_doc) if adi_doc else None
        self._batches = {bi: _WordIndex(r) for bi, r in batches.items()}

    @classmethod
    def build(cls, sub: Submission, doc: Doc, offset_map: list[list], placements: list[dict]) -> "CitationIndex":
        image_ids = sorted({o[2].split(":", 1)[1] for o in offset_map if ":" in o[2]}
                           | {p["ref_id"] for p in placements if p["kind"] == "image"})
        images = {i: {k: v for k, v in sub.image_by_id[i].to_json().items() if k in (
            "image_id", "source_file", "doc_id", "container_path", "anchor", "status", "duplicate_of", "ocr",
            "vision", "px")} for i in image_ids}
        for v in images.values():
            if v.get("ocr"):
                v["ocr"] = {k: x for k, x in v["ocr"].items() if k != "text"}
        unit = {"pptx": "slide", "xlsx": "sheet"}.get(doc.adi_kind or "", "page")
        labels: dict[str, str] = {}
        if doc.adi_kind == "xlsx" and doc.adi:
            for s_ in doc.sheets:
                pg = sub._sheet_page(doc, s_["index"], len(doc.adi.result.get("pages") or []))
                if pg:
                    labels[str(pg)] = s_["name"]
        vision_pdf = {k: {x: y for x, y in v.items() if x != "markdown"} for k, v in doc.vision_figures.items()}
        data = {"doc_id": doc.doc_id, "source_file": doc.name, "path_in_submission": doc.path_in_submission,
                "markdown_file": f"{doc.out_name}.md", "adi_json_file": f"{doc.out_name}.adi.json",
                "images_adi_json_file": "images.adi.json", "adi_input": doc.adi_kind, "unit": unit,
                "page_labels": labels, "offset_map": offset_map, "placements": placements, "images": images,
                "vision_figures": vision_pdf}
        batches = {b["batch"]: b["analyzeResult"] for b in sub.image_batches
                   if any(images.get(i, {}).get("ocr", {}) and images[i]["ocr"].get("batch") == b["batch"]
                          for i in images)}
        return cls(data, doc.adi.result if doc.adi else None, batches)

    @classmethod
    def load(cls, out_dir: str | Path, markdown_file: str) -> "CitationIndex":
        out = Path(out_dir)
        stem = markdown_file[:-3] if markdown_file.endswith(".md") else markdown_file
        data = json.loads((out / f"{stem}.index.json").read_text(encoding="utf-8"))
        adi_path = out / data["adi_json_file"]
        adi = json.loads(adi_path.read_text(encoding="utf-8")) if adi_path.exists() else None
        batches = {}
        img_path = out / data["images_adi_json_file"]
        if img_path.exists():
            for b in json.loads(img_path.read_text(encoding="utf-8")).get("batches", []):
                batches[b["batch"]] = b["analyzeResult"]
        return cls(data, adi, batches)

    def to_json(self) -> dict:
        return self.data

    def locate(self, final_start: int, final_end: int) -> list[Citation]:
        out: list[Citation] = []
        i = max(0, bisect.bisect_right(self._starts, final_start) - 1)
        while i < len(self.offset_map) and self.offset_map[i][0] < max(final_end, final_start + 1):
            fs, fe, origin, os_, oe = self.offset_map[i]
            i += 1
            if fe <= final_start:
                continue
            a, z = max(final_start, fs), min(max(final_end, final_start + 1), fe)
            cs = os_ + (a - fs) if os_ is not None else None
            ce = os_ + (z - fs) if os_ is not None else None
            c = Citation(a, z, origin, cs, ce, self.data["doc_id"])
            if origin == "adi_doc" and self._doc_words is not None:
                c.source_file, c.unit = self.data["source_file"], self.data["unit"]
                pages, hits = self._doc_words.lookup(cs, ce)
                self._fill(c, pages, hits)
                if c.page is not None:
                    c.label = self.data["page_labels"].get(str(c.page)) or \
                        (f"slide {c.page}" if c.unit == "slide" else None)
            elif origin.startswith(("adi_image:", "vision:")):
                ref = origin.split(":", 1)[1]
                img = self.data["images"].get(ref, {})
                if not img and ref in self.data.get("vision_figures", {}):
                    c.source_file, c.unit, c.label = self.data["source_file"], "figure", f"ADI figure {ref}"
                    c.estimated = bool(self.data["vision_figures"][ref].get("has_estimates"))
                    out.append(c)
                    continue
                c.image_id = img.get("image_id")
                c.source_file, c.container_path, c.anchor, c.unit = (img.get("source_file"), img.get("container_path"),
                                                                     img.get("anchor"), "image")
                ocr = img.get("ocr") or {}
                if origin.startswith("adi_image:") and ocr.get("batch") in self._batches:
                    pages, hits = self._batches[ocr["batch"]].lookup(cs, ce)
                    self._fill(c, pages, hits)
                else:
                    c.estimated = bool((img.get("vision") or {}).get("has_estimates"))
            out.append(c)
        return out

    @staticmethod
    def _fill(c: Citation, pages: list[int], hits: list[tuple[int, dict]]) -> None:
        c.page = pages[0] if pages else (hits[0][0] if hits else None)
        confs = [w.get("confidence") for _, w in hits if w.get("confidence") is not None]
        c.words = [{"text": w.get("content"), "confidence": w.get("confidence"), "page": pn} for pn, w in hits]
        c.polygons = [{"page": pn, "polygon": w["polygon"]} for pn, w in hits if w.get("polygon")]
        c.min_conf = min(confs) if confs else None
        c.mean_conf = round(sum(confs) / len(confs), 4) if confs else None


# =========================================================================== #
# 12. Vision helpers (LangChain ChatOpenAI on the Responses API)
# =========================================================================== #
VISION_PROMPT_VERSION = "1"
VISION_PROMPT = """You read one figure from an insurance submission document (a chart, photo, diagram or picture of a table).

You also get the figure's OCR text from Azure Document Intelligence. Those are the exact characters printed in the image: do not alter them.

Return JSON only:
- type: chart | photo | diagram | table_image | text_image
- title: the figure's title or a short factual description
- units: units of the values (e.g. "$000s", "%", "count"), or "" if none
- category_label: what the categories are (e.g. "Year"), value_label: what the values are (e.g. "Revenue")
- series: one item per data point: label, value, source, uncertainty
  - source "labelled": the value is printed on the figure. Copy it exactly as the OCR text shows it.
  - source "estimated": the value is read from bar heights, line positions or gridlines. Give your best reading
    and the uncertainty as a +/- amount in the same units.
  - For photos, diagrams and text images give an empty series.
Never invent values that are neither printed nor readable from the figure."""


def _vision_schema():
    from typing import Literal

    from pydantic import BaseModel

    class Point(BaseModel):
        label: str
        value: str
        source: Literal["labelled", "estimated"]
        uncertainty: Optional[str]

    class VisionResult(BaseModel):
        type: Literal["chart", "photo", "diagram", "table_image", "text_image"]
        title: str
        units: str
        category_label: str
        value_label: str
        series: list[Point]

    return VisionResult


def build_vision_model(s: Settings):
    from langchain_openai import ChatOpenAI

    model = ChatOpenAI(model=s.vision_model, use_responses_api=True, reasoning={"effort": s.vision_reasoning_effort},
                       max_retries=s.vision_max_retries, timeout=s.vision_timeout_s)
    return model.with_structured_output(_vision_schema(), method="json_schema", strict=True)


def call_vision(model: Any, png: bytes, ocr: str, caption: str, around: str, s: Settings) -> dict:
    from langchain_core.messages import HumanMessage, SystemMessage

    url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
    text = (f"ADI OCR text of this image (exact characters, do not alter):\n<<<\n{ocr}\n>>>\n\n"
            f"Caption: {caption or '(none)'}\n\nSurrounding paragraph: {around or '(none)'}")
    messages = [SystemMessage(VISION_PROMPT),
                HumanMessage(content=[{"type": "text", "text": text},
                                      {"type": "image_url", "image_url": {"url": url, "detail": s.vision_detail}}])]
    try:
        from langsmith import tracing_context
    except ImportError:  # pragma: no cover - langsmith ships with langchain-core
        out = model.invoke(messages)
    else:
        with tracing_context(enabled=False):         # never send images or OCR text to LangSmith
            out = model.invoke(messages)
    return out.model_dump() if hasattr(out, "model_dump") else dict(out)


def finish_vision(raw: dict, ocr: str, s: Settings) -> dict:
    """Apply scope, check labelled values against ADI OCR, render the figcaption + table."""
    scope = {"charts": {"chart"}, "charts_photos": {"chart", "photo"}}.get(s.vision_scope)
    out = {"model": s.vision_model, "result": raw, "flags": [], "has_estimates": False, "markdown": ""}
    if scope is not None and raw.get("type") not in scope:
        out["skipped"] = f"type {raw.get('type')} outside vision scope {s.vision_scope}"
        return out
    ocr_norm = " ".join(ocr.split())
    rows = []
    for pt in raw.get("series") or []:
        value = str(pt.get("value", ""))
        if pt.get("source") == "labelled":
            if " ".join(value.split()) not in ocr_norm:
                out["flags"].append({"label": pt.get("label"), "value": value,
                                     "flag": "labelled value not found in ADI OCR"})
        else:
            out["has_estimates"] = True
            if not value.startswith("~"):
                value = "~" + value
        cell = lambda x: str(x if x is not None else "").replace("|", "\\|").replace("\n", " ")  # noqa: E731
        rows.append(f"| {cell(pt.get('label'))} | {cell(value)} | {cell(pt.get('source'))} | "
                    f"{cell(pt.get('uncertainty') or (0 if pt.get('source') == 'labelled' else ''))} |")
    title = raw.get("title") or ""
    units = f" ({raw['units']})" if raw.get("units") else ""
    md = (f'<figcaption data-origin="vision" data-model="{esc_attr(s.vision_model)}">'
          f'{html.escape(str(raw.get("type", "")).replace("_", " ").capitalize())}: {html.escape(title)}{html.escape(units)}</figcaption>')
    if rows:
        head = f"| {raw.get('category_label') or 'Label'} | {raw.get('value_label') or 'Value'} | Source | ± |\n|---|---|---|---|\n"
        md += "\n" + head + "\n".join(rows)
    out["markdown"] = md
    return out


# =========================================================================== #
# 13. Outputs and convert() (the API)
# =========================================================================== #
@dataclass
class DocumentResult:
    doc_id: str
    name: str
    markdown_file: str
    markdown: str
    index: CitationIndex


@dataclass
class SubmissionResult:
    documents: list[DocumentResult]
    manifest: dict
    _sub: Submission = field(repr=False)

    def write(self, out_dir: str | Path | None = None) -> Path:
        """Write all outputs. out_dir defaults to OUTPUT_DIR."""
        out = Path(out_dir or OUTPUT_DIR)
        out.mkdir(parents=True, exist_ok=True)
        sub = self._sub
        for doc in sub.docs.values():
            if doc.markdown is None:
                continue
            (out / f"{doc.out_name}.md").write_text(doc.markdown, encoding="utf-8")
            if sub.s.markdown_write_raw and doc.raw_markdown is not None:
                (out / f"{doc.out_name}.adi.md").write_text(doc.raw_markdown, encoding="utf-8")
            if doc.adi is not None:
                write_json(out / f"{doc.out_name}.adi.json", doc.adi.result)
            write_json(out / f"{doc.out_name}.index.json", doc.index.to_json())
        write_json(out / "images.adi.json", {"batches": [
            {k: v for k, v in b.items()} for b in sorted(sub.image_batches, key=lambda b: b["batch"])]})
        write_json(out / "manifest.json", self.manifest)
        return out


def convert(path: str | Path, settings: Optional[Settings] = None, adi_client: Any = None,
            vision_model: Any = None) -> SubmissionResult:
    """Convert one file (email, archive, or document) and everything inside it.

    settings:     Settings() reads .env / the environment; override fields with Settings(field=...).
    adi_client:   leave None for the live ADI API; FakeADIClient(replay_dir=...) replays recorded responses.
    vision_model: leave None to build ChatOpenAI when VISION_ENABLED=true.
    """
    s = settings or Settings()
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(p)
    sub = Submission(s, adi_client, vision_model)
    try:
        with network_guard(s) as allowed:
            blocked_before = len(_GUARD_STATE["blocked"])
            sub.run(p)
            blocked = _GUARD_STATE["blocked"][blocked_before:]
        docs = [DocumentResult(d.doc_id, d.name, f"{d.out_name}.md", d.markdown, d.index)
                for d in sub.docs.values() if d.markdown is not None]
        manifest = sub.manifest()
        manifest["network"] = {"guard": s.network_guard, "allowed_hosts": allowed,
                               "blocked_lookups": sorted(set(blocked)),
                               "langsmith_tracing": False, "remote_images_fetched": False}
        return SubmissionResult(docs, manifest, sub)
    finally:
        sub.cleanup()


# =========================================================================== #
# 14. Tests  (pytest adi_doc2md.py)  - fake ADI, no network, no LibreOffice
# =========================================================================== #
def _sim_paragraphs(blocks: list[str], page_breaks: Optional[list[int]] = None) -> dict:
    """Build an ADI-like analyzeResult from text blocks (one paragraph each)."""
    content, paras, pages, words = "", [], [], []
    page_breaks = page_breaks or []
    page_no, page_start = 1, 0

    def close_page(end: int) -> None:
        pages.append({"pageNumber": page_no, "spans": [{"offset": page_start, "length": end - page_start}],
                      "words": [w for w in words if page_start <= w["span"]["offset"] < end], "unit": "pixel"})

    for i, text in enumerate(blocks):
        if i in page_breaks:
            close_page(len(content.rstrip("\n")))
            content += "<!-- PageBreak -->\n\n"
            page_no, page_start = page_no + 1, len(content)
        start = len(content)
        content += text + "\n\n"
        paras.append({"content": text, "spans": [{"offset": start, "length": len(text)}]})
        for m in re.finditer(r"\S+", text):
            words.append({"content": m.group(0), "confidence": 0.95,
                          "span": {"offset": start + m.start(), "length": len(m.group(0))},
                          "polygon": [0, 0, 1, 0, 1, 1, 0, 1]})
    close_page(len(content))
    return {"apiVersion": "2024-11-30", "modelId": "prebuilt-layout", "content": content,
            "pages": pages, "paragraphs": paras}


class _SimADI:
    """Test responder: reads the request like ADI would (roughly) and returns Markdown + JSON."""

    def __init__(self, drop_markers: bool = False):
        self.drop_markers = drop_markers

    def __call__(self, data: bytes, want_figures: bool) -> dict:
        if data[:4] == b"%PDF":
            import pymupdf

            pdf = pymupdf.open(stream=data, filetype="pdf")
            blocks, breaks = [], []
            for i, page in enumerate(pdf):
                if i:
                    breaks.append(len(blocks))
                imgs = page.get_images(full=True)
                if imgs:
                    w, h = imgs[0][2], imgs[0][3]
                    blocks.append(f"Image {w}x{h} total 1,234")
                else:
                    blocks.append(page.get_text("text").strip() or "empty page")
            return _sim_paragraphs(blocks, breaks)
        if data[:2] == b"PK":
            z = zipfile.ZipFile(io.BytesIO(data))
            names = set(z.namelist())
            if "word/document.xml" in names:
                root = xml_parse(z.read("word/document.xml"))
                texts = [docx_para_text(p) for p in root.iter(q("w", "p"))]
                texts = [" ".join(t.split()) for t in texts]
                if self.drop_markers:
                    texts = [re.sub(r"IMGREF\d{4}X", "", t).strip() for t in texts]
                return _sim_paragraphs([t for t in texts if t])
            if "ppt/presentation.xml" in names:
                blocks, breaks = [], []
                slides = sorted((n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)), key=natural_key)
                for i, part in enumerate(slides):
                    if i:
                        breaks.append(len(blocks))
                    root = xml_parse(z.read(part))
                    texts = ["".join(t.text or "" for t in sp.iter(q("a", "t"))) for sp in root.iter(q("p", "sp"))]
                    blocks.append("\n".join(t for t in texts if t) or "empty slide")
                return _sim_paragraphs(blocks, breaks)
            if "xl/workbook.xml" in names:
                import openpyxl

                wb = openpyxl.load_workbook(io.BytesIO(data))
                blocks, breaks = [], []
                for i, ws in enumerate(wb.worksheets):
                    if i:
                        breaks.append(len(blocks))
                    rows = [" | ".join(str(c) for c in r if c is not None) for r in ws.iter_rows(values_only=True)]
                    blocks.append("\n".join(r for r in rows if r) or "empty")
                return _sim_paragraphs(blocks, breaks)
        text = data.decode("utf-8", "replace")
        text = re.sub(r"(?is)<(script|style).*?</\1>", "", text)
        parts = [html.unescape(t).strip() for t in re.split(r"<(?:p|div|br|tr|hr|pre|table|li)[^>]*>", text)]
        parts = [" ".join(re.sub(r"<[^>]+>", " ", t).split()) for t in parts]
        return _sim_paragraphs([t for t in parts if t] or ["empty"])


def _test_settings(tmp: Path, **kw) -> Settings:
    base = dict(cache_dir=str(tmp / "cache"), cache_enabled=False, adi_endpoint="", adi_key="",
                vision_enabled=False, soffice_path="/nonexistent")
    base.update(kw)
    return Settings(**base)


def _png(w: int, h: int, seed: int = 0) -> bytes:
    Image = _pil()
    from PIL import ImageDraw

    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for i in range(6):
        d.rectangle([(seed * 7 + i * 13) % w, (i * 11) % h, (seed * 7 + i * 13) % w + w // 4, (i * 11) % h + h // 5],
                    fill=((seed * 40 + i * 30) % 255, (i * 50) % 255, (seed * 90) % 255))
    return png_bytes(im)


def _docx(paragraphs: list[str | bytes]) -> bytes:
    """Minimal DOCX: str items are text paragraphs, bytes items are image paragraphs."""
    body, rels, media = [], [], {}
    for item in paragraphs:
        if isinstance(item, str):
            body.append(f'<w:p><w:r><w:t>{html.escape(item)}</w:t></w:r></w:p>')
        else:
            n = len(media) + 1
            media[f"word/media/image{n}.png"] = item
            rels.append(f'<Relationship Id="rId{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                        f'relationships/image" Target="media/image{n}.png"/>')
            body.append('<w:p><w:r><w:drawing><wp:inline><a:graphic><a:graphicData><pic:pic><pic:blipFill>'
                        f'<a:blip r:embed="rId{n}"/></pic:blipFill></pic:pic></a:graphicData></a:graphic>'
                        '</wp:inline></w:drawing></w:r></w:p>')
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document '
           f'xmlns:w="{NS["w"]}" xmlns:a="{NS["a"]}" xmlns:r="{NS["r"]}" '
           'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
           'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<w:body>{"".join(body)}</w:body></w:document>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/'
                   'package/2006/content-types"><Default Extension="png" ContentType="image/png"/>'
                   f'<Override PartName="/word/document.xml" ContentType="{DOCX_MAIN_CT}"/></Types>')
        z.writestr("word/document.xml", doc)
        z.writestr("word/_rels/document.xml.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.'
                   f'openxmlformats.org/package/2006/relationships">{"".join(rels)}</Relationships>')
        for n, data in media.items():
            z.writestr(n, data)
    return buf.getvalue()


def _pptx(slides: list[tuple[str, Optional[bytes]]], layout_logo: Optional[bytes] = None) -> bytes:
    """Minimal PPTX: each slide has a title text box and optionally one picture."""
    P, A, R = NS["p"], NS["a"], NS["r"]
    rel_t = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    files: dict[str, bytes | str] = {}
    ids, prels = [], []
    for i, (title, png) in enumerate(slides, 1):
        pic, srels = "", []
        if png:
            files[f"ppt/media/image{i}.png"] = png
            srels.append(f'<Relationship Id="rId2" Type="{rel_t}image" Target="../media/image{i}.png"/>')
            pic = (f'<p:pic><p:nvPicPr><p:cNvPr id="3" name="Picture"/><p:cNvPicPr/><p:nvPr/></p:nvPicPr>'
                   f'<p:blipFill><a:blip r:embed="rId2"/></p:blipFill><p:spPr><a:xfrm><a:off x="100" y="900000"/>'
                   f'<a:ext cx="4000000" cy="3000000"/></a:xfrm></p:spPr></p:pic>')
        srels.append(f'<Relationship Id="rId1" Type="{rel_t}slideLayout" Target="../slideLayouts/slideLayout1.xml"/>')
        files[f"ppt/slides/slide{i}.xml"] = (
            f'<p:sld xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:cSld><p:spTree>'
            f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr/>'
            f'<p:txBody><a:bodyPr/><a:p><a:r><a:t>{html.escape(title)}</a:t></a:r></a:p></p:txBody></p:sp>'
            f'{pic}</p:spTree></p:cSld></p:sld>')
        files[f"ppt/slides/_rels/slide{i}.xml.rels"] = f'<Relationships xmlns="{NS["pr"]}">{"".join(srels)}</Relationships>'
        ids.append(f'<p:sldId id="{255 + i}" r:id="rId{i}"/>')
        prels.append(f'<Relationship Id="rId{i}" Type="{rel_t}slide" Target="slides/slide{i}.xml"/>')
    lay_rels = ""
    lay_pic = ""
    if layout_logo:
        files["ppt/media/logo.png"] = layout_logo
        lay_rels = f'<Relationship Id="rId9" Type="{rel_t}image" Target="../media/logo.png"/>'
        lay_pic = '<p:pic><p:blipFill><a:blip r:embed="rId9"/></p:blipFill></p:pic>'
    files["ppt/slideLayouts/slideLayout1.xml"] = (f'<p:sldLayout xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:cSld>'
                                                  f'<p:spTree>{lay_pic}</p:spTree></p:cSld></p:sldLayout>')
    files["ppt/slideLayouts/_rels/slideLayout1.xml.rels"] = f'<Relationships xmlns="{NS["pr"]}">{lay_rels}</Relationships>'
    files["ppt/presentation.xml"] = (f'<p:presentation xmlns:p="{P}" xmlns:r="{R}"><p:sldIdLst>{"".join(ids)}'
                                     f'</p:sldIdLst></p:presentation>')
    files["ppt/_rels/presentation.xml.rels"] = f'<Relationships xmlns="{NS["pr"]}">{"".join(prels)}</Relationships>'
    files["[Content_Types].xml"] = (f'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                                    f'<Override PartName="/ppt/presentation.xml" ContentType="{PPTX_MAIN_CT}"/></Types>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n, d in files.items():
            z.writestr(n, d)
    return buf.getvalue()


def _html_with_images(pngs: list[bytes], text: str = "Body") -> bytes:
    imgs = "".join(f'<p>before {i}</p><img src="data:image/png;base64,{base64.b64encode(p).decode()}"><p>after {i}</p>'
                   for i, p in enumerate(pngs))
    return f"<html><body><p>{text}</p>{imgs}</body></html>".encode()


def _run(tmp: Path, name: str, data: bytes, fake: Optional[FakeADIClient] = None, **kw) -> tuple[SubmissionResult, FakeADIClient]:
    src = tmp / name
    src.write_bytes(data)
    fake = fake or FakeADIClient(_SimADI())
    return convert(src, _test_settings(tmp, **kw), adi_client=fake), fake


def test_docx_markers_between_paragraphs(tmp_path):
    data = _docx(["Para one", _png(300, 200, 1), "Para two", _png(320, 200, 2), "Para three", _png(340, 200, 3), "Para four"])
    res, fake = _run(tmp_path, "a.docx", data)
    md = res.documents[0].markdown
    assert "IMGREF" not in md
    order = [md.index(x) for x in ("Para one", "img_0001", "Para two", "img_0002", "Para three", "img_0003", "Para four")]
    assert order == sorted(order)
    assert "Image 300x200" in md and "Image 340x200" in md
    assert all(r["placement"]["method"] == "marker" for r in res.manifest["images"])
    assert len(fake.calls) == 2                        # one document + one image batch

_HTML_ADI_CONTENT = (
    "# Loss summary\n\n"
    "<table>\n<caption>Loss run 2023-2024</caption>\n"
    "<tr><th>Year</th><th>Incurred</th><th>Notes</th></tr>\n"
    "<tr><td rowspan=\"2\">2024</td><td>1,200</td><td>A &amp; B<br>open</td></tr>\n"
    "<tr><td>300</td><td>closed | paid</td></tr>\n"
    "</table>\n\n"
    "<!-- PageHeader=\"Acme Insured LLC\" -->\n\n"
    "<!-- PageNumber=\"1\" -->\n\n"
    "<!-- PageBreak -->\n\n"
    "Prior carrier: ☒ Yes ☐ No\n\n"
    "<figure>\n<figcaption>Revenue chart</figcaption>\n\nRevenue 2024 12,400\n\n</figure>\n"
)


def _html_adi_responder(data: bytes, want_figures: bool) -> dict:
    """ADI-like result whose Markdown is full of HTML (tables, comments, figures, checkboxes)."""
    c = _HTML_ADI_CONTENT
    words, cursor = [], 0
    for tok in ["Loss", "summary", "Loss", "run", "2023-2024", "Year", "Incurred", "Notes", "2024", "1,200",
                "A", "&amp;", "B", "open", "300", "closed", "|", "paid", "Acme", "Insured", "LLC", "1",
                "Prior", "carrier:", "☒", "Yes", "☐", "No", "Revenue", "chart", "Revenue", "2024", "12,400"]:
        i = c.index(tok, cursor)
        cursor = i + len(tok)
        words.append({"content": tok, "confidence": 0.9, "span": {"offset": i, "length": len(tok)}})
    brk = c.index("<!-- PageBreak -->")
    pages = [{"pageNumber": 1, "spans": [{"offset": 0, "length": brk}], "words": [w for w in words if w["span"]["offset"] < brk]},
             {"pageNumber": 2, "spans": [{"offset": brk + 19, "length": len(c) - brk - 19}],
              "words": [w for w in words if w["span"]["offset"] > brk]}]
    return {"apiVersion": "2024-11-30", "modelId": "prebuilt-layout", "content": c, "pages": pages, "paragraphs": []}


def test_clean_markdown_has_no_html_and_keeps_citations(tmp_path):
    res, _ = _run(tmp_path, "loss.html", b"<html><body><p>x</p></body></html>",
                  fake=FakeADIClient(_html_adi_responder))
    doc = res.documents[0]
    md = doc.markdown
    body = md.split("\n---\n", 1)[1]
    assert not re.search(r"<[A-Za-z/!]", body), body
    assert "**Table:** Loss run 2023-2024" in md
    assert "| Year | Incurred | Notes |\n|---|---|---|\n| 2024 | 1,200 | A & B open |\n| 2024 | 300 | closed \\| paid |" in md
    assert "*Page header: Acme Insured LLC*" in md and "PageNumber" not in md
    assert "Prior carrier: [x] Yes [ ] No" in md
    assert "**[Figure]**" in md and "**Caption:** Revenue chart" in md and "**[End of figure]**" in md
    assert "\n\n\n" not in md
    for needle, word, page in (("| 300 |", "300", 1), ("A & B", "A", 1), ("Acme Insured", "Acme", 1),
                               ("[x] Yes", "☒", 2), ("12,400", "12,400", 2)):
        pos = md.index(needle) + (2 if needle.startswith("| ") else 0)
        cits = [c for c in doc.index.locate(pos, pos + 1) if c.origin == "adi_doc"]
        assert cits and cits[0].page == page and any(w["text"] == word for w in cits[0].words), (needle, cits)
    second_2024 = md.index("| 2024 | 300") + 2                 # merged cell repeated -> still cites "2024"
    assert any(w["text"] == "2024" for w in doc.index.locate(second_2024, second_2024 + 4)[0].words)


def test_clean_keeps_angle_bracket_text():
    raw = "FM\n\nInsured: <Insured Name> contact <a.b@x.com> <span>kept</span> 5 < 7 &amp; done\n"
    out, omap, _ = to_clean_markdown(raw, [[0, 4, "inserted_meta", None, None], [4, len(raw), "adi_doc", 0, len(raw) - 4]],
                                     [], 4, Settings())
    assert "Insured: <Insured Name> contact <a.b@x.com> kept 5 < 7 & done" in out


def test_markdown_style_adi_keeps_html(tmp_path):
    res, _ = _run(tmp_path, "loss.html", b"<html><body><p>x</p></body></html>",
                  fake=FakeADIClient(_html_adi_responder), markdown_style="adi")
    assert "<table>" in res.documents[0].markdown and "<!-- PageBreak -->" in res.documents[0].markdown


def test_clean_markdown_all_doc_types_have_no_html(tmp_path):
    """Images, duplicates, embedded documents and containers render without HTML too."""
    same = _png(400, 300, 5)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("a.docx", _docx(["Intro", same, "Outro"]))
        z.writestr("b.html", _html_with_images([same]))
        z.writestr("c.csv", "x,y\n1,2\n")
    res, _ = _run(tmp_path, "all.zip", buf.getvalue())
    assert len(res.documents) == 4
    for d in res.documents:
        body = d.markdown.split("\n---\n", 1)[1]
        assert not re.search(r"<[A-Za-z/!]", body), (d.name, body)
    zip_md = next(d.markdown for d in res.documents if d.name == "all.zip")
    assert "**[Embedded document: a.docx.md" in zip_md


def test_docx_dropped_marker_text_match(tmp_path):
    data = _docx(["Alpha paragraph text", _png(300, 200, 1), "Bravo paragraph text"])
    res, _ = _run(tmp_path, "b.docx", data, fake=FakeADIClient(_SimADI(drop_markers=True)))
    md = res.documents[0].markdown
    assert "IMGREF" not in md
    assert md.index("Alpha paragraph") < md.index("img_0001") < md.index("Bravo paragraph")
    assert res.manifest["images"][0]["placement"]["method"] == "text_match"


def test_pptx_image_under_correct_slide(tmp_path):
    data = _pptx([("Slide one title", None), ("Loss run slide", _png(500, 400, 3)), ("Closing slide", None)],
                 layout_logo=_png(300, 120, 8))
    res, _ = _run(tmp_path, "deck.pptx", data)
    md = res.documents[0].markdown
    assert "IMGREF" not in md
    assert md.index("Loss run slide") < md.index("Image 500x400") < md.index("Closing slide")
    imgs = {r["image_id"]: r for r in res.manifest["images"]}
    assert imgs["img_0001"]["placement"]["method"] == "marker"
    assert imgs["img_0002"]["status"] == "decorative"     # slide layout image
    pos = md.index("Image 500x400")
    assert res.documents[0].index.locate(pos, pos + 5)[0].origin == "adi_image:img_0001"


def test_xlsx_images_at_sheet_end_ordered(tmp_path):
    import openpyxl
    from openpyxl.drawing.image import Image as XLImage

    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "SOV"
    ws1["A1"] = "Location"
    ws2 = wb.create_sheet("Losses")
    ws2["A1"] = "Claim"
    for ws, cell, seed in ((ws1, "D12", 1), (ws1, "B3", 2), (ws2, "A5", 3)):
        p = tmp_path / f"i{seed}.png"
        p.write_bytes(_png(200 + seed * 10, 150, seed))
        img = XLImage(str(p))
        img.anchor = cell
        ws.add_image(img)
    wb.save(tmp_path / "s.xlsx")
    res, _ = _run(tmp_path, "s2.xlsx", (tmp_path / "s.xlsx").read_bytes())
    md = res.documents[0].markdown
    a, b, c = md.index("anchor: SOV!B3"), md.index("anchor: SOV!D12"), md.index("anchor: Losses!A5")
    assert md.index("Location") < a < b < md.index("Claim") < c


def test_batching_25_images_one_call_and_mapping(tmp_path):
    pngs = [_png(150 + i, 120, i) for i in range(25)]
    res, fake = _run(tmp_path, "m.html", _html_with_images(pngs))
    assert len(res.manifest["image_batches"]) == 1 and len(fake.calls) == 2   # 1 batch + the HTML itself
    for rec in res.manifest["images"]:
        k = rec["ocr"]["page"]
        assert rec["px"][0] == 150 + k - 1
    md = res.documents[0].markdown
    for i in range(25):
        blk = md[md.index(f"**[Image img_{i + 1:04d} |"):]
        assert blk[:blk.index(f"**[End of image img_{i + 1:04d}]**")].count(f"Image {150 + i}x120") == 1


def test_duplicate_across_attachments_and_near_identical(tmp_path):
    same = _png(400, 300, 5)
    near_a, near_b = _png(400, 300, 6), bytearray()
    Image = _pil()
    im = Image.open(io.BytesIO(near_a)).convert("RGB")
    im.putpixel((399, 299), (0, 0, 0))                 # same layout, different pixels ("different numbers")
    near_b = png_bytes(im)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("one.html", _html_with_images([same, near_a]))
        z.writestr("two.html", _html_with_images([same, near_b]))
    res, _ = _run(tmp_path, "sub.zip", buf.getvalue())
    imgs = {r["image_id"]: r for r in res.manifest["images"]}
    assert imgs["img_0003"]["status"] == "duplicate" and imgs["img_0003"]["duplicate_of"] == "img_0001"
    assert imgs["img_0004"]["status"] == "ocr"          # pHash never dedupes content images
    md_two = next(d.markdown for d in res.documents if d.name == "two.html")
    assert "**[Image img_0003: same image as img_0001" in md_two


def test_offset_map_locate(tmp_path):
    import random

    data = _docx(["First paragraph of text", _png(300, 200, 1), "Second paragraph here", "Third one"])
    res, _ = _run(tmp_path, "c.docx", data)
    doc = res.documents[0]
    md, idx = doc.markdown, doc.index
    rnd = random.Random(7)
    for _ in range(20):
        word = rnd.choice(["First", "Second", "Third", "paragraph", "300x200"])
        pos = md.index(word)
        cits = idx.locate(pos, pos + len(word))
        assert len(cits) == 1
        c = cits[0]
        if word == "300x200":
            assert c.origin == "adi_image:img_0001" and c.image_id == "img_0001" and c.min_conf == 0.95
        else:
            assert c.origin == "adi_doc" and c.page == 1 and c.words[0]["text"].startswith(word)
    out = res.write(tmp_path / "out")
    loaded = CitationIndex.load(out, doc.markdown_file)
    p = md.index("Second")
    assert loaded.locate(p, p + 6)[0].words[0]["text"] == "Second"


def test_vision_disabled_makes_no_calls(tmp_path):
    res, fake = _run(tmp_path, "d.html", _html_with_images([_png(300, 300, 1)]))
    assert res.manifest["adi"]["vision_calls"] == 0
    assert all(c["want_figures"] is False for c in fake.calls)


def test_external_urls_never_fetched(tmp_path, monkeypatch):
    import socket

    def no_network(*a, **k):
        raise AssertionError("network access attempted")

    monkeypatch.setattr(socket, "create_connection", no_network)
    monkeypatch.setattr(socket.socket, "connect", no_network)
    page = (b'<html><body><p>Hi</p><img src="https://tracker.example.com/p.png">'
            b'<img src="//cdn.example.com/x.png"><img src="ftp://h/x.png"><img src="file://host/share/x.png">'
            b'<img src="\\\\server\\share\\x.png"></body></html>')
    res, _ = _run(tmp_path, "ext.html", page)
    imgs = res.manifest["images"]
    assert len(imgs) == 5 and all(r["status"] == "unsupported" and "not fetched" in r["reason"] for r in imgs)


def test_network_guard_allows_only_adi_and_llm(monkeypatch):
    monkeypatch.setenv("OPENAI_BASE_URL", "http://localhost:20128/v1")
    s = Settings(adi_endpoint="https://my-adi.cognitiveservices.azure.com/", vision_enabled=True)
    assert allowed_hosts(s) == ["localhost", "my-adi.cognitiveservices.azure.com"]
    assert "localhost" not in allowed_hosts(replace(s, vision_enabled=False))
    real = socket.getaddrinfo
    with network_guard(replace(s, vision_enabled=False)):
        for host in ("api.smith.langchain.com", "example.com", "8.8.8.8"):
            try:
                socket.getaddrinfo(host, 443)
                raise AssertionError(f"{host} was not blocked")
            except NetworkBlocked:
                pass
    assert socket.getaddrinfo is real                     # restored after convert()


def test_vision_estimates_flagged():
    s = Settings(vision_enabled=True, vision_scope="charts")
    raw = {"type": "chart", "title": "Revenue by year", "units": "$000s", "category_label": "Year",
           "value_label": "Revenue", "series": [
               {"label": "2024", "value": "12,400", "source": "labelled", "uncertainty": None},
               {"label": "2023", "value": "10,800", "source": "estimated", "uncertainty": "300"},
               {"label": "2022", "value": "9,999", "source": "labelled", "uncertainty": None}]}
    out = finish_vision(raw, "Revenue 2024 12,400 2023 2022", s)
    assert out["has_estimates"] and "~10,800 | estimated" in out["markdown"]
    assert [f["value"] for f in out["flags"]] == ["9,999"]


def test_cache_second_run_zero_calls(tmp_path):
    data = _docx(["Cached doc", _png(300, 200, 1)])
    src = tmp_path / "e.docx"
    src.write_bytes(data)
    s = _test_settings(tmp_path, cache_enabled=True)
    f1, f2 = FakeADIClient(_SimADI()), FakeADIClient(_SimADI())
    r1 = convert(src, s, adi_client=f1)
    r2 = convert(src, s, adi_client=f2)
    assert len(f1.calls) == 2 and len(f2.calls) == 0
    assert r1.documents[0].markdown == r2.documents[0].markdown


def test_encrypted_and_corrupt_recorded(tmp_path):
    enc = OLE_MAGIC + b"\x00" * 100 + _u16("EncryptedPackage") + b"\x00" * 100
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("locked.docx", enc)
        z.writestr("broken.zip", b"PK\x03\x04garbage")
        z.writestr("ok.html", b"<html><body><p>Fine</p></body></html>")
        z.writestr("../evil.txt", b"x")
    res, _ = _run(tmp_path, "mix.zip", buf.getvalue())
    errs = " ".join(e["error"] for e in res.manifest["errors"])
    assert "encrypted" in errs and "corrupt ZIP" in errs and "zip-slip" in errs
    assert any(d.name == "ok.html" and "Fine" in d.markdown for d in res.documents)


def test_eml_signature_logo_and_attachments(tmp_path):
    from email.message import EmailMessage

    logo = _png(80, 40, 9)                               # small signature logo -> decorative
    shot = _png(500, 300, 4)
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = "broker@example.com", "uw@example.com", "Submission"
    msg.set_content("plain")
    msg.add_alternative('<html><body><p>Please quote.</p><img src="cid:shot1"><div class="signature">'
                        'Regards<img src="cid:logo1"></div></body></html>', subtype="html")
    html_part = msg.get_payload()[1]
    html_part.add_related(shot, "image", "png", cid="<shot1>")
    html_part.add_related(logo, "image", "png", cid="<logo1>")
    msg.add_attachment(_docx(["Attached doc text", _png(300, 220, 2)]), maintype="application",
                       subtype="vnd.openxmlformats-officedocument.wordprocessingml.document", filename="app.docx")
    res, _ = _run(tmp_path, "mail.eml", msg.as_bytes())
    m = res.manifest
    status = {r["image_id"]: r["status"] for r in m["images"]}
    assert list(status.values()).count("too_small") == 1
    body = res.documents[0].markdown
    assert "Please quote." in body and "Image 500x300" in body and "IMGREF" not in body
    assert m["tree"]["children"][0]["name"] == "app.docx"
    att = next(d for d in res.documents if d.name == "app.docx")
    assert "Image 300x220" in att.markdown
