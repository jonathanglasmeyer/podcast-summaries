#!/usr/bin/env python3
"""
Podcast RSS Feed Downloader
Downloads podcast episodes from RSS feeds.
"""

import feedparser
import requests
from pathlib import Path
from typing import Optional, List
import json
from datetime import datetime
import sys


class PodcastDownloader:
    # Browser User-Agent to avoid 403 blocks from podcast hosts
    USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

    def __init__(self, output_dir: str = "./downloads"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.output_dir / "metadata.json"
        self.metadata = self._load_metadata()
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.USER_AGENT})

    def _load_metadata(self) -> dict:
        """Load existing download metadata."""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _save_metadata(self):
        """Save download metadata."""
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2, ensure_ascii=False)

    def _sanitize_filename(self, filename: str) -> str:
        """Remove invalid characters from filename."""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename[:200]  # Limit length

    def download_episode(self, audio_url: str, title: str, episode_id: str) -> Optional[Path]:
        """Download a single episode."""
        # Check if already downloaded
        if episode_id in self.metadata:
            print(f"✓ Already downloaded: {title}")
            return Path(self.metadata[episode_id]['filepath'])

        # Determine file extension
        ext = '.mp3'
        if audio_url.endswith('.m4a') or 'm4a' in audio_url:
            ext = '.m4a'
        elif audio_url.endswith('.wav'):
            ext = '.wav'

        filename = self._sanitize_filename(title) + ext
        filepath = self.output_dir / filename

        print(f"⬇ Downloading: {title}")

        try:
            response = self.session.get(audio_url, stream=True, timeout=30)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            print(f"\r  Progress: {progress:.1f}%", end='', flush=True)

            print()  # New line after progress

            # Save metadata
            self.metadata[episode_id] = {
                'title': title,
                'filepath': str(filepath),
                'url': audio_url,
                'downloaded_at': datetime.now().isoformat()
            }
            self._save_metadata()

            print(f"✓ Downloaded: {filepath}")
            return filepath

        except Exception as e:
            print(f"✗ Error downloading {title}: {e}")
            if filepath.exists():
                filepath.unlink()  # Delete partial file
            return None

    def download_feed(self, rss_url: str, limit: Optional[int] = None) -> List[Path]:
        """Download episodes from RSS feed."""
        print(f"\n📡 Parsing feed: {rss_url}")

        try:
            feed = feedparser.parse(rss_url)
        except Exception as e:
            print(f"✗ Error parsing feed: {e}")
            return []

        if not feed.entries:
            print("✗ No episodes found in feed")
            return []

        print(f"📻 Found {len(feed.entries)} episodes")
        if feed.feed.get('title'):
            print(f"📝 Podcast: {feed.feed.title}")

        downloaded_files = []
        episodes = feed.entries[:limit] if limit else feed.entries

        for idx, entry in enumerate(episodes, 1):
            print(f"\n[{idx}/{len(episodes)}]")

            # Get title
            title = entry.get('title', f'Episode_{idx}')

            # Get episode ID (use guid or link)
            episode_id = entry.get('id') or entry.get('guid') or entry.get('link') or f"{rss_url}_{idx}"

            # Find audio URL
            audio_url = None

            # Check enclosures first (most common)
            if hasattr(entry, 'enclosures') and entry.enclosures:
                for enclosure in entry.enclosures:
                    if enclosure.get('type', '').startswith('audio'):
                        audio_url = enclosure.get('href') or enclosure.get('url')
                        break

            # Check links
            if not audio_url and hasattr(entry, 'links'):
                for link in entry.links:
                    if link.get('type', '').startswith('audio'):
                        audio_url = link.get('href')
                        break

            if not audio_url:
                print(f"✗ No audio URL found for: {title}")
                continue

            # Download
            filepath = self.download_episode(audio_url, title, episode_id)
            if filepath:
                downloaded_files.append(filepath)

        print(f"\n✓ Downloaded {len(downloaded_files)} episodes")
        return downloaded_files


def main():
    """CLI interface."""
    if len(sys.argv) < 2:
        print("Usage: python podcast_downloader.py <RSS_FEED_URL> [--limit N] [--output DIR]")
        print("\nExample:")
        print("  python podcast_downloader.py https://anchor.fm/s/xyz/podcast/rss --limit 5")
        sys.exit(1)

    rss_url = sys.argv[1]
    limit = None
    output_dir = "./downloads"

    # Parse arguments
    for i, arg in enumerate(sys.argv[2:], 2):
        if arg == '--limit' and i + 1 < len(sys.argv):
            limit = int(sys.argv[i + 1])
        elif arg == '--output' and i + 1 < len(sys.argv):
            output_dir = sys.argv[i + 1]

    downloader = PodcastDownloader(output_dir=output_dir)
    downloader.download_feed(rss_url, limit=limit)


if __name__ == "__main__":
    main()
