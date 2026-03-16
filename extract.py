#!/usr/bin/env python3
"""Video frame extractor — extracts frames from video in three modes."""

import argparse
import os
import sys
from pathlib import Path

import cv2


def format_timestamp(seconds: float, precise: bool = False) -> str:
    """Convert seconds to human-readable timestamp string."""
    mins = int(seconds // 60)
    secs = seconds % 60
    if precise:
        return f"{mins}m{secs:06.3f}s"
    return f"{mins}m{int(secs):02d}s"


def get_video_info(cap: cv2.VideoCapture) -> dict:
    """Extract metadata from video capture object."""
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = frame_count / fps if fps > 0 else 0
    return {
        "fps": fps,
        "frame_count": frame_count,
        "width": width,
        "height": height,
        "duration": duration,
    }


def extract_seconds(video_path: str, output_dir: str) -> list[dict]:
    """Extract one frame per second."""
    cap = cv2.VideoCapture(video_path)
    info = get_video_info(cap)
    fps = info["fps"]
    frames = []
    second = 0

    while True:
        frame_pos = int(second * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_pos)
        ret, frame = cap.read()
        if not ret:
            break

        timestamp = format_timestamp(second)
        filename = f"frame_{len(frames) + 1:03d}_{timestamp}.png"
        filepath = os.path.join(output_dir, filename)
        cv2.imwrite(filepath, frame)
        frames.append({"filename": filename, "timestamp": second})
        second += 1

    cap.release()
    return frames


def extract_scenes(video_path: str, output_dir: str) -> list[dict]:
    """Extract first frame of each detected scene."""
    from scenedetect import open_video, SceneManager
    from scenedetect.detectors import ContentDetector

    video = open_video(video_path)
    scene_manager = SceneManager()
    scene_manager.add_detector(ContentDetector())
    scene_manager.detect_scenes(video)
    scene_list = scene_manager.get_scene_list()

    # Always include the very first frame as scene 1
    cap = cv2.VideoCapture(video_path)
    frames = []

    # First frame
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    ret, frame = cap.read()
    if ret:
        timestamp = format_timestamp(0)
        filename = f"scene_{1:03d}_{timestamp}.png"
        cv2.imwrite(os.path.join(output_dir, filename), frame)
        frames.append({"filename": filename, "timestamp": 0})

    fps = cap.get(cv2.CAP_PROP_FPS)

    for scene in scene_list:
        start_frame = scene[0].get_frames()
        if start_frame == 0:
            continue  # Already captured
        start_seconds = start_frame / fps
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        ret, frame = cap.read()
        if not ret:
            continue

        timestamp = format_timestamp(start_seconds)
        filename = f"scene_{len(frames) + 1:03d}_{timestamp}.png"
        cv2.imwrite(os.path.join(output_dir, filename), frame)
        frames.append({"filename": filename, "timestamp": start_seconds})

    cap.release()
    return frames


def extract_all_frames(video_path: str, output_dir: str) -> list[dict]:
    """Extract every single frame."""
    cap = cv2.VideoCapture(video_path)
    info = get_video_info(cap)

    print(f"This will extract ~{info['frame_count']} frames.")
    confirm = input("Continue? [y/N] ").strip().lower()
    if confirm != "y":
        print("Aborted.")
        cap.release()
        sys.exit(0)

    fps = info["fps"]
    frames = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        seconds = frame_idx / fps
        timestamp = format_timestamp(seconds, precise=True)
        filename = f"frame_{frame_idx + 1:05d}_{timestamp}.png"
        cv2.imwrite(os.path.join(output_dir, filename), frame)
        frames.append({"filename": filename, "timestamp": seconds})
        frame_idx += 1

        if frame_idx % 100 == 0:
            print(f"  Extracted {frame_idx}/{info['frame_count']} frames...", flush=True)

    cap.release()
    return frames


def write_manifest(
    video_path: str, mode: str, frames: list[dict], output_base: str
) -> None:
    """Write the manifest.md file."""
    cap = cv2.VideoCapture(video_path)
    info = get_video_info(cap)
    cap.release()

    duration_mins = int(info["duration"] // 60)
    duration_secs = int(info["duration"] % 60)
    video_name = Path(video_path).name

    manifest_path = os.path.join(output_base, "manifest.md")
    with open(manifest_path, "w") as f:
        f.write(f"# Video Analysis: {video_name}\n\n")
        f.write(f"- Duration: {duration_mins}m{duration_secs:02d}s\n")
        f.write(f"- Resolution: {info['width']}x{info['height']}\n")
        f.write(f"- FPS: {info['fps']:.2f}\n")
        f.write(f"- Mode: {mode}\n")
        f.write(f"- Total frames extracted: {len(frames)}\n\n")
        f.write("| # | Filename | Timestamp |\n")
        f.write("|---|----------|----------|\n")
        for i, frame in enumerate(frames, 1):
            ts = format_timestamp(frame["timestamp"], precise=(mode == "frame"))
            f.write(f"| {i} | {frame['filename']} | {ts} |\n")

    print(f"Manifest written to {manifest_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Extract frames from a video for AI analysis."
    )
    parser.add_argument("video", help="Path to the video file")
    parser.add_argument(
        "--mode",
        choices=["second", "scene", "frame"],
        default="second",
        help="Extraction mode (default: second)",
    )
    args = parser.parse_args()

    video_path = os.path.abspath(args.video)
    if not os.path.isfile(video_path):
        print(f"Error: Video file not found: {video_path}")
        sys.exit(1)

    # Create output directory
    video_name = Path(video_path).stem
    script_dir = Path(__file__).parent
    output_base = script_dir / "output" / video_name
    frames_dir = output_base / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    print(f"Video: {video_path}")
    print(f"Mode: {args.mode}")
    print(f"Output: {frames_dir}")
    print()

    if args.mode == "second":
        frames = extract_seconds(video_path, str(frames_dir))
    elif args.mode == "scene":
        frames = extract_scenes(video_path, str(frames_dir))
    elif args.mode == "frame":
        frames = extract_all_frames(video_path, str(frames_dir))

    write_manifest(video_path, args.mode, frames, str(output_base))
    print(f"\nDone! Extracted {len(frames)} frames.")
    print(f"Now point Claude Code at: {output_base}")


if __name__ == "__main__":
    main()
