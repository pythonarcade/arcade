import pytest

import arcade
from arcade.gui import UIBoxLayout, UIDummy, UIWidget
from arcade.gui.events import UIMouseMovementEvent, UIMouseReleaseEvent
from arcade.gui.experimental.group import UIRenderGroup
from arcade.gui.experimental.scroll_area import UIScrollArea

from . import record_ui_events


@pytest.fixture
def scroll_setup(ui):
    """A 300x300 scroll area at (0, 0) with 10 rows of 50px height (500px content)."""
    scroll_area = ui.add(UIScrollArea(width=300, height=300))
    box = UIBoxLayout()
    for _ in range(10):
        box.add(UIDummy(width=100, height=50))
    scroll_area.add(box)
    ui.execute_layout()
    return ui, scroll_area, box


def test_canvas_grows_with_content(scroll_setup):
    ui, scroll_area, box = scroll_setup

    # canvas height fits the content, width covers at least the viewport
    assert scroll_area.surface.size == (300, 500)


def test_canvas_covers_at_least_the_viewport(ui):
    scroll_area = ui.add(UIScrollArea(width=300, height=300))
    scroll_area.add(UIDummy(width=100, height=100))

    ui.execute_layout()

    assert scroll_area.surface.size == (300, 300)


def test_surface_uses_window_pixel_ratio(window, ui):
    scroll_area = UIScrollArea()

    assert scroll_area.surface.pixel_ratio == window.get_pixel_ratio()


def test_canvas_size_is_deprecated(ui):
    with pytest.warns(DeprecationWarning):
        UIScrollArea(canvas_size=(100, 100))


def test_scroll_position_preserved_on_content_growth(scroll_setup):
    ui, scroll_area, box = scroll_setup
    scroll_area.scroll_y = -150

    box.add(UIDummy(width=100, height=50))
    ui.execute_layout()

    assert scroll_area.surface.size == (300, 550)
    assert scroll_area.scroll_y == -150


def test_scroll_position_clamped_on_content_shrink(scroll_setup):
    ui, scroll_area, box = scroll_setup
    scroll_area.scroll_y = -200

    # shrink content below the viewport height, scroll range becomes 0
    for child in list(box.children)[:6]:
        box.remove(child)
    ui.execute_layout()

    assert scroll_area.scroll_y == 0


@pytest.fixture
def padded_scroll_rows(ui):
    # The 100x100 viewport starts at (65, 65) inside the border and padding.
    area = ui.add(UIScrollArea(x=40, y=20, width=130, height=150))
    area.with_border(width=5).with_padding(left=20, bottom=40)
    box = area.add(UIBoxLayout())
    rows = [box.add(UIDummy(width=200, height=50)) for _ in range(4)]
    ui.execute_layout()
    ui.execute_layout()  # Align the rows to the resized canvas.
    area.scroll_x = -30
    area.scroll_y = -50
    return rows


def test_click_uses_scrolled_content_coordinates(ui, padded_scroll_rows):
    # The visible canvas starts at (30, 50). Click 15px right and 20px up.
    with record_ui_events(padded_scroll_rows[2], "on_click") as clicks:
        ui.click(80, 85)

    assert [(click.x, click.y) for click in clicks] == [(45, 70)]


def test_border_and_padding_do_not_activate_scrolled_children(ui, padded_scroll_rows):
    with record_ui_events(padded_scroll_rows[2], "on_click") as clicks:
        ui.move_mouse(80, 85)
        ui.click_and_hold(80, 85)
        assert padded_scroll_rows[2].pressed
        ui.move_mouse(55, 85)  # Padding over the clipped part of the row.
        ui.release(55, 85)
        ui.click(43, 85)  # Border.

    assert not clicks
    assert not any(row.hovered or row.pressed for row in padded_scroll_rows)


