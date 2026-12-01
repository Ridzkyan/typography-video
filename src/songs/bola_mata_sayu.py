"""Song config: "Bola Mata Sayu" (25.077 s clip).

Uses the default song parameters defined in render_typography.py and documents
the explicit asset/output paths for the organized folder structure.
"""
import os

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIO = os.path.join(_ROOT, "assets", "audio", "Bola Mata Sayu.mp3")
assert os.path.exists(AUDIO), AUDIO
OUT = os.path.join(_ROOT, "outputs", "videos", "tipografi_coding_cinematic.mp4")
