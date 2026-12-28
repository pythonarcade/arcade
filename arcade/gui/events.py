from dataclasses import dataclass
from typing import Any

from pyglet.math import Vec2


@dataclass
class UIEvent:
    """An event created by the GUI system.

    Can be passed as follows:

    .. code-block:: python

       widget.dispatch("on_event", event)

    An event always has a source. This is the UIManager for general input
    events, but will be the specific widget in case of events like click
    events.

    Args:
        source: The source of the event.
    """

    source: Any


@dataclass
class UIMouseEvent(UIEvent):
    """Base class for all UI mouse events.

    Args:
        x: The x coordinate of the mouse.
        y: The y coordinate of the mouse.
    """

    x: int
    y: int

    # A viewport exit has no position to transform in nested render groups.
    _outside_viewport = False

    @property
    def pos(self) -> Vec2:
        """Return the position as tuple (x, y)"""
        return Vec2(self.x, self.y)


@dataclass
class UIMouseMovementEvent(UIMouseEvent):
    """Triggered when the mouse is moved.

    Args:
        dx: The change in x coordinate.
        dy: The change in y coordinate.
    """

    dx: int
    dy: int


@dataclass
class UIMousePressEvent(UIMouseEvent):
    """Triggered when a mouse button(left, right, middle) is pressed.

    Args:
        button: The button pressed.
        modifiers: The modifiers pressed.
    """

    button: int
    modifiers: int


@dataclass
class UIMouseDragEvent(UIMouseEvent):
    """Triggered when the mouse moves while one of its buttons being pressed.

    Args:
        dx: The change in x coordinate.
        dy: The change in y coordinate.
        buttons: The buttons pressed.
        modifiers: The modifiers pressed.
    """

    dx: int
    dy: int
    buttons: int
    modifiers: int


@dataclass
class UIMouseReleaseEvent(UIMouseEvent):
    """Triggered when a mouse button is released.

    Args:
        button: The button released.
        modifiers: The modifiers pressed
    """

    button: int
    modifiers: int


@dataclass
class UIMouseScrollEvent(UIMouseEvent):
    """Triggered by rotating the scroll wheel on the mouse.

    Args:
        scroll_x: The horizontal scroll amount.
        scroll_y: The vertical scroll
    """

    scroll_x: int
    scroll_y: int


@dataclass
class UIKeyEvent(UIEvent):
    """Base class for all keyboard-centric UI events.

    Args:
        symbol: The key pressed.
        modifiers: The modifiers pressed.
    """

    symbol: int
    modifiers: int


@dataclass
class UIKeyPressEvent(UIKeyEvent):
    """Triggered when a key is pressed."""

    pass


@dataclass
class UIKeyReleaseEvent(UIKeyEvent):
    """Triggered when a key is released."""

    pass


@dataclass
class UITextEvent(UIEvent):
    """Base class for text-related events.

    It holds no data of its own.
    """

    pass


@dataclass
class UITextInputEvent(UITextEvent):
    """Triggered whenever the user inputs any text.

    Usually, this will be after :py:class:`UIKeyPressEvent` and before a
    :py:class:`UIKeyReleaseEvent`. It may also occur when:

    * the user holds down a key to repeat letters or spaces
    * a platform-specific input method, such as pen input on a tablet PC

    To learn more, see pyglet's `relevant documentation <https://pyglet.readthedocs.io/en/development/modules/window.html#pyglet.window.Window.on_text>`_.

    Args:
        text: The text inputted. Often a single character.
    """

    text: str


@dataclass
class UITextMotionEvent(UITextEvent):
    """Triggered when text cursor moves.

    Args:
        motion: The motion of the cursor
    """

    motion: Any


@dataclass
class UITextMotionSelectEvent(UITextEvent):
    """Triggered when the text cursor moves selecting the text with it.

    Args:
        selection: The selection of the cursor
    """

    selection: Any


@dataclass
class UIOnClickEvent(UIMouseEvent):
    """Triggered when a widget is clicked.

    Args:
        button: The button clicked.
        modifiers: The modifiers pressed.
    """

    button: int
    modifiers: int


@dataclass
class UIOnUpdateEvent(UIEvent):
    """Arcade on_update callback passed as :class:`UIEvent`.

    Args:
        dt: Time since last update
    """

    dt: int


@dataclass
class UIOnChangeEvent(UIEvent):
    """Value of a widget changed.

    Args:
        old_value: The old value.
        new_value: The new value.
    """

    old_value: Any
    new_value: Any


@dataclass
class UIOnActionEvent(UIEvent):
    """Notification about an action.

    Args:
        action: Value describing the action, mostly a string
    """

    action: Any


@dataclass
class UIControllerEvent(UIEvent):
    """Base class for all UI controller events.

    Args:
        source: The controller that triggered the event.
    """


@dataclass
class UIControllerConnectEvent(UIControllerEvent):
    """Triggered when a controller is connected.

    Args:
        source: The controller that triggered the event.
    """


@dataclass
class UIControllerDisconnectEvent(UIControllerEvent):
    """Triggered when a controller is disconnected.

    Args:
        source: The controller that triggered the event.
    """


@dataclass
class UIControllerStickEvent(UIControllerEvent):
    """Triggered when a controller stick is moved.

    Args:
        name: The name of the stick.
        vector: The value of the stick.
    """

    name: str
    vector: Vec2


@dataclass
class UIControllerTriggerEvent(UIControllerEvent):
    """Triggered when a controller trigger is moved.

    Args:
        name: The name of the trigger.
        value: The value of the trigger.
    """

    name: str
    value: float


@dataclass
class UIControllerButtonEvent(UIControllerEvent):
    """Triggered when a controller button used.

    Args:
        button: The name of the button.
    """

    button: str


@dataclass
class UIControllerButtonPressEvent(UIControllerButtonEvent):
    """Triggered when a controller button is pressed.

    Args:
        button: The name of the button.
    """


@dataclass
class UIControllerButtonReleaseEvent(UIControllerButtonEvent):
    """Triggered when a controller button is released.

    Args:
        button: The name of the button.
    """


@dataclass
class UIControllerDpadEvent(UIControllerEvent):
    """Triggered when a controller dpad is moved.

    Args:
        vector: The value of the dpad.
    """

    vector: Vec2
