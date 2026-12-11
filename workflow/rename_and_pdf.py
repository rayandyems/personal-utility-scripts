"""Sequential interactive workflow: batch rename files, then compile to PDF."""

import importlib.util
import os
from types import ModuleType

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_module(module_name: str, relative_path: str) -> ModuleType:
    """Load a Python module from a file path without mutating sys.path."""
    full_path = os.path.join(REPO_ROOT, relative_path)
    spec = importlib.util.spec_from_file_location(module_name, full_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module {module_name!r} from {full_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_renamer = _load_module(
    "batch_file_renamer", os.path.join("batch-file-renamer", "batch_file_renamer.py")
)
_pdf_compiler = _load_module(
    "png_to_pdf", os.path.join("png-to-pdf", "png_to_pdf.py")
)

START_NUMBER = _renamer.START_NUMBER
ZERO_PAD = _renamer.ZERO_PAD
_prompt_bool = _renamer._prompt_bool
_prompt_text = _renamer._prompt_text
batch_rename = _renamer.batch_rename
pngs_to_pdf = _pdf_compiler.pngs_to_pdf


def main() -> None:
    print("=== [Step 1/2] Batch File Renamer ===")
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

    if not _prompt_bool("\nProceed to Image-to-PDF Compiler?", default=True):
        print("Workflow stopped after renaming.")
        return

    print("\n=== [Step 2/2] Image to PDF Compiler ===")
    dest_folder = _prompt_text("Destination folder", default=target_folder)
    output_name = _prompt_text("Output PDF filename", default=f"{topic}.pdf")
    raw_extensions = _prompt_text("Extensions (comma-separated)", default=".png,.jpg,.jpeg")
    pdf_dry_run = _prompt_bool("Dry run (preview only)?", default=dry_run)

    ext_tuple = tuple(part for part in raw_extensions.split(","))
    print()
    pngs_to_pdf(
        target_folder,
        dest_folder,
        output_name,
        extensions=ext_tuple,
        dry_run=pdf_dry_run,
    )


if __name__ == "__main__":
    main()
