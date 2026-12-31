from __future__ import annotations

from pathlib import Path

import pytest

from PIL import Image, WmfImagePlugin

from .helper import assert_image_similar_tofile, hopper


def test_load_raw() -> None:
    # Test basic EMF open and rendering
    with Image.open("Tests/images/drawing.emf") as im:
        if hasattr(Image.core, "drawwmf"):
            # Currently, support for WMF/EMF is Windows-only
            im.load()
            # Compare to reference rendering
            assert_image_similar_tofile(im, "Tests/images/drawing_emf_ref.png", 0)

    # Test basic WMF open and rendering
    with Image.open("Tests/images/drawing.wmf") as im:
        if hasattr(Image.core, "drawwmf"):
            # Currently, support for WMF/EMF is Windows-only
            im.load()
            # Compare to reference rendering
            assert_image_similar_tofile(im, "Tests/images/drawing_wmf_ref.png", 2.0)


def test_load() -> None:
    with Image.open("Tests/images/drawing.emf") as im:
        if hasattr(Image.core, "drawwmf"):
            assert im.load()[0, 0] == (255, 255, 255)


def test_register_handler(tmp_path: Path) -> None:
    class TestHandler:
        methodCalled = False

        def save(self, im, fp, filename) -> None:
            self.methodCalled = True

    handler = TestHandler()
    original_handler = WmfImagePlugin._handler
    WmfImagePlugin.register_handler(handler)

    im = hopper()
    tmpfile = str(tmp_path / "temp.wmf")
    im.save(tmpfile)
    assert handler.methodCalled

    # Restore the state before this test
    WmfImagePlugin.register_handler(original_handler)


@pytest.mark.skipif(not hasattr(Image.core, "drawwmf"), reason="requires Windows")
def test_load_oversized_dimensions() -> None:
    with Image.open("Tests/images/drawing.wmf") as im:
        assert isinstance(im, WmfImagePlugin.WmfStubImageFile)
        assert im.size == (82, 82)

        # 60000 DPI produces a 68450x68450 image
        # width exceeds the 65535 limit of the 16-bit BITMAPCOREHEADER field
        # in the native drawwmf handler, previously causing a heap over-read.
        with pytest.raises(ValueError, match="invalid dimensions"):
            im.load(60000)


def test_load_float_dpi() -> None:
    with Image.open("Tests/images/drawing.emf") as im:
        assert im.info["dpi"] == 1423.7668161434979


def test_load_set_dpi() -> None:
    with Image.open("Tests/images/drawing.wmf") as im:
        assert im.size == (82, 82)

        if hasattr(Image.core, "drawwmf"):
            im.load(144)
            assert im.size == (164, 164)

            assert_image_similar_tofile(im, "Tests/images/drawing_wmf_ref_144.png", 2.1)

            with Image.open("Tests/images/drawing.wmf") as im:
                assert isinstance(im, WmfImagePlugin.WmfStubImageFile)
                im.load(0)

    for dpi in (-1, (-1, -1), (-1, 1), (1, -1)):
        with Image.open("Tests/images/drawing.wmf") as im:
            assert isinstance(im, WmfImagePlugin.WmfStubImageFile)
            with pytest.raises(ValueError, match="DPI must be non-negative"):
                im.load(dpi)


@pytest.mark.parametrize("ext", (".wmf", ".emf"))
def test_save(ext, tmp_path: Path) -> None:
    im = hopper()

    tmpfile = str(tmp_path / ("temp" + ext))
    with pytest.raises(OSError):
        im.save(tmpfile)
