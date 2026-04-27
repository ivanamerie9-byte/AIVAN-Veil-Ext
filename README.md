# AIVAN Veil Extractor

**All-in-one media downloader and torrent search desktop application.**

A sleek, dark-themed PyQt6 desktop app that combines multiple media download tools under a single, customizable interface with animated dynamic backgrounds.

## ⚠️ Disclaimer

This software is provided strictly for **educational and personal use only**.

The author does **not** endorse, encourage, or promote piracy, copyright infringement, or any illegal activity. This tool is designed as a technical demonstration of GUI development, web scraping, and API integration with Python and PyQt6.

- **Users are solely responsible** for ensuring their use of this software complies with all applicable local, national, and international laws.
- **Downloading copyrighted content** without the permission of the rights holder may be illegal in your jurisdiction.
- The author **assumes no liability** for any misuse of this software or any damages arising from its use.
- This software does **not** host, store, or distribute any copyrighted material.

By using this software, you agree that you will only use it in compliance with all applicable laws and the terms of service of any third-party platforms.

## ✨ Features

### 🔍 RuTracker Search
- Full-text torrent search with login support
- Inline topic viewer with spoiler support
- One-click magnet link opening
- Personal save/watchlist

### 🎬 YouTube Converter
- Download video (MP4) or audio (MP3/WAV)
- Automatic BPM & musical key detection for audio files (via `librosa`)
- Powered by `yt-dlp`

### 📱 TikTok Downloader
- Paste a TikTok URL → get video instantly

### 📸 Instagram Reels / Posts
- Download Reels, photos, and carousel posts
- Supports `instaloader` for reliable extraction

### 📌 Pinterest Board Extractor
- Selenium-powered full board scraping
- Automatic scroll & image collection
- Max-resolution download with `/originals/` URL upgrade
- Numbered file naming

### 🎨 Dynamic Background System
- Animated tiled backgrounds with sprite rotation
- Per-tab visual customization (colors, gradients, tile size, icons, glow)
- Settings saved to `tabs_config.json`
- Built-in GIF/MP4 renderer for background animations (`tools/gifmaker.py`)

## 📁 Project Structure

```
├── src/
│   └── VeilExt.py              # Main application source
├── tools/
│   └── gifmaker.py             # Background animation renderer
├── assets/
│   ├── AIVAN_logo.png          # App logo
│   ├── icon.ico                # Window icon  
│   ├── DC*.png                 # Tile sprites
│   ├── background.png          # Background texture
│   ├── Konexy Font.otf         # Custom header font
│   ├── PlayfairDisplay-Regular.ttf
│   └── icon_lib/               # Additional icon sprites
├── installer/
│   └── setup_aivan.iss         # Inno Setup installer script
├── AIVAN Veil Ext.spec         # PyInstaller build spec
├── config.json                 # Visual config
├── tabs_config.json            # Per-tab customization
├── requirements.txt            # Python dependencies
└── LICENSE                     # MIT License
```

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Google Chrome (for Pinterest scraping)
- FFmpeg (for YouTube audio conversion) — place `ffmpeg.exe` next to the script or ensure it's in PATH

### Installation

```bash
git clone https://github.com/ivanamerie9-byte/AIVAN-Veil-Ext.git
cd AIVAN-Veil-Ext
pip install -r requirements.txt
```

### Run

```bash
python src/VeilExt.py
```

### Build Executable (Windows)

```bash
pyinstaller "AIVAN Veil Ext.spec"
```

Then optionally create an installer using [Inno Setup](https://jrsoftware.org/isinfo.php) with `installer/setup_aivan.iss`.

## 📦 Pre-built Installer

A ready-to-use Windows installer (`AIVAN_Veil_Ext_Setup.exe`, ~109 MB) is available in the [Releases](https://github.com/ivanamerie9-byte/AIVAN-Veil-Ext/releases) section.

## 🖼️ Tech Stack

| Component | Technology |
|-----------|------------|
| GUI Framework | PyQt6 |
| HTTP Client | curl_cffi (browser impersonation) |
| Media Download | yt-dlp |
| Web Scraping | BeautifulSoup4, Selenium |
| Audio Analysis | librosa |
| Packaging | PyInstaller + Inno Setup |

## 📄 License

MIT License — Copyright (c) 2026 **Ivan Amerie**

See [LICENSE](LICENSE) for details.
