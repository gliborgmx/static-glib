#!/usr/bin/env python3
"""
Script to create new articles for Zola static site.
Generates a slug with timestamp and random number, creates the article
as <slug>/index.md (so Zola colocated assets work), and opens the file
in the default editor.
"""

import re
import os
import sys
import datetime
import random
import subprocess
import argparse
import getpass
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

try:
    import dateutil.parser

    DATEUTIL_AVAILABLE = True
except ImportError:
    DATEUTIL_AVAILABLE = False

# Allowed tema values
ALLOWED_TEMAS = [
    "anuncios",
    "articulos",
    "educacion",
    "noticias",
    "glib",
    "preguntas",
    "seguridad",
]


def get_default_author():
    """Get the user's full name from Git configuration."""
    try:
        # Try to get the name from Git configuration
        result = subprocess.run(
            ["git", "config", "--get", "user.name"],
            capture_output=True,
            text=True,
            check=False,  # Don't raise exception on non-zero exit
        )
        if result.returncode == 0 and result.stdout.strip():
            # Successfully got name from Git
            return result.stdout.strip()
    except (subprocess.SubprocessError, FileNotFoundError):
        # Git not installed or other error, fall back to OS method
        pass

    # Fallback to OS method if Git doesn't provide a name
    if sys.platform == "win32":
        # Windows: try to get full name from environment or use username
        full_name = os.getenv("USERNAME", getpass.getuser())
        return full_name
    # Unix-like systems (Linux, macOS)
    username = getpass.getuser()
    try:
        # Try to import pwd (not available on Windows)
        import pwd  # pylint: disable=import-outside-toplevel

        # Try to get GECOS field (full name)
        gecos = pwd.getpwnam(username).pw_gecos
        if gecos and "," in gecos:
            # GECOS often has comma-separated fields: full name,
            # office, etc.
            full_name = gecos.split(",")[0]
        else:
            full_name = gecos or username
        return full_name
    except (KeyError, AttributeError, ImportError):
        return username


def generate_filename():
    """
    Generate a 17-character filename: YYYYMMDDHHMMSS + random 3-digit number.
    """
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    random_num = random.randint(100, 999)  # 3-digit random number
    return f"{timestamp}{random_num}.md"


def get_rfc3339_date(date_str=None):
    """
    Return an RFC3339 formatted date string.
    If date_str is provided, try to parse it.
    Otherwise, use current time in UTC.
    """
    if date_str is None:
        dt = datetime.datetime.now().astimezone()
    else:
        try:
            if DATEUTIL_AVAILABLE:
                dt = dateutil.parser.parse(date_str)
            else:
                # Fallback to datetime's strptime for common formats
                formats = [
                    "%Y-%m-%d",
                    "%Y-%m-%d %H:%M",
                    "%Y-%m-%d %H:%M:%S",
                    "%Y-%m-%dT%H:%M:%S",
                    "%Y-%m-%dT%H:%M:%SZ",
                ]
                dt = None
                for fmt in formats:
                    try:
                        dt = datetime.datetime.strptime(date_str, fmt)
                        break
                    except ValueError:
                        continue
                if dt is None:
                    raise ValueError(f"Could not parse date: {date_str}")

            # If no timezone info, assume UTC
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=datetime.timezone.utc)
        except Exception as e:  # pylint: disable=broad-exception-caught
            print(
                f"Couldn't parse '{date_str}': {e}. Using current time.",
                file=sys.stderr,
            )
            dt = datetime.datetime.now().astimezone()

    return dt.isoformat()


@dataclass
class Metadata:
    """Class for holding article's metadata"""

    title: str
    date: str
    draft: bool
    autor: str
    slug: str
    extra_fields: Optional[dict] = None
    tema: str = "articulos"


def create_front_matter(metadata: Metadata):
    """Create TOML front matter for Zola article."""
    # Format date according to RFC3339
    metadata.date = get_rfc3339_date(metadata.date)

    front_matter = "+++\n"

    # Required fields
    if metadata.title:
        front_matter += f'title = "{metadata.title}"\n'
    if metadata.slug:
        front_matter += f'slug = "{metadata.slug}"\n'
    front_matter += f'date = "{metadata.date}"\n'
    front_matter += f"draft = {str(metadata.draft).lower()}\n"

    front_matter += "[taxonomies]\n"

    # Author field (always included)
    if metadata.autor is None:
        metadata.autor = get_default_author()
    front_matter += f'autor = ["{metadata.autor}"]\n'

    # Tema field (required)
    if metadata.tema:
        front_matter += f'tema = ["{metadata.tema}"]\n'

    # Extra custom fields
    if metadata.extra_fields:
        front_matter += "[extra]\n"
        for key, value in metadata.extra_fields.items():
            if isinstance(value, str):
                front_matter += f'{key} = "{value}"\n'
            elif isinstance(value, bool):
                front_matter += f"{key} = {str(value).lower()}\n"
            elif isinstance(value, (int, float)):
                front_matter += f"{key} = {value}\n"
            elif isinstance(value, list):
                front_matter += f"{key} = [\n"
                for item in value:
                    front_matter += f'    "{item}",\n'
                front_matter += "]\n"

    front_matter += "+++\n\n"
    return front_matter


def open_in_editor(filepath):
    """Open the file in the default editor based on the platform."""
    if sys.platform == "win32":
        os.startfile(filepath)
    elif sys.platform == "darwin":  # macOS
        subprocess.run(["open", filepath], check=True)
    else:  # Linux and other Unix-like
        # Try to use xdg-open, or fall back to $EDITOR
        try:
            subprocess.run(["xdg-open", filepath], check=True)
        except FileNotFoundError:
            editor = os.environ.get("EDITOR", "vi")
            subprocess.run([editor, filepath], check=True)


