#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261129.

Sunday 29 November 2026 - the world in one day, 36 stories.
Copies the bundled entry.png to /output/entry.png.
Standard library only: no Pillow, no network.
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
