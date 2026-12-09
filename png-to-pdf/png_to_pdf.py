import os

from PIL import Image

# --- CONFIGURATION ---
SOURCE_FOLDER = r"C:\Users\YourName\Documents\ECE_Reviewers"
DEST_FOLDER = r"C:\Users\YourName\Documents\Compiled_PDFs"
PDF_FILENAME = "001 Differential Calculus.pdf"
# ---------------------

def pngs_to_pdf(source_dir, dest_dir, output_name):
    if not output_name.lower().endswith(".pdf"):
        output_name += ".pdf"

    os.makedirs(dest_dir, exist_ok=True)
    output_path = os.path.join(dest_dir, output_name)

    png_files = sorted(
        [f for f in os.listdir(source_dir) if f.lower().endswith(".png")]
    )

    if not png_files:
        print(f"No PNG files found in: {source_dir}")
        return

    pages = []
    for filename in png_files:
        file_path = os.path.join(source_dir, filename)
        img = Image.open(file_path)

        if img.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            background.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
            img = background
        elif img.mode != "RGB":
            img = img.convert("RGB")

        pages.append(img)
        print(f"Added: {filename} ({img.width}x{img.height})")

    pages[0].save(
        output_path,
        "PDF",
        resolution=100.0,
        save_all=True,
        append_images=pages[1:]
    )
    print(f"\nSuccess! Created: {output_path} ({len(pages)} pages)")

if __name__ == "__main__":
    pngs_to_pdf(SOURCE_FOLDER, DEST_FOLDER, PDF_FILENAME)
