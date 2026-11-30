import runpy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import arcade

RAYCASTING_DIR = Path(arcade.__file__).parent.parent / "doc" / "tutorials" / "raycasting"


@pytest.mark.parametrize("scale", [1, 1.5, 2])
def test_raycasting_light_matches_player(ctx, monkeypatch, scale):
    monkeypatch.chdir(RAYCASTING_DIR)
    game_class = runpy.run_path("step_06.py")["MyGame"]
    window_size = (160, 120)
    framebuffer_size = tuple(int(dimension * scale) for dimension in window_size)
    output = ctx.framebuffer(color_attachments=[ctx.texture(framebuffer_size, components=4)])
    game = SimpleNamespace(
        get_size=lambda: window_size,
        get_framebuffer_size=lambda: framebuffer_size,
        player_sprite=SimpleNamespace(position=(120, 80)),
        use=output.use,
        clear=output.clear,
        wall_list=Mock(),
        bomb_list=Mock(),
        player_list=Mock(),
    )
    game_class.load_shader(game)
    game_class.on_draw(game)

    # Sample the framebuffer pixel at the light's logical center.
    x, y = (int(coordinate * scale) for coordinate in game.player_sprite.position)
    _, green, _ = output.read(viewport=(x, y, 1, 1))
    assert green == pytest.approx(arcade.color.AMAZON[1], abs=2)


@pytest.mark.parametrize("step", ["step_07.py", "step_08.py"])
def test_raycasting_resizes_scene_buffers(ctx, monkeypatch, step):
    monkeypatch.chdir(RAYCASTING_DIR)
    game_class = runpy.run_path(step)["MyGame"]
    game = SimpleNamespace(
        get_size=lambda: (160, 120),
        camera_sprites=Mock(),
        camera_gui=Mock(),
    )
    game_class.load_shader(game)
    game_class.on_resize(game, 240, 180)

    for channel in (game.channel0, game.channel1):
        assert channel.color_attachments[0].size == (240, 180)
        assert channel.viewport == (0, 0, 240, 180)
