import os
import time
import shutil
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

load_dotenv()

API_KEY        = os.getenv("GEMINI_API_KEY")
WALLPAPERS_DIR = os.path.dirname(os.path.abspath(__file__))
CATEGORIES     = ["Cars", "Landscapes", "Cyberpunk", "Nature", "Games", "Minimalist", "Cities"]

# Failover model chain: starts on 31B, falls back to 26B on quota exhaustion (HTTP 429)
PRIMARY_MODEL  = "models/gemma-4-31b-it"
FALLBACK_MODEL = "models/gemma-4-26b-it"

# Rate-limit guard: 15 RPM → 60s / 15 = 4.0s minimum. Extra 0.2s as safety buffer.
REQUEST_DELAY  = 4.2

# Mime type map for correct multimodal payloads
MIME_TYPES = {
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png":  "image/png",
    ".webp": "image/webp",
}

SUPPORTED_EXTENSIONS = tuple(MIME_TYPES.keys())

# ---------------------------------------------------------------------------
# Client & state
# ---------------------------------------------------------------------------

client        = genai.Client(api_key=API_KEY)
current_model = PRIMARY_MODEL

# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

def classify_image(image_path: str) -> str:
    """
    Send an image to the Gemma model and return its category label.

    Falls back automatically from PRIMARY_MODEL to FALLBACK_MODEL on
    quota exhaustion (HTTP 429). Returns "Error" on any unrecoverable failure.
    """
    global current_model

    ext       = os.path.splitext(image_path)[1].lower()
    mime_type = MIME_TYPES.get(ext, "image/jpeg")

    try:
        with open(image_path, "rb") as f:
            image_bytes = f.read()

        prompt = (
            "Reply with ONLY the work title (Anime/Film) or one of these categories: "
            + ", ".join(CATEGORIES)
        )

        response = client.models.generate_content(
            model=current_model,
            contents=[
                prompt,
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            ],
        )

        if not response.text:
            return "General"

        # Sanitise the label: strip filesystem-unsafe characters, cap length
        label = response.text.strip().title()
        for char in r'\/:*?"<>|.':
            label = label.replace(char, "")

        return label[:30] if len(label) > 1 else "General"

    except Exception as e:
        # Quota exhausted on primary model → switch to fallback and retry once
        if "429" in str(e) and current_model == PRIMARY_MODEL:
            print(f"\n[!] Primary model quota exhausted. Switching to fallback model...")
            current_model = FALLBACK_MODEL
            time.sleep(5)  # Brief pause before retrying
            return classify_image(image_path)

        print(f"\n[!] Classification error: {e}")
        return "Error"


def is_already_sorted(file_path: str) -> bool:
    """
    Return True if the file sits inside a subdirectory of WALLPAPERS_DIR,
    meaning it has already been classified in a previous run.
    """
    parent_dir = os.path.dirname(file_path)
    return parent_dir != WALLPAPERS_DIR


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """
    Scan WALLPAPERS_DIR for unsorted images, classify each one via the
    Gemma API, and move it into the matching category subfolder.
    """
    if not os.path.exists(WALLPAPERS_DIR):
        print(f"[!] Directory not found: {WALLPAPERS_DIR}")
        return

    # Collect only top-level image files (already-sorted files live in subdirs)
    all_files = [
        f for f in os.listdir(WALLPAPERS_DIR)
        if f.lower().endswith(SUPPORTED_EXTENSIONS)
        and not is_already_sorted(os.path.join(WALLPAPERS_DIR, f))
    ]

    if not all_files:
        print("[✓] No unsorted images found. Everything is already organised.")
        return

    total         = len(all_files)
    moved         = 0
    skipped       = 0

    print(f"\n{'─' * 55}")
    print(f"  Vision-Based Media Classifier")
    print(f"  Model  : {current_model}")
    print(f"  Images : {total} unsorted files found")
    print(f"  Tip    : Press Ctrl+C at any time to stop gracefully")
    print(f"{'─' * 55}\n")

    try:
        for index, filename in enumerate(all_files, start=1):
            source_path = os.path.join(WALLPAPERS_DIR, filename)

            print(f"[{index:>4}/{total}] Analysing: {filename[:45]:<45}", end=" ", flush=True)

            label = classify_image(source_path)

            if label == "Error":
                print("→ Skipped (error)")
                skipped += 1
                continue

            destination_dir = os.path.join(WALLPAPERS_DIR, label)
            os.makedirs(destination_dir, exist_ok=True)

            try:
                shutil.move(source_path, os.path.join(destination_dir, filename))
                print(f"→ {label}")
                moved += 1
            except Exception as e:
                print(f"→ Move failed: {e}")
                skipped += 1

            time.sleep(REQUEST_DELAY)

    except KeyboardInterrupt:
        # Graceful shutdown — print a clean summary before exiting
        print(f"\n\n{'─' * 55}")
        print("  [!] Interrupted by user (Ctrl+C)")
        print(f"  Files moved   : {moved}")
        print(f"  Files skipped : {skipped}")
        print(f"  Files pending : {total - moved - skipped}")
        print(f"  Progress saved. Re-run the script to continue.")
        print(f"{'─' * 55}\n")
        return

    print(f"\n{'─' * 55}")
    print(f"  [✓] Done!")
    print(f"  Files moved   : {moved}")
    print(f"  Files skipped : {skipped}")
    print(f"{'─' * 55}\n")


if __name__ == "__main__":
    main()