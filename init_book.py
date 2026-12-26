"""Create missing book scaffolding beside this script. Register a local PDF or an official web edition."""
import argparse
import hashlib
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "Templates" / "Book"


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


EXCLUDED = {"templates", "inbox", "styles"}
STEMS = ("README", "Table-of-Contents", "Concepts",
         "Key-Insights", "Questions", "References", "Progress")


def books():
    for folder in ROOT.iterdir():
        if (folder.name.startswith(".") or folder.name.casefold() in EXCLUDED
                or folder.is_symlink() or not folder.is_dir()):
            continue
        readme = folder / "README.md"
        if readme.is_symlink():
            raise ValueError(f"Check source registration: {readme}")
        text = readme.read_text(encoding="utf-8") if readme.is_file() else ""
        progress = folder / "Progress.md"
        url = registered_url(text)
        if progress.is_file() and not progress.is_symlink():
            previous = registered_url(progress.read_text(encoding="utf-8"))
            if previous and url and web_key(previous) != web_key(url):
                raise ValueError(f"Conflicting sources in {readme} and {progress}")
            if previous and not url and readme.exists():
                raise ValueError(f"Missing [book] registration in {readme}")
            url = url or previous
        yield folder, text, url


def web_key(url):
    parts = urlsplit(url)
    if (parts.scheme not in ("https", "http") or not parts.hostname
            or parts.username is not None or parts.port == 0
            or re.search(r'[\s<>\\\x00-\x1f\x7f]', url)):
        raise ValueError("Expected an absolute HTTP(S) URL without credentials")
    port = parts.port or (443 if parts.scheme == "https" else 80)
    return parts.scheme, parts.hostname, port, parts.path or "/", parts.query, parts.fragment


def registered_url(text):
    # The book reference is distinct from publisher, sales and citation links.
    matches = re.findall(r"^\[book\]:[ \t]*<?(https?://[^\s>]+)>?[ \t]*$", text, re.M | re.I)
    if len(matches) > 1:
        raise ValueError("Ambiguous [book] source references")
    return matches[0] if matches else None


def check_web(book, url):
    key = web_key(url)
    for folder, text, registered in books():
        if folder != book:
            if registered and web_key(registered) == key:
                raise ValueError(f"Already registered: {folder}")
            continue
        if (any(p.suffix.lower() == ".pdf" for p in folder.iterdir())
                or re.search(r"SHA-256[：: ]+[`]?([\da-fA-F]{64})", text)):
            raise ValueError(f"PDF source conflict: {book}")
        if registered:
            if web_key(registered) != key:
                raise ValueError(f"Web source conflict: {registered} vs {url}")
        elif any(p.name != ".DS_Store" and not (p.name == "Chapters" and not any(p.iterdir()))
                 for p in folder.iterdir()):
            raise ValueError(f"Verify unregistered source before importing into {book}")


def web_files(files, book, url, accessed):
    # Keep navigation, notes, progress headings and the shared marker in the shared template.
    readme = book / "README.md"
    _, heading, navigation = files[readme].partition("## 导航")
    if not heading:
        raise ValueError("Missing navigation in README template")
    files[readme] = (
        f"# {book.name.replace('-', ' ')}\n\n"
        "- 来源类型：Web-native Book\n"
        "- 官方来源：[原书][book]\n"
        f"- 访问日期：{accessed}\n"
        "- 作者或编者：待核实\n"
        "- 版本、出版社与年份：待核实\n"
        "- 覆盖范围：待核实\n"
        "- 定位方式：章、演讲编号、小节标题及稳定链接。无锚点时补记节内段落序号。\n\n"
        f"{heading}{navigation.rstrip()}\n\n[book]: {url}\n"
    )
    toc = book / "Table-of-Contents.md"
    title = files[toc].partition("\n")[0]
    if not title.startswith("# ") or "scriptorium-toc" not in title:
        raise ValueError("Missing contents heading")
    title = title[2:].replace('class="scriptorium-toc"', 'class="scriptorium-toc toc-web"')
    files[toc] = f"# [{title}][contents]\n\n[contents]: {url}\n"
    progress = book / "Progress.md"
    files[progress] = (files[progress].split("<!--", 1)[0].rstrip()
                       .replace("上次更新：待记录", f"[官方来源][book]，访问日期：{accessed}")
                       .replace("章、节、页、段落或题号", "章、演讲、小节、段落")
                       + "\n\n按小节记录出处、访问日期、抄写、文字校对和视觉校对。初始化不计为抄写。\n"
                       + f"\n[book]: {url}\n")
    for path in files:
        if path not in (readme, toc, progress, book / "Concepts.md"):
            files[path] = files[path].split("<!--", 1)[0].rstrip() + "\n"


