"""PNG-to-PDF compiler using a direct configuration block."""

import os

from PIL import Image

# --- CONFIGURATION ---
SOURCE_FOLDER = r"C:\Users\YourName\Documents\ECE_Reviewers"
DEST_FOLDER = r"C:\Users\YourName\Documents\Compiled_PDFs"
PDF_FILENAME = "001 Differential Calculus.pdf"
DRY_RUN = False
# ---------------------


def _to_rgb_page(img: Image.Image) -> Image.Image:
    """Convert a Pillow image into an independent RGB page for PDF export.

    Args:
        img: Source Pillow image object.

    Returns:
        An RGB-mode Pillow image with alpha channels composited onto white.
    """
    if img.mode in ("RGBA", "LA", "P"):
        # PDF export does not support alpha channels directly; flatten onto white.
        bg = Image.new("RGB", img.size, (255, 255, 255))
        converted = img.convert("RGBA")
        bg.paste(converted, mask=converted.split()[3])
        return bg

    return img.convert("RGB")


def pngs_to_pdf(
    source_dir: str,
    dest_dir: str,
    output_name: str,
    dry_run: bool = False,
) -> None:
    """Merge all PNG files in a directory into a single multi-page PDF.

    Args:
        source_dir: Directory containing source ``.png`` files.
        dest_dir: Output directory where the compiled PDF will be saved.
        output_name: Output PDF filename (``.pdf`` is appended if omitted).
        dry_run: If True, print planned pages and destination without writing files.

    Raises:
        FileNotFoundError: If ``source_dir`` does not exist or is not a directory.
    """
    if not os.path.isdir(source_dir):
        raise FileNotFoundError(f"Source folder does not exist: {source_dir}")

    if not output_name.lower().endswith(".pdf"):
        output_name += ".pdf"

    output_path = os.path.join(dest_dir, output_name)

    png_files = sorted(
        f for f in os.listdir(source_dir)
        if f.lower().endswith(".png") and os.path.isfile(os.path.join(source_dir, f))
    )

    if not png_files:
        print(f"No PNG files found in: {source_dir}")
        return

    if dry_run:
        for index, filename in enumerate(png_files, start=1):
            file_path = os.path.join(source_dir, filename)
            with Image.open(file_path) as img:
                print(f"[DRY RUN] Page {index}: {filename} ({img.width}x{img.height})")
        print(f"\n[DRY RUN] Would create: {output_path} ({len(png_files)} pages)")
        return

    os.makedirs(dest_dir, exist_ok=True)

    pages: list[Image.Image] = []
    for filename in png_files:
        file_path = os.path.join(source_dir, filename)
        with Image.open(file_path) as img:
            page = _to_rgb_page(img)
            pages.append(page)
            print(f"Added: {filename} ({page.width}x{page.height})")

    pages[0].save(
        output_path,
        "PDF",
        resolution=100.0,
        save_all=True,
        append_images=pages[1:],
    )
    print(f"\nSuccess! Created: {output_path} ({len(pages)} pages)")


if __name__ == "__main__":
    pngs_to_pdf(SOURCE_FOLDER, DEST_FOLDER, PDF_FILENAME, dry_run=DRY_RUN)
