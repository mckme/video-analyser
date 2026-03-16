# Video Analyser

Extract frames from videos for AI-powered scene-by-scene analysis and script generation.

## Setup

```bash
cd video-analyser
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
# Extract one frame per second (default)
python extract.py input/video.mp4 --mode second

# Extract by scene changes
python extract.py input/video.mp4 --mode scene

# Extract every frame (will prompt before proceeding)
python extract.py input/video.mp4 --mode frame
```

## Output

Frames are saved to `output/<video-name>/frames/` with a `manifest.md` index.

## Analysis with Claude Code

After extracting frames, open Claude Code in the output directory and ask it to analyze the frames and write a recreation script:

```
cd output/<video-name>
claude "Read manifest.md, then analyze each frame in frames/ and create a detailed scene-by-scene script for recreating this video with an AI video generation tool."
```