def check_pdf(book, source):
    title = book.name.replace("’", "").replace("'", "")
    acronym = "".join(word[0].upper() for word in re.findall(r"[^\W_]+", title))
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
    for folder, text, registered in books():
        readme = folder / "README.md"
        if folder == book and (registered or "来源类型：Web-native Book" in text):
            raise ValueError(f"Web source conflict: {readme}")
        if text:
            recorded = re.findall(r"SHA-256[：: ]+[`]?([\da-fA-F]{64})", text)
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
    return existing, target, checksum


def initialize(name, source=None, *, web=None, accessed=None):
    """Create missing files only. The caller verifies the official edition and its coverage."""
    if (source is None) == (web is None):
        raise ValueError("Provide exactly one PDF path or --web URL")
    if accessed is not None and web is None:
        raise ValueError("--accessed requires --web")
    if (not name or "\x00" in name or name.startswith((".", "-")) or name.endswith("-")
            or any(c.isspace() or c in "/\\:" for c in name)
            or name.casefold() in EXCLUDED):
        raise ValueError("Expected one hyphenated book directory name")
    book = ROOT / name
    folders = [book, book / "Chapters"]
    files = {book / f"{stem}.md": (TEMPLATE / f"{stem}.md").read_text(encoding="utf-8")
             for stem in STEMS}
    if not (TEMPLATE / "Chapters").is_dir():
        raise ValueError("Missing book template")
    for path in [*folders, *files]:
        expected_type = path.is_dir if path in folders else path.is_file
        if path.is_symlink() or (path.exists() and not expected_type()):
            raise ValueError(f"Conflicting path: {path}")
    # Never create a parallel, empty index alongside unmigrated notes.
    for legacy in ("Definitions.md", "Theorems.md"):
        path = book / legacy
        if path.is_symlink() or path.exists():
            raise ValueError(f"Review and migrate {path} to Concepts.md before initialization")
    if web is not None:
        check_web(book, web)
        day = date.fromisoformat(accessed) if accessed is not None else date.today()
        if accessed is not None and day.isoformat() != accessed:
            raise ValueError("Expected YYYY-MM-DD for --accessed")
        web_files(files, book, web, day.isoformat())
        print("Web source", web)
    else:
        source = Path(source).expanduser()
        existing, target, checksum = check_pdf(book, source)

    for folder in folders:
        if not folder.exists():
            folder.mkdir()
            print("Created", folder.relative_to(ROOT))
    if web is None:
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
                output.write(data.encode("utf-8"))
        except FileExistsError:
            continue
        print("Created", path.relative_to(ROOT))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("name", metavar="BOOK-DIRECTORY")
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("pdf", nargs="?", metavar="SOURCE-PDF")
    sources.add_argument("--web", metavar="URL", help="Verified official web edition (no download)")
    parser.add_argument("--accessed", metavar="YYYY-MM-DD", help="Web access date (default today)")
    args = parser.parse_args()
    try:
        initialize(args.name, args.pdf, web=args.web, accessed=args.accessed)
    except (ValueError, OSError) as error:
        sys.exit(str(error))
