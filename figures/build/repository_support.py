"""Portable output serialization and font selection for the figure notebooks."""
import json
from pathlib import Path


def write_json(path, value):
    def convert(obj):
        if isinstance(obj, dict):
            return {str(k): convert(v) for k, v in obj.items()}
        if isinstance(obj, (tuple, list)):
            return [convert(v) for v in obj]
        if hasattr(obj, "tolist"):
            return convert(obj.tolist())
        return obj
    Path(path).write_text(json.dumps(convert(value), indent=2, allow_nan=False) + "\n")


def publication_font(size, bold=False):
    from PIL import ImageFont
    from matplotlib import font_manager
    prop = font_manager.FontProperties(family=["Arial", "DejaVu Sans"], weight="bold" if bold else "normal")
    return ImageFont.truetype(font_manager.findfont(prop), size)
