"""ParallaxGroup offsets each layer by the group offset divided by its depth (#1551)."""

import math

import pytest

from arcade.future.background import Background, ParallaxGroup

TEXTURE = ":resources:images/cybercity_background/far-buildings.png"


def _layer():
    return Background.from_file(TEXTURE)


def test_offset_is_divided_by_depth(window):
    near, far = _layer(), _layer()
    group = ParallaxGroup([near, far], [1.0, 4.0])
    group.offset = (100.0, 40.0)
    assert near.texture.offset == pytest.approx((100.0, 40.0))
    assert far.texture.offset == pytest.approx((25.0, 10.0))


def test_infinite_depth_doesnt_scroll(window):
    sky = _layer()
    group = ParallaxGroup()
    group.add(sky, math.inf)
    group.offset = (100.0, 40.0)
    assert sky.texture.offset == pytest.approx((0.0, 0.0))


def test_scroll_preserves_initial_layer_offsets(window):
    near = Background.from_file(TEXTURE, offset=(8.0, -3.0))
    group = ParallaxGroup([near], [2.0])
    group.add_from_file(TEXTURE, offset=(7.0, 5.0), depth=math.inf)
    sky, _ = group[1]

    group.offset = (20.0, -10.0)
    assert near.texture.offset == pytest.approx((18.0, -8.0))
    assert sky.texture.offset == pytest.approx((7.0, 5.0))
    group.offset = (0.0, 0.0)
    assert near.texture.offset == pytest.approx((8.0, -3.0))
    group.remove(near)
    group.offset = (100.0, 40.0)
    assert sky.texture.offset == pytest.approx((7.0, 5.0))


def test_layer_changes_while_scrolled(window):
    group = ParallaxGroup()
    group.offset = (12.0, 8.0)
    layer = Background.from_file(TEXTURE, offset=(1.0, -2.0))
    group.add(layer, 2.0)
    assert layer.texture.offset == pytest.approx((7.0, 2.0))
    group.change_depth(layer, 4.0)
    assert layer.texture.offset == pytest.approx((4.0, 0.0))

    replacement = Background.from_file(TEXTURE, offset=(5.0, 1.0))
    group[0] = replacement
    assert layer.texture.offset == pytest.approx((1.0, -2.0))
    assert replacement.texture.offset == pytest.approx((8.0, 3.0))
    group.remove(replacement)
    assert replacement.texture.offset == pytest.approx((5.0, 1.0))
    group.add(layer, 2.0)
    assert layer.texture.offset == pytest.approx((7.0, 2.0))


def test_swap_scrolled_layers_keeps_depths_in_place(window):
    first = Background.from_file(TEXTURE, offset=(8.0, -3.0))
    second = Background.from_file(TEXTURE, offset=(-4.0, 6.0))
    group = ParallaxGroup([first, second], [1.0, 2.0])
    group.offset = (10.0, -4.0)

    group[0], group[-1] = second, first
    assert group[0] == (second, 1.0)
    assert group[-1] == (first, 2.0)
    assert second.texture.offset == pytest.approx((6.0, 2.0))
    assert first.texture.offset == pytest.approx((13.0, -5.0))

    group.offset = (0.0, 0.0)
    assert second.texture.offset == pytest.approx((-4.0, 6.0))
    assert first.texture.offset == pytest.approx((8.0, -3.0))


def test_remove_one_occurrence_of_scrolled_layer(window):
    first, second = _layer(), _layer()
    group = ParallaxGroup([first, second], [1.0, 2.0])
    group.offset = (10.0, -4.0)

    group[0] = second
    assert first.texture.offset == pytest.approx((0.0, 0.0))
    assert second.texture.offset == pytest.approx((10.0, -4.0))
    group.remove(second)
    assert group[0] == (second, 2.0)
    assert second.texture.offset == pytest.approx((5.0, -2.0))
    group.remove(second)
    assert second.texture.offset == pytest.approx((0.0, 0.0))


def test_depth_zero_is_rejected(window):
    layer = _layer()
    with pytest.raises(ValueError, match="can't be 0"):
        ParallaxGroup([layer], [0.0])

    group = ParallaxGroup()
    with pytest.raises(ValueError, match="can't be 0"):
        group.add(layer, 0)

    group.add(layer, 2.0)
    with pytest.raises(ValueError, match="can't be 0"):
        group.change_depth(layer, 0.0)
    with pytest.raises(ValueError, match="can't be 0"):
        group[0] = 0.0
    # The rejected depths weren't stored, so changing the offset still works
    assert group[0] == (layer, 2.0)
    group.offset = (10.0, 0.0)
    assert layer.texture.offset == pytest.approx((5.0, 0.0))
