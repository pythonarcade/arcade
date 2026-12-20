from pyglet.math import Vec3

from arcade.types.box import LRBTNF


def test_face_centers():
    box = LRBTNF(0, 10, 20, 40, 100, 160)
    assert box.left_face_center == Vec3(0, 30, 130)
    assert box.right_face_center == Vec3(10, 30, 130)
    assert box.bottom_face_center == Vec3(5, 20, 130)
    assert box.top_face_center == Vec3(5, 40, 130)
    assert box.near_face_center == Vec3(5, 30, 100)
    assert box.far_face_center == Vec3(5, 30, 160)
