"""Create missing book scaffolding beside this script. Never move a source PDF."""
import hashlib
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "Templates" / "Book"


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def initialize(name, source):
    if (not name or name.startswith((".", "-")) or name.endswith("-")
            or any(c.isspace() or c in "/\\:" for c in name)
            or name.casefold() in {"templates", "book-title", "inbox", "styles"}):
        raise ValueError("Expected one hyphenated book directory name")
    book = ROOT / name
    folders = [book, book / "Chapters"]
    names = ("README", "Table-of-Contents", "Definitions", "Theorems",
             "Key-Insights", "Questions", "References", "Progress")
    files = {book / f"{stem}.md": (TEMPLATE / f"{stem}.md").read_bytes()
             for stem in names}
    if not (TEMPLATE / "Chapters").is_dir():
        raise ValueError("Missing book template")
    for path in [*folders, *files]:
        expected_type = path.is_dir if path in folders else path.is_file
        if path.is_symlink() or (path.exists() and not expected_type()):
            raise ValueError(f"Conflicting path: {path}")
    acronym = "".join(word[0].upper() for word in re.findall(r"[^\W_]+", name.replace("’", "").replace("'", "")))
    if not acronym or not source.is_file():
        raise ValueError("Missing PDF or book acronym")
    with source.open("rb") as stream:
        if b"%PDF-" not in stream.read(1024):
            raise ValueError("Invalid PDF header")
    checksum = digest(source)
    print("SHA-256", checksum)
    target = book / f"{acronym} Source.pdf"
    if target.is_symlink():
        raise ValueError(f"Conflicting path: {target}")
    existing = []
    for folder in ROOT.iterdir():
        if folder.is_symlink() or not folder.is_dir() or folder.name.casefold() in {
            "templates", "book-title", "inbox"
        } or folder.name.startswith("."):
            continue
        readme = folder / "README.md"
        if readme.is_file() and not readme.is_symlink():
            recorded = re.findall(r"SHA-256[：: ]+[`]?([\da-fA-F]{64})", readme.read_text())
            if folder == book and any(h.lower() != checksum for h in recorded):
                raise ValueError(f"Recorded checksum conflict: {readme}")
            if folder != book and checksum in [h.lower() for h in recorded]:
                raise ValueError(f"Already registered: {readme}")
        for pdf in folder.glob("*"):
            if pdf.suffix.lower() != ".pdf":
                continue
            if pdf.is_symlink() or not pdf.is_file():
                raise ValueError(f"Check PDF path: {pdf}")
            if digest(pdf) == checksum:
                if folder != book:
                    raise ValueError(f"Already imported: {pdf}")
                existing.append(pdf)
            elif folder == book:
                raise ValueError(f"Different PDF in target: {pdf}")
    if len(existing) > 1:
        raise ValueError(f"Multiple copies: {existing}")
    for folder in folders:
        if not folder.exists():
            folder.mkdir()
            print("Created", folder.relative_to(ROOT))
    if not existing:
        with source.open("rb") as incoming, target.open("xb") as output:
            shutil.copyfileobj(incoming, output)
        if digest(target) != checksum or digest(source) != checksum:
            raise ValueError(f"Copy verification failed: {target}")
        print("Imported", target.relative_to(ROOT))
    else:
        print("Reusing", existing[0].relative_to(ROOT))
    for path, data in files.items():
        try:
            with path.open("xb") as output:
                output.write(data)
        except FileExistsError:
            continue
        print("Created", path.relative_to(ROOT))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 init_book.py BOOK-DIRECTORY SOURCE-PDF")
    try:
        initialize(sys.argv[1], Path(sys.argv[2]).expanduser())
    except (ValueError, OSError) as error:
        sys.exit(str(error))
