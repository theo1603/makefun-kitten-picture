"""Entrypoint: draw the cutest kitten picture and write it to
/output/entry.png (1024x1024 PNG, <= 1 MiB).

Run: python3 main.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from draw_kitten import draw


def main():
    os.makedirs("/output", exist_ok=True)
    print(draw("/output/entry.png"))


if __name__ == "__main__":
    main()
