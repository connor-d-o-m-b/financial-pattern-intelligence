"""Package the existing Python app as a static GitHub Pages artifact."""

import argparse
import json
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]


def build(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)

    source = ROOT / "src"
    files = {
        path.relative_to(source).as_posix(): path.read_text(encoding="utf-8")
        for path in sorted((source / "fpi").glob("*.py"))
    }
    files["streamlit_app.py"] = (ROOT / "app" / "streamlit_app.py").read_text(encoding="utf-8")
    files[".streamlit/config.toml"] = (ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8")

    (output / "app.json").write_text(json.dumps(files, ensure_ascii=False), encoding="utf-8")
    copyfile(ROOT / "public" / "index.html", output / "classic.html")
    copyfile(ROOT / "public" / "preview.png", output / "preview.png")
    template = (ROOT / "public" / "terminal.html").read_text(encoding="utf-8")
    for name in ("terminal.css", "series.json", "model.js", "share.js", "explain.js", "lessons.js", "terminal.js"):
        template = template.replace("{{" + name + "}}", (ROOT / "public" / name).read_text(encoding="utf-8"))
    (output / "index.html").write_text(template, encoding="utf-8")
    copyfile(ROOT / "LICENSE", output / "LICENSE")
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Directory for the generated static website.")
    build(parser.parse_args().output)
