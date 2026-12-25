#!/usr/bin/env python3

"""Publish a Tooth given an MD file"""

import html
import os
import re
import sys
import uuid

import markdown
import requests

MESSAGE = "¡Hemos publicado un nuevo texto!"
BASE_BLOG_URL = "https://glib.org.mx/"
BASE_URL = "https://floss.social/api/v1/statuses"
HASHTAGS = "#linux #bajio #mexico #gul"
ELLIPSIS = "…"
OG_DESCRIPTION_LENGTH = 190
MAX_STATUS_LENGTH = 500
MARKDOWN_EXTENSIONS = ["fenced_code", "tables"]

URI = "urn:ietf:wg:oauth:2.0:oob"

META_RE = re.compile(
    r"^[ ]{0,3}(?P<key>[A-Za-z0-9_-]+)\s*=\s*(?P<value>.*?)\s*(?:#.*)?$"
)
BEGIN_RE = re.compile(r"^\+{3}(\s.*)?")
END_RE = re.compile(r"^(\+{3}|\.{3})(\s.*)?")
HTML_TAGS_RE = re.compile(
    r"<!--.*?-->"
    r"|</?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*?)?/?>",
    re.S,
)

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")


def _markdown_to_text(body: str) -> str:
    """Turn Markdown into the plain text Zola renders for a page."""
    rendered = markdown.markdown(body, extensions=MARKDOWN_EXTENSIONS)
    text = HTML_TAGS_RE.sub("", rendered)
    return text.replace("\n", "")


def _og_description(meta: dict, body: str) -> str:
    """Build the Open Graph description as templates/macros/og.html does."""
    descriptions = meta.get("description")
    description = descriptions[0] if descriptions and descriptions[0] else ""
    if not description:
        description = _markdown_to_text(body)
        if len(description) > OG_DESCRIPTION_LENGTH:
            description = description[:OG_DESCRIPTION_LENGTH] + ELLIPSIS
    return html.unescape(description.strip())


def _with_ellipsis(text: str, max_length: int | None = None) -> str:
    """Ensure the text ends with an ellipsis, optionally bounding its length."""
    text = text.rstrip()
    if text.endswith("..."):
        text = text[:-3]
    elif text.endswith(ELLIPSIS):
        text = text[:-1]
    if max_length is not None:
        text = text[: max_length - 1].rstrip()
    return text + ELLIPSIS


def _compose_status(meta: dict, body: str, title: str, slug: str) -> str:
    """Compose the Mastodon status text."""
    parts = [MESSAGE, title, f"{BASE_BLOG_URL}{slug}", HASHTAGS]
    base = "\n\n".join(parts)
    max_description_length = MAX_STATUS_LENGTH - len(base) - 2
    if max_description_length <= 0:
        return base

    description = _og_description(meta, body)
    if not description:
        return base

    parts.insert(2, _with_ellipsis(description, max_description_length))
    return "\n\n".join(parts)


def publish(meta: dict, body: str) -> bool:
    """HTTP post message to mastodon server with message to publish"""
    if not ACCESS_TOKEN:
        print("Error: ACCESS_TOKEN no configurado o vacío", file=sys.stderr)
        return False

    # Validate required fields
    try:
        title = meta["title"][0]
        slug = meta["slug"][0]
    except (LookupError, IndexError):
        print("Error: Metadata no contiene título o slug", file=sys.stderr)
        return False

    # Check if article is draft
    try:
        if meta.get("draft") and meta["draft"][0].lower() in ["true", "yes", "1"]:
            print(f"Artículo {slug} es un borrador - no se publica", file=sys.stderr)
            return True
    except (LookupError, IndexError):
        pass

    # https://docs.joinmastodon.org/methods/statuses/#headers
    headers: dict = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Idempotency-Key": str(uuid.uuid4()),
    }

    status = _compose_status(meta, body, title, slug)

    # https://docs.joinmastodon.org/methods/statuses/#form-data-parameters
    form_data: dict = {
        "status": status,
        "visibility": "public",
        "language": "es",
    }

    try:
        response = requests.post(BASE_URL, headers=headers, data=form_data, timeout=10)
        response.raise_for_status()
        print(f"✓ Publicado en Mastodon: {title}", file=sys.stderr)
        return True
    except requests.exceptions.Timeout:
        print(f"Error: Timeout al conectar con Mastodon ({BASE_URL})", file=sys.stderr)
        return False
    except requests.exceptions.ConnectionError:
        print(f"Error: No se pudo conectar con Mastodon ({BASE_URL})", file=sys.stderr)
        return False
    except requests.exceptions.HTTPError as e:
        status = response.status_code if "response" in locals() else "N/A"
        print(f"Error HTTP {status}: {e}", file=sys.stderr)
        if "response" in locals() and response.text:
            print(f"Respuesta del servidor: {response.text}", file=sys.stderr)
        return False
    except requests.exceptions.RequestException as e:
        print(f"Error en la solicitud: {e}", file=sys.stderr)
        return False


