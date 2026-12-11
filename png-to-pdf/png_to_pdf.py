"""Interactive image-to-PDF compiler supporting PNG, JPG, and JPEG."""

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


def _prompt_text(prompt: str, default: str | None = None) -> str:
    """Prompt for a string value, stripping surrounding quotes and applying defaults."""
    suffix = f" [{default}]" if default is not None else ""
    while True:
        raw = input(f"{prompt}{suffix}: ").strip().strip('"').strip("'")
        if raw:
            return raw
        if default is not None:
            return default
        print("Input cannot be empty. Please try again.")


def _prompt_bool(prompt: str, default: bool) -> bool:
    """Prompt for a yes/no boolean flag with a default fallback."""
    hint = "Y/n" if default else "y/N"
    while True:
        raw = input(f"{prompt} [{hint}]: ").strip().lower()
        if not raw:
            return default
        if raw in ("y", "yes", "true", "1"):
            return True
        if raw in ("n", "no", "false", "0"):
            return False
        print("Please enter y (yes) or n (no).")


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


def pngs_to_pdf(
    source_dir: str,
    dest_dir: str,
    output_name: str,
    extensions: tuple[str, ...] = (".png", ".jpg", ".jpeg"),
    dry_run: bool = False,
) -> None:
    """Merge matching image files in a directory into a single multi-page PDF.

    Args:
        source_dir: Directory containing source image files.
        dest_dir: Output directory where the compiled PDF will be saved.
        output_name: Output PDF filename (``.pdf`` is appended if omitted).
        extensions: Allowed file extensions to include (default: PNG, JPG, JPEG).
        dry_run: If True, print planned pages and destination without writing files.

    Raises:
        FileNotFoundError: If ``source_dir`` does not exist or is not a directory.
        ValueError: If ``output_name`` is invalid on Windows or ``extensions`` is empty.
    """
    if not os.path.isdir(source_dir):
        raise FileNotFoundError(f"Source folder does not exist: {source_dir}")

    normalized_exts = _normalize_extensions(extensions)

    output_name = output_name.strip()
    if not output_name:
        raise ValueError("Output PDF filename cannot be empty.")
    if not output_name.lower().endswith(".pdf"):
        output_name += ".pdf"
    if not output_name[:-4].strip(" ."):
        raise ValueError("Output PDF filename must include a name before '.pdf'.")
    _validate_windows_filename(output_name)

    output_path = os.path.join(dest_dir, output_name)

    image_files = sorted(
        f for f in os.listdir(source_dir)
        if f.lower().endswith(normalized_exts) and os.path.isfile(os.path.join(source_dir, f))
    )

    if not image_files:
        print(
            f"No matching image files ({', '.join(normalized_exts)}) found in: {source_dir}"
        )
        return

    if dry_run:
        for index, filename in enumerate(image_files, start=1):
            file_path = os.path.join(source_dir, filename)
            with Image.open(file_path) as img:
                oriented = ImageOps.exif_transpose(img)
                print(
                    f"[DRY RUN] Page {index}: {filename} ({oriented.width}x{oriented.height})"
                )
        print(f"\n[DRY RUN] Would create: {output_path} ({len(image_files)} pages)")
        return

    os.makedirs(dest_dir, exist_ok=True)

    pages: list[Image.Image] = []
    for filename in image_files:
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
    print("=== Image to PDF Compiler ===")
    source_folder = _prompt_text("Source folder")
    dest_folder = _prompt_text("Destination folder", default=source_folder)
    output_name = _prompt_text("Output PDF filename")
    raw_extensions = _prompt_text(
        "Extensions (comma-separated)", default=".png,.jpg,.jpeg"
    )
    dry_run = _prompt_bool("Dry run (preview only)?", default=True)

    ext_tuple = tuple(part for part in raw_extensions.split(","))
    print()
    pngs_to_pdf(
        source_folder,
        dest_folder,
        output_name,
        extensions=ext_tuple,
        dry_run=dry_run,
    )
