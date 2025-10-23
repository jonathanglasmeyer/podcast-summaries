#!/usr/bin/env python3
"""
Complete Podcast Processing Pipeline
Downloads podcast episodes from RSS feed and transcribes them.
"""

import sys
from pathlib import Path
from podcast_downloader import PodcastDownloader
from transcriber import AudioTranscriber


def process_podcast(
    rss_url: str,
    limit: int = None,
    model_size: str = "base",
    language: str = None,
    download_dir: str = "./downloads",
    transcript_dir: str = "./transcripts"
):
    """
    Complete pipeline: download + transcribe.

    Args:
        rss_url: RSS feed URL
        limit: Maximum number of episodes to process
        model_size: Whisper model size
        language: Language code for transcription
        download_dir: Directory for downloaded audio
        transcript_dir: Directory for transcripts
    """
    print("=" * 60)
    print("🎙️  PODCAST PROCESSING PIPELINE")
    print("=" * 60)

    # Step 1: Download episodes
    print("\n📥 STEP 1: DOWNLOADING EPISODES")
    print("-" * 60)

    downloader = PodcastDownloader(output_dir=download_dir)
    downloaded_files = downloader.download_feed(rss_url, limit=limit)

    if not downloaded_files:
        print("\n✗ No episodes downloaded. Exiting.")
        return

    # Step 2: Transcribe episodes
    print("\n" + "=" * 60)
    print("📝 STEP 2: TRANSCRIBING EPISODES")
    print("-" * 60)

    transcriber = AudioTranscriber(
        model_size=model_size,
        language=language,
        output_dir=transcript_dir
    )

    for audio_file in downloaded_files:
        transcriber.transcribe_file(audio_file, output_format="all")

    # Summary
    print("\n" + "=" * 60)
    print("✅ PIPELINE COMPLETE")
    print("=" * 60)
    print(f"📂 Audio files: {Path(download_dir).absolute()}")
    print(f"📄 Transcripts: {Path(transcript_dir).absolute()}")
    print(f"📊 Processed: {len(downloaded_files)} episodes")


def main():
    """CLI interface."""
    if len(sys.argv) < 2:
        print("Usage: python podcast_pipeline.py <RSS_FEED_URL> [OPTIONS]")
        print("\nOptions:")
        print("  --limit N         Maximum episodes to process [default: all]")
        print("  --model SIZE      Whisper model (tiny|base|small|medium|large) [default: base]")
        print("  --language CODE   Language code (de, en, etc.) [default: auto-detect]")
        print("  --downloads DIR   Download directory [default: ./downloads]")
        print("  --transcripts DIR Transcript directory [default: ./transcripts]")
        print("\nExamples:")
        print("  # Process latest 5 episodes with medium model")
        print("  python podcast_pipeline.py https://feeds.example.com/podcast.rss --limit 5 --model medium")
        print("\n  # Process all episodes in German")
        print("  python podcast_pipeline.py https://feeds.example.com/podcast.rss --language de")
        sys.exit(1)

    rss_url = sys.argv[1]
    limit = None
    model_size = "base"
    language = None
    download_dir = "./downloads"
    transcript_dir = "./transcripts"

    # Parse arguments
    i = 2
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--limit' and i + 1 < len(sys.argv):
            limit = int(sys.argv[i + 1])
            i += 2
        elif arg == '--model' and i + 1 < len(sys.argv):
            model_size = sys.argv[i + 1]
            i += 2
        elif arg == '--language' and i + 1 < len(sys.argv):
            language = sys.argv[i + 1]
            i += 2
        elif arg == '--downloads' and i + 1 < len(sys.argv):
            download_dir = sys.argv[i + 1]
            i += 2
        elif arg == '--transcripts' and i + 1 < len(sys.argv):
            transcript_dir = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    process_podcast(
        rss_url=rss_url,
        limit=limit,
        model_size=model_size,
        language=language,
        download_dir=download_dir,
        transcript_dir=transcript_dir
    )


if __name__ == "__main__":
    main()
