"""Publish the film's eight-frame contact sheet for the judge."""
import os
from pathlib import Path
from shutil import copyfile

def publish_sheet():
    directory = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'))
    directory.mkdir(parents=True, exist_ok=True)
    sheet = directory / 'entry.png'
    copyfile(Path(__file__).with_name('keyframes.jpg'), sheet)
    print(sheet)


if __name__ == '__main__':
    publish_sheet()
