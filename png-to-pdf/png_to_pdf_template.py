import argparse
import os

from PIL import Image


def convert_pngs_to_pdf(source_dir: str, dest_dir: str, pdf_name: str) -> None:
    if not os.path.isdir(source_dir):
        raise FileNotFoundError(f"Source folder does not exist: {source_dir}")

    if not pdf_name.lower().endswith(".pdf"):
        pdf_name += ".pdf"

    os.makedirs(dest_dir, exist_ok=True)
    output_path = os.path.join(dest_dir, pdf_name)

    files = sorted(
        [f for f in os.listdir(source_dir) if f.lower().endswith(".png")]
    )

    if not files:
        print("No PNG files found.")
        return

    pages = []
    for file in files:
        full_path = os.path.join(source_dir, file)
        with Image.open(full_path) as img:
            if img.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", img.size, (255, 255, 255))
                converted = img.convert("RGBA")
                bg.paste(converted, mask=converted.split()[3])
                pages.append(bg)
            else:
                pages.append(img.convert("RGB"))

    pages[0].save(
        output_path,
        "PDF",
        resolution=100.0,
        save_all=True,
        append_images=pages[1:]
    )
    print(f"Saved {len(pages)} pages to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert PNGs in a folder to a single PDF.")
    parser.add_argument("--source", required=True, help="Path to source folder containing PNGs")
    parser.add_argument("--dest", required=True, help="Path to destination folder for the PDF")
    parser.add_argument("--name", required=True, help="Output PDF filename")
    args = parser.parse_args()

    convert_pngs_to_pdf(args.source, args.dest, args.name)
