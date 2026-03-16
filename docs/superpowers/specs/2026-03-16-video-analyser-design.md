# Video Analyser — Design Spec

## Purpose

A Python CLI tool that extracts frames from a video file in one of three modes (second-by-second, scene-by-scene, or frame-by-frame). The extracted frames and a manifest are then fed to Claude Code for analysis, producing a detailed markdown script suitable for recreating the video with AI generation tools.

## Stack

- Python 3.10+
- OpenCV (`opencv-python`) — video decoding, frame extraction
- PySceneDetect (`scenedetect[opencv]`) — scene change detection
- No AI API keys required — Claude Code handles analysis

## Directory Structure

```
video-analyser/
├── extract.py          # Main CLI script
├── requirements.txt    # Dependencies
├── input/              # Drop videos here
├── output/             # Extracted frames
│   └── <video-name>/
│       ├── frames/     # Numbered frame images (PNG)
│       └── manifest.md # Frame index with timestamps
└── README.md
```

## CLI Interface

```
python extract.py <video-path> --mode <second|scene|frame>
```

- `video-path`: Path to the video file (any format OpenCV/ffmpeg supports)
- `--mode`: Extraction mode (default: `second`)

## Extraction Modes

### `--mode second` (default)

- Extracts one frame per second of video
- Filenames: `frame_001_0m00s.png`, `frame_002_0m01s.png`, ...

### `--mode scene`

- Uses PySceneDetect `ContentDetector` with default threshold (~27)
- Extracts the first frame of each detected scene
- Filenames: `scene_001_0m00s.png`, `scene_002_0m14s.png`, ...

### `--mode frame`

- Extracts every frame from the video
- Before proceeding, prints estimated frame count and asks for confirmation
- Filenames: `frame_00001_0m00.000s.png`, ...

## Manifest Output

Each extraction produces `output/<video-name>/manifest.md`:

```markdown
# Video Analysis: <filename>
- Duration: Xm Ys
- Resolution: WxH
- FPS: N
- Mode: <mode>
- Total frames extracted: N

| # | Filename | Timestamp |
|---|----------|-----------|
| 1 | scene_001_0m00s.png | 0:00 |
| 2 | scene_002_0m14s.png | 0:14 |
```

## Workflow

1. Place video in `input/` (or provide any path)
2. Run `python extract.py input/video.mp4 --mode scene`
3. Frames saved to `output/<video-name>/frames/`
4. Manifest saved to `output/<video-name>/manifest.md`
5. User points Claude Code at the output folder for analysis

## Dependencies

```
opencv-python>=4.8
scenedetect[opencv]>=0.6
```

## Constraints

- No external AI API calls from the tool itself
- PNG output for lossless frame quality
- Sensible defaults — no config files needed
- Works with any video format supported by OpenCV/ffmpeg
