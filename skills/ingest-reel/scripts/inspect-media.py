#!/usr/bin/env python3
"""Check local media streams and observed duration; never transcribe or fetch."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys


def positive(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("duration must be finite and positive")
    return number


def duration(value):
    try:
        number = float(value)
        return number if math.isfinite(number) and number > 0 else None
    except (TypeError, ValueError):
        return None


def inspect(path, expected=None, require_audio=False):
    result = {"ok": False, "issues": [], "video_present": False,
              "audio_present": False, "duration_s": None,
              "expected_duration_s": expected, "streams": [],
              "completeness": "unverified", "narration": "unverified"}
    if not path.is_file():
        result["issues"].append("local_file_missing")
        return result
    executable = shutil.which("ffprobe")
    if not executable:
        result["issues"].append("ffprobe_unavailable")
        return result
    try:
        process = subprocess.run(
            [executable, "-v", "error", "-protocol_whitelist", "file,pipe",
             "-show_entries", "format=duration:stream=codec_type,codec_name,duration",
             "-of", "json", str(path.resolve())],
            capture_output=True, text=True, timeout=30, check=True)
        metadata = json.loads(process.stdout)
        if not isinstance(metadata, dict) or not isinstance(metadata.get("streams"), list):
            raise ValueError("invalid probe metadata")
        for stream in metadata["streams"]:
            result["streams"].append({
                "type": stream.get("codec_type"), "codec": stream.get("codec_name"),
                "duration_s": duration(stream.get("duration"))})
        result["duration_s"] = duration(metadata.get("format", {}).get("duration"))
    except (subprocess.SubprocessError, OSError, ValueError, TypeError, AttributeError):
        result["issues"].append("media_probe_failed")
        return result
    videos = [s for s in result["streams"] if s["type"] == "video"]
    audios = [s for s in result["streams"] if s["type"] == "audio"]
    result["video_present"], result["audio_present"] = bool(videos), bool(audios)
    if len(videos) != 1:
        result["issues"].append("expected_one_video_stream")
    if require_audio and len(audios) != 1:
        result["issues"].append("expected_one_audio_stream")
    if expected is not None:
        tolerance = max(1.0, expected * 0.02)
        checked = [("container", result["duration_s"])]
        checked += [("video", s["duration_s"]) for s in videos]
        if require_audio:
            checked += [("audio", s["duration_s"]) for s in audios]
        for kind, actual in checked:
            if actual is None:
                result["issues"].append(kind + "_duration_unknown")
            elif abs(actual - expected) > tolerance:
                result["issues"].append(kind + "_duration_mismatch")
        if not result["issues"]:
            result["completeness"] = "duration_matched"
    result["ok"] = not result["issues"]
    if result["ok"]:
        digest = hashlib.sha256()
        with path.open("rb") as media:
            for chunk in iter(lambda: media.read(1024 * 1024), b""):
                digest.update(chunk)
        result["sha256"] = digest.hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--expected-duration", type=positive)
    parser.add_argument("--require-audio", action="store_true")
    args = parser.parse_args()
    result = inspect(args.path, args.expected_duration, args.require_audio)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