@pytest.mark.parametrize("end_x", [55, 35])  # In the padding, or outside the scroll area.
@pytest.mark.parametrize("scales", [(2,), (33,), (8, 8), (0,)])
def test_drag_out_of_nested_scroll_area_cancels_click(ui, end_x, scales):
    outer = ui.add(UIScrollArea(x=40, y=20, width=125, height=100).with_padding(left=25))
    inner = outer.add(UIScrollArea(width=100, height=100))
    child = UIDummy()
    content = child
    for scale in scales:
        content = UIRenderGroup(child=content)
        content.scale = scale or 1
    group = inner.add(content)
    ui.execute_layout()

    with (
        record_ui_events(child, "on_click") as clicks,
        record_ui_events(child, "on_event") as events,
    ):
        ui.move_mouse(80, 85)
        ui.click_and_hold(80, 85)
        assert child.hovered and child.pressed
        group.scale = scales[-1]  # An animation can collapse the group mid-drag.
        ui.drag(end_x, 85, dx=end_x - 80)
        ui.release(end_x, 85)

    assert not child.hovered
    assert not child.pressed
    assert not clicks
    # Transformed coordinates should still fit in a signed 32-bit integer.
    assert all(max(abs(event.x), abs(event.y)) < 2**31 for event in events)


def test_unhandled_press_does_not_capture_outside_release(ui):
    button = ui.add(UIDummy(width=200, height=100))
    area = ui.add(UIScrollArea(width=100, height=100))
    child = area.add(UIWidget(width=100, height=100))
    ui.execute_layout()

    @child.event("on_event")
    def handle_only_release(event):
        return isinstance(event, UIMouseReleaseEvent)

    with record_ui_events(button, "on_click") as clicks:
        ui.click_and_hold(50, 50)
        assert button.pressed
        ui.release(150, 50)

    assert not button.pressed
    assert len(clicks) == 1


def test_scrolling_keeps_custom_mouse_event_data(scroll_setup):
    ui, area, box = scroll_setup

    class DeviceMove(UIMouseMovementEvent):
        def __init__(self, *args, device, **kwargs):
            super().__init__(*args, **kwargs)
            self.device = device

    event = DeviceMove(ui, 50, 20, 3, 4, device="pen")
    with record_ui_events(box, "on_event") as events:
        area.dispatch_ui_event(event)

    moved = events[0]
    assert moved.device == "pen"
    assert (moved.x, moved.y) == (50, 220)
    assert (event.x, event.y) == (50, 20)


def test_mouse_scroll(scroll_setup):
    ui, scroll_area, box = scroll_setup

    ui.on_mouse_scroll(150, 150, 0, 1)

    assert scroll_area.scroll_y == -scroll_area.scroll_speed


def test_mouse_scroll_is_clamped(scroll_setup):
    ui, scroll_area, box = scroll_setup

    ui.on_mouse_scroll(150, 150, 0, -100)

    # scroll range is content height (300) - canvas height (500)
    assert scroll_area.scroll_y == 0

    ui.on_mouse_scroll(150, 150, 0, 100)
    assert scroll_area.scroll_y == -200


def test_keyboard_scrolling_when_hovered(scroll_setup):
    ui, scroll_area, box = scroll_setup
    ui.move_mouse(150, 150)

    ui.on_key_press(arcade.key.DOWN, 0)
    assert scroll_area.scroll_y == -scroll_area.scroll_speed

    ui.on_key_press(arcade.key.UP, 0)
    assert scroll_area.scroll_y == 0

    ui.on_key_press(arcade.key.PAGEDOWN, 0)
    assert scroll_area.scroll_y == -200  # one page (300) clamped to scroll range

    ui.on_key_press(arcade.key.HOME, 0)
    assert scroll_area.scroll_y == 0

    ui.on_key_press(arcade.key.END, 0)
    assert scroll_area.scroll_y == -200


def test_no_keyboard_scrolling_without_hover(scroll_setup):
    ui, scroll_area, box = scroll_setup
    ui.move_mouse(350, 350)

    ui.on_key_press(arcade.key.DOWN, 0)

    assert scroll_area.scroll_y == 0


def test_no_horizontal_keyboard_scrolling_if_content_fits(scroll_setup):
    ui, scroll_area, box = scroll_setup
    ui.move_mouse(150, 150)

    ui.on_key_press(arcade.key.RIGHT, 0)

    assert scroll_area.scroll_x == 0


def test_scroll_speed_via_constructor(ui):
    scroll_area = UIScrollArea(scroll_speed=42.0, invert_scroll=True)

    assert scroll_area.scroll_speed == 42.0
    assert scroll_area.invert_scroll is True

    # defaults come from the class attributes
    default_area = UIScrollArea()
    assert default_area.scroll_speed == UIScrollArea.scroll_speed
    assert default_area.invert_scroll is UIScrollArea.invert_scroll
