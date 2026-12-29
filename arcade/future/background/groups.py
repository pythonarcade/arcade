import arcade.gl as gl
from arcade.future.background import Background


class BackgroundGroup:
    """
    If you have many backgrounds which you would like to draw together and move
    together this can help.
    The pos of the Background Group is independent of each Background pos.
    The offset of the BackgroundGroup is the same as each background.
    """

    def __init__(self, backgrounds: list[Background] | None = None):
        self._backgrounds: list[Background] = [] if backgrounds is None else backgrounds

        self._pos = (0.0, 0.0)
        self._offset = (0.0, 0.0)

    @property
    def pos(self):
        return self._pos

    @pos.setter
    def pos(self, value: tuple[float, float]):
        self._pos = value

    @property
    def offset(self):
        return self._offset

    @offset.setter
    def offset(self, value):
        self._offset = value
        for background in self._backgrounds:
            background.texture.offset = value

    def __getitem__(self, item: int):
        return self._backgrounds[item]

    def __setitem__(self, key: int, value: Background):
        self._backgrounds[key] = value

    def __iter__(self):
        return iter(self._backgrounds)

    def add(self, item: Background):
        if item not in self._backgrounds:
            self._backgrounds.append(item)
            item.texture.offset = self._offset
        else:
            print("WARNING: Background already in group")

    def extend(self, items: list[Background]):
        for item in items:
            self.add(item)

    def draw(self):
        for background in self._backgrounds:
            background.draw(self.pos)

    def add_from_file(
        self,
        tex_src: str,
        pos: tuple[float, float] = (0.0, 0.0),
        size: tuple[int, int] | None = None,
        offset: tuple[float, float] = (0.0, 0.0),
        scale: float = 1.0,
        angle: float = 0.0,
        *,
        filters=(gl.NEAREST, gl.NEAREST),
        color: tuple[int, int, int] | None = None,
        color_norm: tuple[float, float, float] | None = None,
        shader: gl.Program | None = None,
        geometry: gl.Geometry | None = None,
    ):
        background = Background.from_file(
            tex_src,
            pos,
            size,
            offset,
            scale,
            angle,
            filters=filters,
            color=color,
            color_norm=color_norm,
            shader=shader,
            geometry=geometry,
        )
        self.add(background)


def _check_depth(depth: float) -> float:
    """Raise a ValueError for a depth of 0, which ParallaxGroup can't divide by."""
    if depth == 0:
        raise ValueError(
            "A ParallaxGroup depth can't be 0. For a layer that doesn't scroll, use float('inf')."
        )
    return depth


class ParallaxGroup:
    """
    Scroll each background from its initial texture offset by the group's
    offset divided by the layer's depth. For example, a layer starting at
    (8, 0) with depth 2 moves to (18, 0) when the group offset is (20, 0).
    A layer regains its initial texture offset when it leaves the group.

    A depth can't be 0. For a layer that doesn't scroll, such as a distant sky,
    use ``float("inf")``.
    """

    def __init__(
        self,
        backgrounds: list[Background] | None = None,
        depths: list[float] | None = None,
    ):
        self._backgrounds: list[Background] = [] if backgrounds is None else backgrounds.copy()
        self._depths: list[float] = [] if depths is None else depths.copy()

        if len(self._backgrounds) != len(self._depths):
            raise ValueError("The number of backgrounds does not equal the number of depth values")
        for depth in self._depths:
            _check_depth(depth)

        self._initial_offsets = [layer.texture.offset for layer in self._backgrounds]
        self._pos = (0.0, 0.0)
        self._offset = (0.0, 0.0)

    @property
    def pos(self) -> tuple[float, float]:
        return self._pos

    @pos.setter
    def pos(self, value: tuple[float, float]):
        self._pos = value

    @property
    def offset(self) -> tuple[float, float]:
        return self._offset

    @offset.setter
    def offset(self, value: tuple[float, float]):
        self._offset = value
        for index in range(len(self._backgrounds)):
            self._apply_offset(index)

    def _apply_offset(self, index: int) -> None:
        x, y = self._initial_offsets[index]
        dx, dy = self._offset
        depth = self._depths[index]
        self._backgrounds[index].texture.offset = x + dx / depth, y + dy / depth

    def _restore_offset(self, layer: Background, initial_offset: tuple[float, float]) -> None:
        # During a swap the same layer can temporarily occupy two slots.
        if layer in self._backgrounds:
            self._apply_offset(self._backgrounds.index(layer))
        else:
            layer.texture.offset = initial_offset

    def __getitem__(self, item: int):
        return self._backgrounds[item], self._depths[item]

    def __setitem__(self, key: int, value: Background | float):
        if isinstance(value, float | int):
            self._depths[key] = _check_depth(value)
        elif self._backgrounds[key] is not value:
            previous = self._backgrounds[key]
            if value in self._backgrounds:
                initial_offset = self._initial_offsets[self._backgrounds.index(value)]
            else:
                initial_offset = value.texture.offset
            self._backgrounds[key] = value
            self._restore_offset(previous, self._initial_offsets[key])
            self._initial_offsets[key] = initial_offset
        self._apply_offset(key)

    def add(self, item: Background, depth: float = 1.0):
        _check_depth(depth)
        if item not in self._backgrounds:
            self._backgrounds.append(item)
            self._depths.append(depth)
            self._initial_offsets.append(item.texture.offset)
            self._apply_offset(-1)
        else:
            print("WARNING: Background already in group")

    def remove(self, item: Background):
        index = self._backgrounds.index(item)
        self._backgrounds.pop(index)
        self._depths.pop(index)
        self._restore_offset(item, self._initial_offsets.pop(index))

    def change_depth(self, item: Background, new_depth: float):
        self[self._backgrounds.index(item)] = new_depth

    def extend(self, items: list[Background], depths: list[float]):
        for index, item in enumerate(items):
            self.add(item, depths[index])

    def draw(self):
        for background in self._backgrounds:
            background.draw(self.pos)

    def add_from_file(
        self,
        tex_src: str,
        pos: tuple[float, float] = (0.0, 0.0),
        size: tuple[int, int] | None = None,
        depth: float = 1,
        offset: tuple[float, float] = (0.0, 0.0),
        scale: float = 1.0,
        angle: float = 0.0,
        *,
        filters=(gl.NEAREST, gl.NEAREST),
        color: tuple[int, int, int] | None = None,
        color_norm: tuple[float, float, float] | None = None,
        shader: gl.Program | None = None,
        geometry: gl.Geometry | None = None,
    ):
        background = Background.from_file(
            tex_src,
            pos,
            size,
            offset,
            scale,
            angle,
            filters=filters,
            color=color,
            color_norm=color_norm,
            shader=shader,
            geometry=geometry,
        )
        self.add(background, depth)
