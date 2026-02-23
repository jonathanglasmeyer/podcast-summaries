# Podcast Summaries

Download and transcribe podcasts from RSS feeds. Supports both **Groq Whisper API** (fast) and **faster-whisper** (local).

## Setup

```bash
uv sync
brew install ffmpeg
```

**Groq API Key** (optional, for fast transcription):
- Set `GROQ_API_KEY` environment variable
- Or add to `~/.openclaw/openclaw.json` under `env.GROQ_API_KEY`

## Usage

### Full Pipeline (Download + Transcribe)

```bash
# With Groq (fast, ~60s for 1h episode)
uv run podcast_pipeline.py "https://feeds.example.com/podcast.rss" --limit 5 --provider groq --language en

# With faster-whisper (local, ~30min for 1h episode)
uv run podcast_pipeline.py "https://feeds.example.com/podcast.rss" --limit 5 --provider local --model medium --language en
```

### Download Only

```bash
uv run podcast_downloader.py "https://feeds.example.com/podcast.rss" --limit 3
```

### Transcribe Only

```bash
# With Groq (auto-splits large files)
uv run transcriber_groq.py episode.mp3 --provider groq --language en

# With faster-whisper (local)
uv run transcriber.py episode.mp3 --model medium --language en
```

## Providers

| Provider | Speed | Quality | Use Case |
|----------|-------|---------|----------|
| `groq` | ~60s/h | Excellent | Default, fast transcription |
| `local` | ~30min/h | Good | Privacy, offline |

## Output Formats

TXT, JSON, SRT, VTT

## Languages

- `de`: German
- `en`: English
- `auto`: Auto-detect
