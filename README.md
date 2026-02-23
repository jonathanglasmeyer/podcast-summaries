# Podcast Summaries

Download and transcribe podcasts from RSS feeds using [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

## Setup

```bash
uv sync
brew install ffmpeg
```

## Usage

```bash
# Full pipeline: download + transcribe
uv run podcast_pipeline.py "https://feeds.example.com/podcast.rss" --limit 5 --model medium --language de

# Download only
uv run podcast_downloader.py "https://feeds.example.com/podcast.rss" --limit 3

# Transcribe only
uv run transcriber.py episode.mp3 --model medium --language de
```

Output formats: TXT, JSON, SRT, VTT.
