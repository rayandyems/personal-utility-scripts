import os

# --- CONFIGURATION ---
TARGET_FOLDER = r"C:\Users\YourName\Documents\ECE_Reviewers"
TOPIC = "Differential Calculus"
START_NUMBER = 1
ZERO_PAD = 3  # e.g., 3 -> 001 Differential Calculus.png
# ---------------------

def batch_rename(folder_path, topic, start_num, pad):
    if not os.path.isdir(folder_path):
        print(f"Folder not found: {folder_path}")
        return

    files = sorted(
        [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
    )

    if not files:
        print("No files found to rename.")
        return

    # Two-pass rename prevents filename collisions if target names already exist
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

    print(f"\nSuccess! Renamed {len(temp_files)} files in {folder_path}")

if __name__ == "__main__":
    batch_rename(TARGET_FOLDER, TOPIC, START_NUMBER, ZERO_PAD)
