from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).parent
PAGES = sorted(
    ROOT.glob("batch*.png"),
    key=lambda path: int(re.search(r"-(\d+)\.png$", path.name).group(1)),
)

for sheet_index, start in enumerate(range(0, len(PAGES), 12), start=1):
    subset = PAGES[start : start + 12]
    canvas = Image.new("RGB", (1200, 1260), "#d7dce2")
    draw = ImageDraw.Draw(canvas)
    for index, page_path in enumerate(subset):
        page = Image.open(page_path).convert("RGB")
        page.thumbnail((270, 350))
        col = index % 4
        row = index // 4
        x = 20 + col * 295
        y = 40 + row * 405
        canvas.paste(page, (x, y))
        page_number = int(re.search(r"-(\d+)\.png$", page_path.name).group(1))
        draw.text((x, y - 24), f"Pagina {page_number}", fill="#111827")
    canvas.save(ROOT / f"contact_sheet_{sheet_index}.png", quality=92)
