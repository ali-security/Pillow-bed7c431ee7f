from __future__ import annotations

from pathlib import Path

import pytest

from PIL import FontFile, Image


def test_decompression_bomb() -> None:
    font = FontFile.FontFile()
    font.glyph[0] = ((0, 0), (0, 0, 0, 0), (0, 0, 10000, 10000), Image.new("L", (0, 0)))
    with pytest.raises(Image.DecompressionBombError):
        font.compile()


def test_save(tmp_path: Path) -> None:
    tempname = str(tmp_path / "temp.pil")

    font = FontFile.FontFile()
    with pytest.raises(ValueError):
        font.save(tempname)
