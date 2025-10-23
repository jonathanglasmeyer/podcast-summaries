# Podcast Scraper & Transcriber

Kostenlose Lösung zum Download und zur Transkription von Podcasts aus RSS-Feeds mit **insanely-fast-whisper**.

## Features

- RSS-Feed Parsing und automatischer Download
- **Extrem schnelle** lokale Transkription mit insanely-fast-whisper
- **GPU-Beschleunigung** (Apple Silicon MPS + NVIDIA CUDA)
- **Flash Attention 2** & Batching für maximale Performance
- Mehrere Output-Formate (TXT, JSON, SRT, VTT)
- Metadaten-Tracking (verhindert doppelte Downloads)
- Fortschrittsanzeige
- Batch-Verarbeitung

## Installation

### Mit uv (empfohlen)

```bash
# 1. uv installieren (falls noch nicht vorhanden)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Projekt-Dependencies installieren
uv sync

# 3. insanely-fast-whisper als Tool installieren
uv tool install insanely-fast-whisper

# 4. FFmpeg für Audio-Kompatibilität
brew install ffmpeg  # macOS
# sudo apt install ffmpeg  # Ubuntu/Debian
```

### Klassisch mit pip

```bash
# Python 3.10+ erforderlich
pip install -r requirements.txt

# insanely-fast-whisper installieren
pipx install insanely-fast-whisper
# oder
pip install insanely-fast-whisper

# FFmpeg
brew install ffmpeg  # macOS
# sudo apt install ffmpeg  # Ubuntu/Debian
```

## Quick Start

### Komplette Pipeline (Download + Transkription)

```bash
# Neueste 5 Episoden verarbeiten
uv run podcast_pipeline.py "https://feeds.example.com/podcast.rss" --limit 5

# Alle Episoden mit large-v3 Modell (beste Qualität)
uv run podcast_pipeline.py "https://feeds.example.com/podcast.rss" \
  --model openai/whisper-large-v3 \
  --language de

# Schnellere Verarbeitung mit distil-whisper
uv run podcast_pipeline.py "https://feeds.example.com/podcast.rss" \
  --model distil-whisper/distil-large-v3 \
  --batch-size 32 \
  --limit 10
```

### Nur Download

```bash
# Alle Episoden downloaden
uv run podcast_downloader.py "https://feeds.example.com/podcast.rss"

# Mit Limit
uv run podcast_downloader.py "https://feeds.example.com/podcast.rss" --limit 3 --output ./my_podcasts
```

### Nur Transkription

```bash
# Einzelne Datei
uv run transcriber.py episode.mp3 --model openai/whisper-medium --language de

# Gesamtes Verzeichnis
uv run transcriber.py ./downloads --pattern "*.mp3" --model openai/whisper-large-v3

# Nur Text-Output (schneller)
uv run transcriber.py episode.mp3 --format txt --model distil-whisper/distil-large-v3

# Mit höherem Batch-Size für mehr Speed (benötigt mehr RAM)
uv run transcriber.py ./downloads --batch-size 48 --device mps
```

## Whisper Modelle

### Verfügbare Modelle (HuggingFace)

| Modell | Größe | VRAM/RAM | Qualität | Speed | Empfehlung |
|--------|-------|----------|----------|-------|------------|
| `openai/whisper-tiny` | 39M | ~1GB | Basic | Sehr schnell | Tests |
| `openai/whisper-base` | 74M | ~1GB | Gut | Schnell | Einfache Podcasts |
| `openai/whisper-small` | 244M | ~2GB | Sehr gut | Mittel | - |
| `openai/whisper-medium` | 769M | ~5GB | Exzellent | Langsamer | Balance |
| `openai/whisper-large-v3` | 1550M | ~10GB | Beste | Langsam | Maximale Qualität |
| `distil-whisper/distil-large-v3` | 756M | ~5GB | ~Wie large-v3 | **6x schneller!** | **Beste Wahl!** |

**Empfehlung für Deutsch:**
- **`distil-whisper/distil-large-v3`**: Beste Balance - fast gleiche Qualität wie large-v3, aber 6x schneller
- `openai/whisper-large-v3`: Maximale Genauigkeit, wenn Zeit keine Rolle spielt
- `openai/whisper-medium`: Für ältere/langsamere Hardware

### Performance auf Apple Silicon (M1/M2/M3)

Mit insanely-fast-whisper + MPS Beschleunigung:
- **distil-large-v3**: ~10-15x Echtzeit (1h Audio in 4-6min)
- **large-v3**: ~5-8x Echtzeit (1h Audio in 7-12min)
- **medium**: ~15-20x Echtzeit (1h Audio in 3-4min)

## RSS-Feed finden

### Methode 1: Podcast-Website
Viele Podcaster haben RSS-Feeds auf ihrer Website verlinkt.

### Methode 2: Podcast-Verzeichnisse
- **Apple Podcasts**: Podcast öffnen → Teilen → Link kopieren → In Browser öffnen → RSS-Link extrahieren
- **Spotify**: Manche Podcasts haben öffentliche RSS-Feeds (z.B. Anchor-gehostete)

### Methode 3: RSS-Feed-Finder-Tools
```bash
# Beispiel: Podcast-Website crawlen
curl https://podcast-website.com | rg -o 'https?://[^"]+\.rss'
```