def get_branch_name(title, slug):
    """Create branch name from title or slug"""
    if title:
        # Clean title for branch name: lowercase, replace spaces with hyphens,
        # remove special chars
        branch_name = re.sub(r"[^a-z0-9-]", "", title.lower().replace(" ", "-"))
        # Limit length
        return branch_name[:30]
    return f"article-{slug}"


def is_git_repository():
    """Check if we're in a git repository"""
    try:
        # Check if we're in a git repository
        subprocess.run(
            ["git", "rev-parse", "--git-dir"], check=True, capture_output=True
        )
    except FileNotFoundError:
        print(
            "Error: git no está instalado o no se encuentra en PATH.", file=sys.stderr
        )
        return False
    except subprocess.CalledProcessError:
        print("¡No se encuentra un repositorio Git!", file=sys.stderr)
        return False
    return True


def update_repositories():
    """Update branches of all repositories"""
    try:
        subprocess.run(["git", "remote", "update", "-p"], check=True)
    except subprocess.CalledProcessError:
        pass


def run_git_operations(title, slug):
    """Handle Git operations: stash, checkout main, pull, create new branch."""
    if not is_git_repository():
        return

    update_repositories()

    # Stash any uncommitted changes
    try:
        subprocess.run(
            ["git", "stash", "push", "-m", "Auto-stash by crear_articulo.py"],
            check=True,
            capture_output=True,
        )
    except subprocess.CalledProcessError:
        pass

    # Switch to main branch
    try:
        subprocess.run(["git", "checkout", "main"], check=True)
    except subprocess.CalledProcessError:
        print("  → Error al cambiar a main.", file=sys.stderr)
        return

    # Pull latest changes
    try:
        subprocess.run(["git", "pull"], check=True)
    except subprocess.CalledProcessError:
        print("  → Error al hacer pull. Continuando…", file=sys.stderr)

    branch_name = get_branch_name(title, slug)

    # Create and checkout new branch
    try:
        subprocess.run(["git", "checkout", "-b", branch_name], check=True)
    except subprocess.CalledProcessError:
        try:
            subprocess.run(["git", "checkout", branch_name], check=True)
        except subprocess.CalledProcessError:
            print(
                "  → No se pudo crear o cambiar a la rama. Continuando…",
                file=sys.stderr,
            )

    # Apply stash if there was one
    try:
        subprocess.run(["git", "stash", "pop"], check=True)
    except subprocess.CalledProcessError:
        pass


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Crear un artículo en GLiB")
    parser.add_argument("--title", "-t", help="Título de artículo")
    parser.add_argument("--date", "-d", help="Fecha de publicación (YYYY-MM-DD)")
    parser.add_argument(
        "--no-draft", action="store_true", help="Marcar artículo como no borrador"
    )
    parser.add_argument(
        "--author",
        "-a",
        default=None,
        help="Nombre del autor (por defecto el nombre en git)",
    )
    parser.add_argument(
        "--tema",
        "-T",
        required=True,
        choices=ALLOWED_TEMAS,
        help=f"Tema del artículo. Debe ser uno de: {', '.join(ALLOWED_TEMAS)}",
    )
    parser.add_argument(
        "--no-edit",
        action="store_true",
        help="No abrir el editor tras la creación del archivo",
    )
    parser.add_argument(
        "--output-dir",
        "-o",
        default="content",
        help="Directorio de artículos (default: content)",
    )
    parser.add_argument(
        "--no-git",
        action="store_true",
        help="Saltar operaciones Git (stash, checkout main, pull, crear rama)",
    )

    args = parser.parse_args()

    # Validate tema is in allowed list (argparse choices handles this, but we
    # can double-check)
    if args.tema not in ALLOWED_TEMAS:
        print(f"Error: El tema de ser uno de {ALLOWED_TEMAS}", file=sys.stderr)
        sys.exit(1)

    # Generate filename
    filename = generate_filename()
    slug = filename[:-3]  # Remove .md extension

    # Zola only handles colocated assets (images, etc.) for pages stored
    # as <slug>/index.md, so each article lives in its own directory.
    article_dir = Path(args.output_dir) / slug
    try:
        article_dir.mkdir(exist_ok=True, parents=True)
    except (PermissionError, OSError) as e:
        print(
            f"Error: No se pudo crear el directorio {article_dir}: {e}",
            file=sys.stderr,
        )
        sys.exit(1)
    filepath = article_dir / "index.md"

    # Check if file already exists (unlikely but possible)
    if filepath.exists():
        print(f"Error: El archivo {filepath} ya existe!", file=sys.stderr)
        sys.exit(1)

    # Run Git operations unless --no-git is specified
    if not args.no_git:
        run_git_operations(args.title, slug)

    # Create front matter
    front_matter = create_front_matter(
        Metadata(
            title=args.title,
            date=args.date,
            draft=not args.no_draft,
            autor=args.author,
            tema=args.tema,
            slug=slug,
        )
    )

    # Write the file
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(front_matter)
            f.write("\nComienza a escribir tu artículo desde aquí.\n")
    except IOError as e:
        print(f"Error: No se pudo escribir el archivo {filepath}: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Nuevo archivo creado: {filepath}")

    # Open in editor if requested
    if not args.no_edit:
        print("Abriendo texto en el editor por defecto…")
        open_in_editor(filepath)


if __name__ == "__main__":
    main()
