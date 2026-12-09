"""Batch file renamer using a direct configuration block."""

import os

# --- CONFIGURATION ---
TARGET_FOLDER = r"C:\Users\YourName\Documents\ECE_Reviewers"
TOPIC = "Differential Calculus"
START_NUMBER = 1
ZERO_PAD = 3  # e.g., 3 -> 001 Differential Calculus.png
DRY_RUN = False
# ---------------------


def batch_rename(
    folder_path: str,
    topic: str,
    start_num: int,
    pad: int,
    dry_run: bool = False,
) -> None:
    """Sort files in a directory and rename them sequentially as 'XXX Topic'.

    Args:
        folder_path: Target directory containing files to rename.
        topic: Topic label appended after the zero-padded number.
        start_num: Starting sequence number.
        pad: Minimum width for zero-padding sequence numbers.
        dry_run: If True, print planned renames without modifying files.

    Raises:
        FileNotFoundError: If ``folder_path`` does not exist or is not a directory.
    """
    if not os.path.isdir(folder_path):
        raise FileNotFoundError(f"Target folder does not exist: {folder_path}")

    files = sorted(
        f for f in os.listdir(folder_path)
        if os.path.isfile(os.path.join(folder_path, f))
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
    batch_rename(TARGET_FOLDER, TOPIC, START_NUMBER, ZERO_PAD, dry_run=DRY_RUN)