### Beispiel-Feeds (öffentlich verfügbar)
```bash
# The Daily (NY Times)
uv run podcast_pipeline.py "https://feeds.simplecast.com/54nAGcIl" --limit 1

# Freakonomics Radio
uv run podcast_pipeline.py "https://feeds.simplecast.com/Y8lFbOT4" --limit 1
```

## Output-Formate

### TXT
```
Das ist der komplette Transkript-Text ohne Timestamps.
```

### JSON
```json
{
  "file": "/path/to/audio.mp3",
  "language": "de",
  "text": "Kompletter Text...",
  "segments": [
    {"start": 0.0, "end": 4.5, "text": "Erster Satz"},
    {"start": 4.5, "end": 9.2, "text": "Zweiter Satz"}
  ]
}
```

### SRT (Untertitel)
```
1
00:00:00,000 --> 00:00:04,500
Erster Satz

2
00:00:04,500 --> 00:00:09,200
Zweiter Satz
```

## Projekt-Struktur

```
podcast-summaries/
├── podcast_downloader.py  # RSS-Feed Download
├── transcriber.py         # Whisper Transkription
├── podcast_pipeline.py    # Komplette Pipeline
├── requirements.txt       # Dependencies
├── downloads/            # Heruntergeladene Audio-Dateien
│   └── metadata.json     # Download-Tracking
└── transcripts/          # Transkripte
    ├── episode1.txt
    ├── episode1.json
    ├── episode1.srt
    └── episode1.vtt
```

## Troubleshooting

### insanely-fast-whisper nicht gefunden
```bash
# Mit uv
uv tool install insanely-fast-whisper

# Mit pipx
pipx install insanely-fast-whisper

# Verifizieren
insanely-fast-whisper --help
```

### "No audio URL found"
- RSS-Feed enthält keine Audio-Enclosures
- Versuche einen anderen Feed oder kontaktiere den Podcast-Ersteller

### "Out of memory" beim Transkribieren
```bash
# Kleinere Batch-Size
uv run transcriber.py audio.mp3 --batch-size 8

# Kleineres Modell
uv run transcriber.py audio.mp3 --model openai/whisper-small
```

### GPU nicht erkannt (Apple Silicon)
```bash
# Manuell MPS Device forcieren
uv run transcriber.py audio.mp3 --device mps

# Falls Probleme mit MPS: CPU verwenden
uv run transcriber.py audio.mp3 --device cpu
```

### Maximale Performance herausholen
```bash
# Höhere Batch-Size (benötigt mehr RAM)
uv run transcriber.py audio.mp3 --batch-size 48

# distil-whisper nutzen (6x schneller als large-v3)
uv run transcriber.py audio.mp3 --model distil-whisper/distil-large-v3

# Beides kombinieren
uv run podcast_pipeline.py "RSS_URL" \
  --model distil-whisper/distil-large-v3 \
  --batch-size 48 \
  --device mps
```

## Rechtliches

- RSS-Feeds sind in der Regel öffentlich zugänglich
- Beachte die Nutzungsbedingungen des Podcast-Anbieters
- Transkripte sind für persönliche Nutzung
- Für kommerzielle Nutzung: Lizenz vom Content-Ersteller einholen

## Performance-Tipps

### Batch-Verarbeitung optimieren
```bash
# Erst alle downloaden
uv run podcast_downloader.py "RSS_URL" --limit 10

# Dann transkribieren mit optimalen Settings
uv run transcriber.py ./downloads \
  --model distil-whisper/distil-large-v3 \
  --batch-size 32 \
  --device mps \
  --language de
```

### Speed vs. Qualität

```bash
# Maximale Geschwindigkeit (gut für lange Podcasts)
uv run transcriber.py audio.mp3 \
  --model distil-whisper/distil-large-v3 \
  --batch-size 48

# Maximale Qualität (für wichtige/technische Inhalte)
uv run transcriber.py audio.mp3 \
  --model openai/whisper-large-v3 \
  --batch-size 16

# Beste Balance
uv run transcriber.py audio.mp3 \
  --model distil-whisper/distil-large-v3 \
  --batch-size 24
```

## Erweiterte Nutzung

### Nur neue Episoden verarbeiten
```bash
# metadata.json trackt bereits heruntergeladene Episoden
# Einfach das gleiche Kommando nochmal ausführen:
uv run podcast_pipeline.py "RSS_URL"
# → Überspringt bereits verarbeitete Episoden
```

### Custom Processing
```python
from podcast_downloader import PodcastDownloader
from transcriber import AudioTranscriber

# Download
downloader = PodcastDownloader(output_dir="./audio")
files = downloader.download_feed("RSS_URL", limit=5)

# Transkribieren mit custom Settings
transcriber = AudioTranscriber(
    model_size="distil-whisper/distil-large-v3",
    language="de",
    output_dir="./text",
    batch_size=32,
    device="mps"
)

for audio_file in files:
    result = transcriber.transcribe_file(audio_file, output_format="json")
    # Weitere Verarbeitung mit result['text']
    print(f"Transkribiert: {result['text'][:100]}...")
```

## Support

Bei Problemen oder Fragen:
1. Überprüfe die Fehlermeldung
2. Teste mit einem kleineren Modell (`--model tiny`)
3. Verifiziere, dass der RSS-Feed gültig ist

## Lizenz

MIT License - Frei verwendbar für private und kommerzielle Projekte.
