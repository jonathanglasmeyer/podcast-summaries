#!/usr/bin/env python3
"""
Transcribe audio using Groq Whisper API (fast) or faster-whisper (local).
Splits large files into chunks for Groq API (25MB limit).
"""

import argparse
import os
import sys
import json
import tempfile
import subprocess
from pathlib import Path

def get_groq_api_key():
    """Get Groq API key from environment or config."""
    api_key = os.environ.get("GROQ_API_KEY")
    if api_key:
        return api_key
    
    config_path = Path.home() / ".openclaw" / "openclaw.json"
    if config_path.exists():
        with open(config_path) as f:
            config = json.load(f)
            return config.get("env", {}).get("GROQ_API_KEY")
    
    return None

def get_audio_duration(audio_path):
    """Get audio duration in seconds using ffprobe."""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", 
         "-of", "default=noprint_wrappers=1:nokey=1", audio_path],
        capture_output=True, text=True
    )
    return float(result.stdout.strip())

def split_audio(audio_path, chunk_duration_minutes=25):
    """Split audio into chunks of specified duration."""
    duration = get_audio_duration(audio_path)
    chunk_duration_sec = chunk_duration_minutes * 60
    num_chunks = int(duration // chunk_duration_sec) + (1 if duration % chunk_duration_sec > 0 else 0)
    
    chunks = []
    base_name = Path(audio_path).stem
    output_dir = Path(audio_path).parent
    
    for i in range(num_chunks):
        start_time = i * chunk_duration_sec
        chunk_file = output_dir / f"{base_name}_chunk_{i+1:03d}.mp3"
        
        cmd = [
            "ffmpeg", "-y", "-i", audio_path,
            "-ss", str(start_time),
            "-t", str(chunk_duration_sec),
            "-c:a", "libmp3lame", "-q:a", "2",
            str(chunk_file)
        ]
        
        subprocess.run(cmd, capture_output=True)
        chunks.append(str(chunk_file))
        print(f"  Created chunk {i+1}/{num_chunks}: {chunk_file.name}")
    
    return chunks

def transcribe_with_groq(audio_path, language="en"):
    """Transcribe using Groq Whisper API."""
    from groq import Groq
    
    api_key = get_groq_api_key()
    if not api_key:
        print("Error: GROQ_API_KEY not found in ~/.openclaw/openclaw.json or environment")
        sys.exit(1)
    
    client = Groq(api_key=api_key)
    
    print(f"🎙️  Transcribing with Groq Whisper API...")
    
    with open(audio_path, "rb") as audio_file:
        response = client.audio.transcriptions.create(
            file=audio_file,
            model="whisper-large-v3",
            language=language,
            response_format="text"
        )
    
    return response

def transcribe_large_file(audio_path, language="en", chunk_minutes=25):
    """Transcribe large file by splitting into chunks."""
    print(f"📁 File too large, splitting into {chunk_minutes}min chunks...")
    
    chunks = split_audio(audio_path, chunk_minutes)
    full_transcript = []
    
    for i, chunk in enumerate(chunks, 1):
        print(f"\n🎙️  Transcribing chunk {i}/{len(chunks)}...")
        transcript = transcribe_with_groq(chunk, language)
        full_transcript.append(transcript)
        
        # Clean up chunk file
        os.remove(chunk)
    
    return "\n\n".join(full_transcript)

def transcribe_with_local(audio_path, model="medium", language="en"):
    """Transcribe using faster-whisper locally."""
    from faster_whisper import WhisperModel
    
    print(f"🎙️  Transcribing with faster-whisper ({model})...")
    
    model = WhisperModel(model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_path, language=language)
    
    return "\n".join([f"[{s.start:.2f}] {s.text}" for s in segments])

def main():
    parser = argparse.ArgumentParser(description="Transcribe audio files")
    parser.add_argument("audio_file", help="Path to audio file")
    parser.add_argument("--provider", choices=["groq", "local"], default="groq",
                       help="Transcription provider (default: groq)")
    parser.add_argument("--model", default="medium",
                       help="Model for local transcription (tiny/base/small/medium/large)")
    parser.add_argument("--language", default="en",
                       help="Language code (default: en)")
    parser.add_argument("--output", "-o", help="Output file path (without extension)")
    parser.add_argument("--chunk-minutes", type=int, default=25,
                       help="Chunk size in minutes for Groq (default: 25)")
    
    args = parser.parse_args()
    
    if not Path(args.audio_file).exists():
        print(f"Error: File not found: {args.audio_file}")
        sys.exit(1)
    
    # Determine output path
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = Path(args.audio_file).with_suffix(".txt")
    
    # Transcribe
    if args.provider == "groq":
        # Check file size
        file_size_mb = Path(args.audio_file).stat().st_size / (1024 * 1024)
        
        if file_size_mb > 24:  # Groq limit is ~25MB
            transcript = transcribe_large_file(args.audio_file, args.language, args.chunk_minutes)
        else:
            transcript = transcribe_with_groq(args.audio_file, args.language)
    else:
        transcript = transcribe_with_local(args.audio_file, args.model, args.language)
    
    # Save
    with open(output_path, "w") as f:
        f.write(transcript)
    
    print(f"\n✅ Transcript saved to {output_path}")

if __name__ == "__main__":
    main()
