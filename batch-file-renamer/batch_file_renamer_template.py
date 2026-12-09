import argparse
import os

def batch_rename(folder_path: str, topic: str, start_num: int, pad: int) -> None:
    if not os.path.isdir(folder_path):
        raise FileNotFoundError(f"Target folder does not exist: {folder_path}")

    files = sorted(
        [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
    )

    if not files:
        print("No files found to rename.")
        return

    temp_files = []
    for idx, filename in enumerate(files):
        ext = os.path.splitext(filename)[1]
        temp_name = f"__tmp_{idx}_{filename}"
        os.rename(
            os.path.join(folder_path, filename),
            os.path.join(folder_path, temp_name)
        )
        temp_files.append((temp_name, ext))

    for offset, (temp_name, ext) in enumerate(temp_files):
        new_number = str(start_num + offset).zfill(pad)
        base_name = f"{new_number} {topic}".strip()
        new_name = f"{base_name}{ext}"
        os.rename(
            os.path.join(folder_path, temp_name),
            os.path.join(folder_path, new_name)
        )
        print(f"Renamed -> {new_name}")

    print(f"Completed: {len(temp_files)} files renamed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch rename files as 'XXX Topic' in ascending order.")
    parser.add_argument("--folder", required=True, help="Target directory containing files")
    parser.add_argument("--topic", required=True, help="Topic label after the number (e.g., Differential Calculus)")
    parser.add_argument("--start", type=int, default=1, help="Starting sequence number")
    parser.add_argument("--pad", type=int, default=3, help="Zero-padding width")
    args = parser.parse_args()

    batch_rename(args.folder, args.topic, args.start, args.pad)
