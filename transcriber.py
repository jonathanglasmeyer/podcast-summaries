#!/usr/bin/env python3
"""
Faster-Whisper Transcription
Transcribes audio files using faster-whisper (CTranslate2 backend).
Stable, fast, with progress output.
"""

import sys
from pathlib import Path
from typing import Optional, List
from datetime import datetime
from faster_whisper import WhisperModel


class AudioTranscriber:
    def __init__(
        self,
        model_size: str = "base",
        language: Optional[str] = None,
        output_dir: str = "./transcripts",
        device: str = "auto",
        compute_type: str = "auto"
    ):
        """
        Initialize transcriber with faster-whisper.

        Args:
            model_size: Model size - tiny, base, small, medium, large-v2, large-v3
            language: Language code (de, en, etc.) or None for auto-detect
            output_dir: Directory for transcript files
            device: Device to use - "auto", "cpu", "cuda"
            compute_type: Computation type - "auto", "int8", "float16", "float32"
        """
        self.model_size = model_size
        self.language = language
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Auto-detect device and compute type for Apple Silicon
        if device == "auto":
            device = "cpu"  # faster-whisper uses CPU with optimized inference

        if compute_type == "auto":
            # int8 is fastest, float16 for better quality
            compute_type = "int8"

        print(f"✓ Loading faster-whisper model: {model_size}")
        print(f"  Device: {device}, Compute: {compute_type}")

        # Load model
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type
        )

    def transcribe_file(
        self,
        audio_path: Path,
        output_format: str = "all"
    ) -> Optional[dict]:
        """
        Transcribe a single audio file.

        Args:
            audio_path: Path to audio file
            output_format: Output format(s) - 'txt', 'json', 'srt', 'vtt', or 'all'

        Returns:
            Transcription result dictionary
        """
        if not audio_path.exists():
            print(f"✗ File not found: {audio_path}")
            return None

        print(f"\n🎤 Transcribing: {audio_path.name}")

        base_name = audio_path.stem

        try:
            # Transcribe with progress
            segments, info = self.model.transcribe(
                str(audio_path),
                language=self.language,
                beam_size=5,
                vad_filter=True,  # Voice activity detection
                word_timestamps=True if output_format in ['srt', 'vtt', 'all'] else False
            )

            print(f"📝 Language: {info.language} (probability: {info.language_probability:.2f})")
            print(f"⏱️  Duration: {info.duration:.1f}s")

            # Collect segments
            all_text = []
            segment_list = []

            print("Processing segments...")
            for segment in segments:
                text = segment.text.strip()

                # Add proper sentence ending if missing
                if text and not text[-1] in '.!?':
                    text = text + '.'

                all_text.append(text)
                segment_list.append({
                    'start': segment.start,
                    'end': segment.end,
                    'text': text
                })
                # Progress indicator
                print(f"  [{segment.start:.1f}s -> {segment.end:.1f}s] {text[:60]}...")

            # Join with newlines for better readability
            full_text = "\n".join(all_text).strip()

            # Save outputs
            if output_format in ['txt', 'all']:
                txt_path = self.output_dir / f"{base_name}.txt"
                with open(txt_path, 'w', encoding='utf-8') as f:
                    f.write(full_text)
                print(f"💾 Saved: {txt_path}")

            if output_format in ['json', 'all']:
                import json
                json_path = self.output_dir / f"{base_name}.json"
                result_data = {
                    'file': str(audio_path),
                    'language': info.language,
                    'language_probability': info.language_probability,
                    'duration': info.duration,
                    'text': full_text,
                    'segments': segment_list,
                    'transcribed_at': datetime.now().isoformat(),
                    'model': self.model_size
                }
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(result_data, f, indent=2, ensure_ascii=False)
                print(f"💾 Saved: {json_path}")

            if segment_list and output_format in ['srt', 'all']:
                srt_path = self.output_dir / f"{base_name}.srt"
                self._write_srt(segment_list, srt_path)
                print(f"💾 Saved: {srt_path}")

            if segment_list and output_format in ['vtt', 'all']:
                vtt_path = self.output_dir / f"{base_name}.vtt"
                self._write_vtt(segment_list, vtt_path)
                print(f"💾 Saved: {vtt_path}")

            print(f"✓ Transcription complete!")

            return {
                'text': full_text,
                'segments': segment_list,
                'language': info.language
            }

        except Exception as e:
            print(f"✗ Error transcribing {audio_path.name}: {e}")
            import traceback
            traceback.print_exc()
            return None

    def transcribe_directory(
        self,
        directory: Path,
        pattern: str = "*.mp3",
        output_format: str = "all"
    ) -> List[dict]:
        """Transcribe all audio files in a directory."""
        audio_files = list(directory.glob(pattern))

        if not audio_files:
            print(f"✗ No files matching '{pattern}' found in {directory}")
            return []

        print(f"\n📁 Found {len(audio_files)} audio files")
        results = []

        for idx, audio_path in enumerate(audio_files, 1):
            print(f"\n{'='*60}")
            print(f"[{idx}/{len(audio_files)}]")
            result = self.transcribe_file(audio_path, output_format)
            if result:
                results.append(result)

        print(f"\n{'='*60}")
        print(f"✓ Transcribed {len(results)}/{len(audio_files)} files")
        return results

    def _write_srt(self, segments: List[dict], output_path: Path):
        """Write SRT subtitle file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(segments, 1):
                start = self._format_timestamp_srt(segment['start'])
                end = self._format_timestamp_srt(segment['end'])
                text = segment['text'].strip()

                if text:
                    f.write(f"{i}\n")
                    f.write(f"{start} --> {end}\n")
                    f.write(f"{text}\n\n")

    def _write_vtt(self, segments: List[dict], output_path: Path):
        """Write VTT subtitle file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("WEBVTT\n\n")
            for segment in segments:
                start = self._format_timestamp_vtt(segment['start'])
                end = self._format_timestamp_vtt(segment['end'])
                text = segment['text'].strip()

                if text:
                    f.write(f"{start} --> {end}\n")
                    f.write(f"{text}\n\n")

    def _format_timestamp_srt(self, seconds: float) -> str:
        """Format seconds to SRT timestamp (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def _format_timestamp_vtt(self, seconds: float) -> str:
        """Format seconds to VTT timestamp (HH:MM:SS.mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"


def main():
    """CLI interface."""
    if len(sys.argv) < 2:
        print("Usage: python transcriber_fast.py <AUDIO_FILE_OR_DIR> [OPTIONS]")
        print("\nOptions:")
        print("  --model MODEL     Model size [default: base]")
        print("                    Options: tiny, base, small, medium, large-v2, large-v3")
        print("  --language CODE   Language code (de, en, etc.) [default: auto-detect]")
        print("  --format FORMAT   Output format (txt|json|srt|vtt|all) [default: all]")
        print("  --output DIR      Output directory [default: ./transcripts]")
        print("  --pattern PATTERN File pattern for directory mode [default: *.mp3]")
        print("  --compute TYPE    Compute type (int8|float16|float32) [default: int8]")
        print("\nExamples:")
        print("  python transcriber_fast.py episode.mp3 --model medium --language de")
        print("  python transcriber_fast.py ./downloads --pattern '*.m4a' --format txt")
        print("  python transcriber_fast.py episode.mp3 --model large-v3 --compute float16")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    model_size = "base"
    language = None
    output_format = "all"
    output_dir = "./transcripts"
    pattern = "*.mp3"
    compute_type = "int8"

    # Parse arguments
    i = 2
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--model' and i + 1 < len(sys.argv):
            model_size = sys.argv[i + 1]
            i += 2
        elif arg == '--language' and i + 1 < len(sys.argv):
            language = sys.argv[i + 1]
            i += 2
        elif arg == '--format' and i + 1 < len(sys.argv):
            output_format = sys.argv[i + 1]
            i += 2
        elif arg == '--output' and i + 1 < len(sys.argv):
            output_dir = sys.argv[i + 1]
            i += 2
        elif arg == '--pattern' and i + 1 < len(sys.argv):
            pattern = sys.argv[i + 1]
            i += 2
        elif arg == '--compute' and i + 1 < len(sys.argv):
            compute_type = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    transcriber = AudioTranscriber(
        model_size=model_size,
        language=language,
        output_dir=output_dir,
        compute_type=compute_type
    )

    if input_path.is_file():
        transcriber.transcribe_file(input_path, output_format)
    elif input_path.is_dir():
        transcriber.transcribe_directory(input_path, pattern, output_format)
    else:
        print(f"✗ Path not found: {input_path}")
        sys.exit(1)


if __name__ == "__main__":
    main()
