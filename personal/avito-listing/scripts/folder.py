"""Read or set the user's local Avito output folder."""
import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

config = Path.home() / ".config" / "avito-listing" / "settings.json"
parser = argparse.ArgumentParser()
parser.add_argument("--set", type=Path, metavar="FOLDER")
args = parser.parse_args()
if args.set is not None:
    folder = args.set.expanduser()
    if not folder.is_absolute() or not folder.is_dir():
        parser.error("Укажите полный путь к существующей папке")
    folder = folder.resolve()
    with NamedTemporaryFile(dir=folder):
        pass
    config.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=config.parent, encoding="utf-8", delete=False) as f:
        json.dump({"folder": str(folder)}, f, ensure_ascii=False)
    Path(f.name).replace(config)
elif not config.exists():
    print("NOT_SET")
    raise SystemExit
else:
    folder = Path(json.loads(config.read_text(encoding="utf-8"))["folder"])
    if not folder.is_absolute() or not folder.is_dir():
        parser.error("Сохранённая папка недоступна")
print(folder)