def _parse_meta_line(line: str) -> tuple[str, str] | None:
    """Parse a front matter line into (key, value), or None if not metadata."""
    match = META_RE.match(line)
    if match is None:
        return None
    key = match.group("key").lower().strip()
    value = match.group("value").strip()
    # Remove surrounding double quotes if present
    if value.startswith('"') and value.endswith('"'):
        value = value[1:-1]
    return key, value


def _parse_front_matter(fn, fname: str) -> dict[str, list[str]] | None:
    """Parse front matter from an open file into a metadata dict."""
    try:
        line = next(fn).strip()
    except StopIteration:
        print(f"Error: Archivo vacío: {fname}", file=sys.stderr)
        return None

    if not BEGIN_RE.match(line):
        print(
            f"Error: No se encontró front matter (+++) en {fname}",
            file=sys.stderr,
        )
        return None

    meta: dict[str, list[str]] = {}
    while True:
        try:
            line = next(fn).strip()
        except StopIteration:
            print(f"Error: Front matter sin cerrar en {fname}", file=sys.stderr)
            return None

        if END_RE.match(line):
            return meta

        parsed = _parse_meta_line(line)
        if parsed is not None:
            key, value = parsed
            meta.setdefault(key, []).append(value)


def _read_article(fname: str) -> tuple[dict[str, list[str]], str] | None:
    """Read the article's metadata and body."""
    try:
        with open(fname, encoding="utf-8") as fn:
            meta = _parse_front_matter(fn, fname)
            if meta is None:
                return None
            return meta, fn.read()
    except FileNotFoundError:
        print(f"Error: Archivo no encontrado: {fname}", file=sys.stderr)
        return None
    except PermissionError:
        print(f"Error: Permiso denegado para leer: {fname}", file=sys.stderr)
        return None
    except UnicodeDecodeError as e:
        print(f"Error de codificación al leer {fname}: {e}", file=sys.stderr)
        return None
    except OSError as e:
        print(f"Error de E/S al leer {fname}: {e}", file=sys.stderr)
        return None


def process(filename: str) -> int:
    """Gets article's meta and publish the link in mastodon"""
    article = _read_article(filename)
    if article is None:
        return -1
    meta, body = article

    return 0 if publish(meta, body) else -1


def main() -> int:
    """Main function"""
    if len(sys.argv) != 2:
        print(f"Uso: {sys.argv[0]} <archivo.md>", file=sys.stderr)
        print("  Publica en Mastodon un enlace al artículo", file=sys.stderr)
        print("  Requiere variable de entorno ACCESS_TOKEN", file=sys.stderr)
        return -1

    if not ACCESS_TOKEN:
        print("Error: Variable de entorno ACCESS_TOKEN no configurada", file=sys.stderr)
        print("  Configurar con: export ACCESS_TOKEN='tu_token'", file=sys.stderr)
        return -1

    return process(sys.argv[1])


if __name__ == "__main__":
    sys.exit(main())
