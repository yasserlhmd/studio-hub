from PIL import Image

import cutout


def test_trim_and_coverage():
    im = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    for x in range(40, 60):
        for y in range(30, 70):
            im.putpixel((x, y), (200, 100, 50, 255))
    t = cutout.trim(im)
    assert t.size == (20, 40)
    assert abs(cutout.coverage(im) - 0.08) < 0.001


def test_place_centres_on_brand_colour():
    subj = Image.new("RGBA", (50, 100), (200, 100, 50, 255))
    out = cutout.place(subj, (200, 250), "#F4EFE6", pad=0.1, shadow=False)
    assert out.size == (200, 250) and out.getpixel((2, 2)) == (244, 239, 230)
    assert out.getpixel((100, 125)) == (200, 100, 50)


def test_hex_rgb_short():
    assert cutout.hex_rgb("#abc") == (170, 187, 204)
