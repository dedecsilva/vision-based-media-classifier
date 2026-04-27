# Vision-Based Media Classifier

A Python automation script that organises a local wallpaper library using AI vision models. Drop the script into any image folder and it will classify and sort every file into named subfolders — **completely free**, using Google's free-tier API key from AI Studio.

---

## Overview

Instead of manually sorting thousands of wallpapers, this script sends each image to a Gemma 4 vision model via the Google GenAI SDK. The model identifies the content — a game title, an anime, a film, or a general category — and the script moves the file into the matching subfolder. Progress is preserved across runs: files that have already been sorted are skipped automatically.

> **No paid plan required.** This project is designed to run entirely on Google AI Studio's free tier. The built-in rate limiter and failover logic exist precisely to make the most of that free quota without ever hitting a hard stop.

---

## Preview

```
$ python classifier.py

───────────────────────────────────────────────────────
  Vision-Based Media Classifier
  Model  : models/gemma-4-31b-it
  Images : 3,318 unsorted files found
  Tip    : Press Ctrl+C at any time to stop gracefully
───────────────────────────────────────────────────────

[   1/3318] Analysing: wallpaper_city_rain_001.jpg         → Cyberpunk
[   2/3318] Analysing: img_20240812_portrait.jpg           → Landscapes
[   3/3318] Analysing: wp_forest_mist_4k.png               → Nature
[   4/3318] Analysing: aesthetic_minimal_white.webp        → Minimalist
[   5/3318] Analysing: elden_ring_horseback.jpg            → Elden Ring
[   6/3318] Analysing: ferrari_f40_desert.jpg              → Cars

[!] Primary model quota exhausted. Switching to fallback model...

[   7/3318] Analysing: neon_tokyo_street.jpg               → Cyberpunk
[   8/3318] Analysing: wp_abstract_geometry.png            → Minimalist

^C
[!] Interrupted by user (Ctrl+C)
  Files moved   : 7
  Files skipped : 0
  Files pending : 3311
  Progress saved. Re-run the script to continue.
───────────────────────────────────────────────────────
```

---

## Features

- **AI-powered classification** — uses Gemma 4 vision models to identify image content and assign meaningful category labels
- **Free by design** — built around Google AI Studio's free tier; the rate limiter and failover exist to squeeze the most out of the free quota
- **Automatic failover** — starts on the 31B model; switches to 26B seamlessly if the primary quota is exhausted (HTTP 429), with no interruption to the workflow
- **Rate limiting** — enforces a 4.2 s delay between requests to stay within the 15 RPM free-tier limit
- **Resume support** — detects already-sorted files and skips them, so the script can be re-run safely after any interruption
- **Correct mime types** — maps each file extension (`.jpg`, `.png`, `.webp`) to its proper mime type before sending to the API
- **Portable** — organises whichever folder it lives in; no hardcoded paths
- **Graceful shutdown** — `Ctrl+C` exits cleanly and prints a summary of files moved, skipped, and still pending
- **Secure credentials** — API key is loaded from a `.env` file and never hardcoded

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| AI models | Gemma 4 31B-IT / 26B-IT (Google GenAI) |
| AI SDK | `google-genai` |
| File operations | `shutil` (safe atomic moves) |
| Environment | `python-dotenv` |

---

## Project Structure

```
your-wallpaper-folder/
│
├── classifier.py         # Main script — place this inside the folder to organise
├── .env                  # Your API key (never commit this)
├── .env.example          # Template for the required environment variable
├── requirements.txt      # Python dependencies
│
├── Cyberpunk/            # Created automatically after the first run
├── Nature/
├── Cars/
├── Games/
├── Landscapes/
├── Minimalist/
├── Cities/
└── ...                   # Any extra label the model generates (e.g. "Elden Ring")
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/vision-based-media-classifier.git
cd vision-based-media-classifier
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get a free API key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **Create API key** — it's free, no credit card required

### 5. Configure your API key

Copy the example file and add your key:

```bash
cp .env.example .env
```

Open `.env` and fill in your key:

```
GEMINI_API_KEY=your_api_key_here
```

### 6. Run the script

Move `classifier.py` (and `.env`) into the folder you want to organise, then run:

```bash
python classifier.py
```

The script will scan the folder, classify each image, and move it into the appropriate subfolder. Press `Ctrl+C` at any time to stop — progress is saved and the script can be resumed from where it left off.

---

## How Failover Works

The script starts every session using the **Gemma 4 31B** model for higher accuracy. If the free-tier quota runs out mid-run (HTTP 429), it automatically switches to the **Gemma 4 26B** model and retries the current image — no manual intervention needed. A short 5-second pause is inserted before the retry to let the server recover.

This means the script can run for hours unattended, exhausting the 31B quota and continuing on the 26B, before ever needing a restart.

---

## License

This project is licensed under the [MIT License](LICENSE).
