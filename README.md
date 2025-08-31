# Music Hunter 🎶

A powerful command-line tool for searching and downloading music from various online sources, with automatic metadata and album art tagging.

---

## Features ✨

Multi-Source Search: Find and download tracks from multiple platforms like `Spotify`, `YouTube`, and more.

- Rich Metadata Tagging: Automatically embeds essential metadata into MP3 files, including artist, title, album, and release date.

- High-Quality Album Art: Downloads and embeds high-resolution cover art for your tracks.

- Lyrics Retrieval: Fetches and embeds lyrics using the `Genius.com` API.

- CLI Interface: A user-friendly command-line interface for seamless operation.

---

## Installation 🛠️

First, ensure you have `Python 3.8` or higher installed.

Clone the repository:

```bash
git clone [https://github.com/your-username/music-hunter.git](https://github.com/SuperWhiteDev/MHunt.git)
cd MHunt
```

Install the required dependencies using the requirements.txt file:

```bash
pip install -r requirements.txt
```

---

## API Key Configuration 🔑

For certain features, such as fetching data from `Spotify` and `Genius`, you will need to provide API keys.

---

## Usage 💻

- Command-Line Arguments
You can run the script with command-line arguments to directly search for a track:

    ```bash
    python main.py --title "Gasoline" --artist "Halsey" --service "youtube"
    ```

- Interactive Mode
Simply run the script without any arguments to enter interactive mode, which will guide you through the search and download process:

    ```bash
    python main.py
    ```

.
