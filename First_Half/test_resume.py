from pathlib import Path
import pymupdf
from task_1 import read_resume

test_dir = Path(__file__).parent / "test_files"
test_dir.mkdir(exist_ok=True)

# Create empty PDF
with pymupdf.open() as doc:
    doc.new_page()
    doc.save(str(test_dir / "empty.pdf"))

# Create image-only PDF to simulate a scanned resume
with pymupdf.open() as source:
    page = source.new_page()
    page.insert_text((50, 50), "Sample scanned resume")
    pix = page.get_pixmap()

    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_image(page.rect, pixmap=pix)
        doc.save(str(test_dir / "scanned.pdf"))

# Create empty TXT
(test_dir / "empty.txt").write_text("", encoding="utf-8")

# Test error handling
for path in sorted(test_dir.iterdir()):
    try:
        text = read_resume(path)
        print(f"{path.name}: {text}")
    except Exception as e:
        print(f"{path.name}: Error - {e}")