"""Entry point: loads settings, prepares the sorted folders and runs the sorter."""
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def load_json(name: str) -> dict:
    return json.loads((BASE_DIR / name).read_text(encoding="utf-8"))


def load_config(local_name: str, default_name: str) -> dict:
    """Load *_local.json if it exists, otherwise fall back to the template."""
    local = BASE_DIR / local_name
    if local.exists():
        return load_json(local_name)
    print(f"{local_name} not found, using {default_name}")
    return load_json(default_name)


def prepare_folders(sorted_dir: Path, folders: dict[str, str]) -> None:
    """Create missing folders; existing ones are kept and only their description is used."""
    for name in folders:
        folder = sorted_dir / name
        if folder.exists():
            print(f"Folder {name} already exists, only its description is updated")
        else:
            folder.mkdir(parents=True)
            print(f"Created folder {name}")


def main() -> None:
    settings = {**load_json("settings.json"), **load_config("settings_local.json", "settings.json")}
    folders = load_config("folders_local.json", "folders.json")

    unsorted_dir = Path(settings["unsorted_photos_folder"]).expanduser()
    sorted_dir = Path(settings["sorted_photos_folder"]).expanduser()

    if not unsorted_dir.is_dir():
        sys.exit(f"Unsorted photos folder not found: {unsorted_dir}")
    sorted_dir.mkdir(parents=True, exist_ok=True)

    prepare_folders(sorted_dir, folders)

    # Import the model here so heavy libraries are not loaded when the settings are wrong
    from src.model import PhotoSorter

    PhotoSorter(settings, folders).run()


if __name__ == "__main__":
    main()
