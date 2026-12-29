"""Check public content without printing potentially sensitive matches."""
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = re.compile(
    r"192\.168\.\d|10\.\d{1,3}\.\d{1,3}\.\d|172\.(?:1[6-9]|2\d|3[01])\.\d"
    r"|/(?:Users|home)/[\w.-]|private\s+Gitea"
    r"|BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY|sk-[a-zA-Z0-9_-]{20,}"
    r"|(?:gh[pousr]_|github_pat_)[\w]{20,}|AKIA[A-Z0-9]{16}"
    r"|[\w.+-]+@[\w.-]+\.[a-z]{2,}",
    re.IGNORECASE,
)
DASH = re.compile(r"[\u2013\u2014]")


def private_terms():
    path = os.getenv("STUDAYFM_SCRUB_FILE")
    if path is None:
        return []
    source = Path(path).resolve(strict=True)
    if source == ROOT or ROOT in source.parents or not source.is_file() or source.stat().st_nlink != 1:
        raise ValueError
    terms = [line.strip() for line in source.read_text(encoding="utf-8").splitlines()
             if line.strip()]
    if not terms:
        raise ValueError
    # A short standalone word must not reject a longer project brand.
    return [re.compile((r"\b" + re.escape(t) + r"\b") if len(t) <= 3 and t.isalpha()
                       else re.escape(t), re.I) for t in terms]


def check(data, terms):
    binary = b"\0" in data
    if binary:
        # Isolated bytes in compressed media are not metadata. Preserve
        # readable runs, including short terms inside longer tag values.
        data = b"\n".join(re.findall(rb"[\x20-\x7e]{7,}", data))
    text = data.decode("utf-8", "replace")
    if PRIVATE.search(text) or any(pattern.search(text) for pattern in terms):
        return "private marker"
    if not binary and DASH.search(text):
        return "typography"
    return None


def main():
    args = sys.argv[1:]
    if args not in ([], ["--require-private"]):
        raise ValueError
    terms = private_terms()
    if not terms and args:
        raise ValueError
    print("Scrub: generic checks" + (" + external terms" if terms else " only"))
    failed = False
    for base, dirs, files in os.walk(ROOT, onerror=raise_error):
        if Path(base) == ROOT and ".git" in dirs:
            dirs.remove(".git")
        for name in files + dirs:
            path = Path(base, name)
            relative = path.relative_to(ROOT)
            if path == ROOT / ".git":
                continue
            if check(os.fsencode(str(relative)), terms):
                print("Blocked path (redacted)")
                failed = True
                continue
            if path.is_symlink():
                data = os.fsencode(os.readlink(path))
            elif path.is_dir():
                continue
            elif path.is_file():
                data = path.read_bytes()
            else:
                raise ValueError
            issue = check(data, terms)
            if issue:
                print(f"{relative!s}: {issue} (content redacted)")
                failed = True
    if not failed:
        print("scrub OK")
    return int(failed)


def raise_error(error):
    raise error


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError):
        sys.exit("Scrub failed: check arguments, file access and external configuration.")
