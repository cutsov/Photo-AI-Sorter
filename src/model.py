import shutil
from pathlib import Path

import torch
from PIL import Image, UnidentifiedImageError
from transformers import CLIPModel, CLIPProcessor

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".gif"}


def as_tensor(features) -> torch.Tensor:
    """transformers 5.x returns an output object from get_*_features; older versions return a tensor."""
    return features if torch.is_tensor(features) else features.pooler_output


def unique_path(path: Path) -> Path:
    """If the file already exists, add a _1, _2, ... suffix."""
    if not path.exists():
        return path
    i = 1
    while True:
        candidate = path.with_name(f"{path.stem}_{i}{path.suffix}")
        if not candidate.exists():
            return candidate
        i += 1


class PhotoSorter:
    def __init__(self, settings: dict, folders: dict[str, str]):
        self.settings = settings
        self.folders = folders
        self.names = list(folders)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Loading model {settings['model_name']} ({self.device})...")
        self.model = CLIPModel.from_pretrained(settings["model_name"]).to(self.device).eval()
        self.processor = CLIPProcessor.from_pretrained(settings["model_name"])

        # Compute the text embeddings of the folder descriptions once
        text_inputs = self.processor(
            text=[folders[n] for n in self.names],
            return_tensors="pt", padding=True, truncation=True,
        ).to(self.device)
        with torch.no_grad():
            text_emb = as_tensor(self.model.get_text_features(**text_inputs))
        self.text_emb = text_emb / text_emb.norm(dim=-1, keepdim=True)

    def classify(self, image_path: Path) -> tuple[str, float]:
        """Return (folder name, confidence in 0..1)."""
        image = Image.open(image_path).convert("RGB")
        inputs = self.processor(images=image, return_tensors="pt").to(self.device)
        with torch.no_grad():
            img_emb = as_tensor(self.model.get_image_features(**inputs))
            img_emb = img_emb / img_emb.norm(dim=-1, keepdim=True)
            logits = self.model.logit_scale.exp() * img_emb @ self.text_emb.T
            probs = logits.softmax(dim=-1)[0]
        idx = int(probs.argmax())
        return self.names[idx], float(probs[idx])

    def run(self) -> None:
        src_dir = Path(self.settings["unsorted_photos_folder"]).expanduser()
        dst_dir = Path(self.settings["sorted_photos_folder"]).expanduser()
        move = self.settings["move_files"]
        fallback = self.settings["fallback_folder"]
        min_conf = self.settings["min_confidence"]

        photos = sorted(p for p in src_dir.iterdir()
                        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS)
        print(f"Photos found: {len(photos)}")

        for photo in photos:
            try:
                folder, conf = self.classify(photo)
            except (UnidentifiedImageError, OSError) as e:
                print(f"[skipped] {photo.name}: {e}")
                continue

            if conf < min_conf:
                folder = fallback
            target_dir = dst_dir / folder
            target_dir.mkdir(parents=True, exist_ok=True)
            target = unique_path(target_dir / photo.name)

            (shutil.move if move else shutil.copy2)(photo, target)
            print(f"{photo.name} -> {folder} ({conf:.0%})")
