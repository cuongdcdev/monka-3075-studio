"""Rebuild the app and assemble a portable copy of Studio with its source."""
from pathlib import Path
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / "MK3075-Studio.zip"


def main():
    subprocess.run([sys.executable, "-B", "source/build.py"], cwd=ROOT, check=True)
    files = [ROOT / name for name in (
        "README.md", "LICENSE", "MK3075.pyz", "Start MK3075.cmd", "Pet-Gallery.gif",
        ".gitignore", ".gitattributes",
    )]
    for folder, pattern in (("source", "*"), ("source/tests", "test_*.py"),
                            ("tools", "*.py"), ("docs/screenshots", "*.png")):
        files.extend(sorted(p for p in (ROOT / folder).glob(pattern)
                            if p.is_file() and (p.name == "OFL.txt" or p.suffix in
                            {".py", ".html", ".css", ".js", ".json", ".md", ".png", ".woff2"})))
    with ZipFile(ZIP, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, "MK3075-Studio/" + path.relative_to(ROOT).as_posix())
    with ZipFile(ZIP) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Corrupt entry {bad}")
    print(f"Created {ZIP.name} with {len(files)} files")


if __name__ == "__main__":
    main()
