"""Copy a packaged example (the Atelier viewer or the video studio) to a new project directory."""
from argparse import ArgumentParser
from pathlib import Path
import shutil
import sys

EXAMPLES = {"atelier": "atelier", "video": "video-studio"}
parser = ArgumentParser(description=__doc__)
parser.add_argument("destination", type=Path, help="New directory for the editable scene")
parser.add_argument("--example", choices=EXAMPLES, default="atelier",
                    help="atelier: interactive product viewer (default); video: time-driven scenes rendered to MP4")
args = parser.parse_args()
destination = args.destination.expanduser().resolve()
source = Path(__file__).resolve().parents[1] / "assets" / EXAMPLES[args.example]

if not (source / "README.md").is_file():
    sys.exit(f"The {args.example} example is missing. Use the complete installed plugin.")
if source == destination or source in destination.parents:
    sys.exit("Choose a project directory outside the packaged example.")
# Create exclusively, including when another process is starting a copy.
try:
    destination.mkdir(parents=True, exist_ok=False)
except FileExistsError:
    sys.exit(f"Destination already exists: {destination}. Choose a new directory.")
try:
    shutil.copytree(source, destination, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".git", "out"))
except BaseException:
    shutil.rmtree(destination)
    raise

print(f"Created {destination}. Open its README.md for the launch and edit steps.")
