"""Reusable CLI utility for merging PNG, JPG, and JPEG images into a single PDF."""

import argparse
import os

from PIL import Image, ImageOps

_INVALID_WIN_CHARS = set('<>:"/\\|?*')
_RESERVED_WIN_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def _validate_windows_filename(filename: str) -> None:
    """Validate that a filename does not violate Windows naming rules.

    Args:
        filename: Candidate filename (without directory components).

    Raises:
        ValueError: If ``filename`` is empty, contains invalid characters,
            ends with a dot or space, or uses a reserved Windows device name.
    """
    if not filename or not filename.strip():
        raise ValueError("Output PDF filename cannot be empty.")

    if any(ch in _INVALID_WIN_CHARS or ord(ch) < 32 for ch in filename):
        raise ValueError(f"Filename contains invalid Windows characters: {filename!r}")

    if filename.endswith((" ", ".")):
        raise ValueError(f"Filename cannot end with a space or dot: {filename!r}")

    stem = os.path.splitext(filename)[0].rstrip(" .")
    if not stem:
        raise ValueError(f"Filename stem cannot be empty: {filename!r}")

    if stem.upper() in _RESERVED_WIN_NAMES:
        raise ValueError(f"Filename uses a reserved Windows device name: {filename!r}")


def _normalize_extensions(extensions: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    """Normalize file extensions to lowercase with a leading dot.

    Args:
        extensions: Sequence of image extensions (e.g., ``('.png', '.jpg')``).

    Returns:
        Deduplicated tuple of normalized lowercase extensions.

    Raises:
        ValueError: If no valid extensions are provided.
    """
    normalized: list[str] = []
    for ext in extensions:
        cleaned = ext.strip().lower()
        if not cleaned:
            continue
        if not cleaned.startswith("."):
            cleaned = f".{cleaned}"
        if cleaned not in normalized:
            normalized.append(cleaned)

    if not normalized:
        raise ValueError("At least one image file extension must be provided.")

    return tuple(normalized)


def _to_rgb_page(img: Image.Image) -> Image.Image:
    """Convert a Pillow image into an independent RGB page for PDF export.

    Args:
        img: Source Pillow image object.

    Returns:
        An RGB-mode Pillow image with EXIF orientation applied and alpha
        channels composited onto white.
    """
    # Respect camera/scanner EXIF orientation before exporting PDF pages.
    transposed = ImageOps.exif_transpose(img)
    if transposed.mode in ("RGBA", "LA", "P"):
        # PDF export does not support alpha channels directly; flatten onto white.
        bg = Image.new("RGB", transposed.size, (255, 255, 255))
        converted = transposed.convert("RGBA")
        bg.paste(converted, mask=converted.split()[3])
        return bg

    return transposed.convert("RGB")


def convert_pngs_to_pdf(
    source_dir: str,
    dest_dir: str,
    pdf_name: str,
    extensions: tuple[str, ...] = (".png", ".jpg", ".jpeg"),
    dry_run: bool = False,
) -> None:
    """Merge matching image files in a directory into a single multi-page PDF.

    Args:
        source_dir: Directory containing source image files.
        dest_dir: Output directory where the compiled PDF will be saved.
        pdf_name: Output PDF filename (``.pdf`` is appended if omitted).
        extensions: Allowed file extensions to include (default: PNG, JPG, JPEG).
        dry_run: If True, print planned pages and destination without writing files.

    Raises:
        FileNotFoundError: If ``source_dir`` does not exist or is not a directory.
        ValueError: If ``pdf_name`` is invalid on Windows or ``extensions`` is empty.
    """
    if not os.path.isdir(source_dir):
        raise FileNotFoundError(f"Source folder does not exist: {source_dir}")

    normalized_exts = _normalize_extensions(extensions)

    pdf_name = pdf_name.strip()
    if not pdf_name:
        raise ValueError("Output PDF filename cannot be empty.")
    if not pdf_name.lower().endswith(".pdf"):
        pdf_name += ".pdf"
    if not pdf_name[:-4].strip(" ."):
        raise ValueError("Output PDF filename must include a name before '.pdf'.")
    _validate_windows_filename(pdf_name)

    output_path = os.path.join(dest_dir, pdf_name)

    files = sorted(
        f for f in os.listdir(source_dir)
        if f.lower().endswith(normalized_exts) and os.path.isfile(os.path.join(source_dir, f))
    )

    if not files:
        print(f"No matching image files ({', '.join(normalized_exts)}) found.")
        return

    if dry_run:
        for index, file in enumerate(files, start=1):
            full_path = os.path.join(source_dir, file)
            with Image.open(full_path) as img:
                oriented = ImageOps.exif_transpose(img)
                print(
                    f"[DRY RUN] Page {index}: {file} ({oriented.width}x{oriented.height})"
                )
        print(f"[DRY RUN] Would save {len(files)} pages to {output_path}")
        return

    os.makedirs(dest_dir, exist_ok=True)

    pages: list[Image.Image] = []
    for file in files:
        full_path = os.path.join(source_dir, file)
        with Image.open(full_path) as img:
            pages.append(_to_rgb_page(img))

    pages[0].save(
        output_path,
        "PDF",
        resolution=100.0,
        save_all=True,
        append_images=pages[1:],
    )
    print(f"Saved {len(pages)} pages to {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert PNG, JPG, and JPEG images in a folder to a single PDF."
    )
    parser.add_argument(
        "--source", required=True, help="Path to source folder containing images"
    )
    parser.add_argument(
        "--dest", required=True, help="Path to destination folder for the PDF"
    )
    parser.add_argument("--name", required=True, help="Output PDF filename")
    parser.add_argument(
        "--extensions",
        default=".png,.jpg,.jpeg",
        help="Comma-separated image extensions to include (default: .png,.jpg,.jpeg)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned PDF pages without creating directories or files",
    )
    args = parser.parse_args()

    ext_tuple = tuple(part for part in args.extensions.split(","))
    convert_pngs_to_pdf(
        args.source,
        args.dest,
        args.name,
        extensions=ext_tuple,
        dry_run=args.dry_run,
    )
