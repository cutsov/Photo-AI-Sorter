from pathlib import Path
from PIL import Image
import torch
from transformers import CLIPProcessor, CLIPModel

# import settings
from settings_local import unsorted_photos_folder, sorted_photos_folder


device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Device: {device}")
