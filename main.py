#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261129 bounty.

Stdlib-only: the grader's Python has no third-party packages, so this file
only copies the pre-built entry.png (bundled alongside it) to /output.
The image itself was drawn locally by build_image.py (Pillow).
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"


def main():
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)


if __name__ == "__main__":
    main()
