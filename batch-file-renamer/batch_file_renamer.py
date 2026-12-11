"""Interactive batch file renamer ordered by Date Modified."""

import os

# --- DEFAULTS ---
START_NUMBER = 1
ZERO_PAD = 3  # e.g., 3 -> 001 Differential Calculus.png
# ----------------

_INVALID_WIN_CHARS = set('<>:"/\\|?*')
_RESERVED_WIN_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def _prompt_text(prompt: str) -> str:
    """Prompt for a required string, stripping surrounding quotes."""
    while True:
        raw = input(f"{prompt}: ").strip().strip('"').strip("'")
        if raw:
            return raw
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
        raise ValueError("Target filename cannot be empty.")

    if any(ch in _INVALID_WIN_CHARS or ord(ch) < 32 for ch in filename):
        raise ValueError(f"Filename contains invalid Windows characters: {filename!r}")

    if filename.endswith((" ", ".")):
        raise ValueError(f"Filename cannot end with a space or dot: {filename!r}")

    stem = os.path.splitext(filename)[0].rstrip(" .")
    if not stem:
        raise ValueError(f"Filename stem cannot be empty: {filename!r}")

    if stem.upper() in _RESERVED_WIN_NAMES:
        raise ValueError(f"Filename uses a reserved Windows device name: {filename!r}")


def batch_rename(
    folder_path: str,
    topic: str,
    start_num: int,
    pad: int,
    dry_run: bool = False,
    newest_first: bool = False,
) -> None:
    """Sort files in a directory and rename them sequentially as 'XXX Topic'.

    Args:
        folder_path: Target directory containing files to rename.
        topic: Topic label appended after the zero-padded number.
        start_num: Starting sequence number (must be non-negative).
        pad: Minimum width for zero-padding sequence numbers (must be non-negative).
        dry_run: If True, print planned renames without modifying files.

    Raises:
        FileNotFoundError: If ``folder_path`` does not exist or is not a directory.
        ValueError: If ``start_num`` or ``pad`` is negative, or if ``topic``
            produces an invalid Windows filename.
    """
    if start_num < 0:
        raise ValueError(f"Starting number must be non-negative, got {start_num}")
    if pad < 0:
        raise ValueError(f"Zero-padding width must be non-negative, got {pad}")

    if not os.path.isdir(folder_path):
        raise FileNotFoundError(f"Target folder does not exist: {folder_path}")

    # Validate topic upfront so invalid characters fail even on an empty folder.
    _validate_windows_filename(f"{str(start_num).zfill(pad)} {topic}".strip() or "check")

    files = sorted(
    (
        f for f in os.listdir(folder_path)
        if os.path.isfile(os.path.join(folder_path, f))
    ),
    key=lambda f: (os.path.getmtime(os.path.join(folder_path, f)), f),
    reverse=newest_first,
    )

    if not files:
        print("No files found to rename.")
        return

    planned_renames: list[tuple[str, str]] = []
    for offset, filename in enumerate(files):
        ext = os.path.splitext(filename)[1]
        new_number = str(start_num + offset).zfill(pad)
        base_name = f"{new_number} {topic}".strip()
        new_name = f"{base_name}{ext}"
        _validate_windows_filename(new_name)
        planned_renames.append((filename, new_name))

    if dry_run:
        for old_name, new_name in planned_renames:
            print(f"[DRY RUN] {old_name} -> {new_name}")
        print(f"\n[DRY RUN] Would rename {len(planned_renames)} file(s) in {folder_path}")
        return

    # Two-pass rename prevents filename collisions if target names already exist.
    temp_files: list[tuple[str, str]] = []
    for idx, (filename, new_name) in enumerate(planned_renames):
        temp_name = f"__tmp_{idx}_{filename}"
        os.rename(
            os.path.join(folder_path, filename),
            os.path.join(folder_path, temp_name),
        )
        temp_files.append((temp_name, new_name))

    for temp_name, new_name in temp_files:
        os.rename(
            os.path.join(folder_path, temp_name),
            os.path.join(folder_path, new_name),
        )
        print(f"Renamed -> {new_name}")

    print(f"\nSuccess! Renamed {len(temp_files)} file(s) in {folder_path}")


if __name__ == "__main__":
    print("=== Batch File Renamer ===")
    target_folder = _prompt_text("Target folder")
    topic = _prompt_text("Topic")
    newest_first = _prompt_bool("Newest file first?", default=False)
    dry_run = _prompt_bool("Dry run (preview only)?", default=True)

    print()
    batch_rename(
        target_folder,
        topic,
        START_NUMBER,
        ZERO_PAD,
        dry_run=dry_run,
        newest_first=newest_first,
    )
