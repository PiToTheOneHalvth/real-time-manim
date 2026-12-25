"""Animations related to rotation."""

from __future__ import annotations

__all__ = ["Rotating", "Rotate"]

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np

from ..animation.animation import Animation
from ..animation.transform import Transform
from ..constants import OUT, PI, TAU
from ..utils.rate_functions import linear
from ..utils.space_ops import rotation_matrix

if TYPE_CHECKING:
    from ..mobject.mobject import Mobject
    from ..mobject.opengl.opengl_mobject import OpenGLMobject
    from ..typing import Point3DLike, Vector3DLike

_FAST_SURFACE_MIN_FACES = 512


def _dense_surface_faces(mobject: Mobject) -> list | None:
    """Faces of a dense ``Surface`` root, or ``None`` for anything else."""
    if not (hasattr(mobject, "list_of_faces")
            and callable(getattr(mobject, "func", None))):
        return None
    faces = getattr(mobject, "list_of_faces", None)
    if not faces or len(faces) < _FAST_SURFACE_MIN_FACES:
        return None
    subs = getattr(mobject, "submobjects", None)
    if subs is None or len(subs) != len(faces):
        return None
    try:
        for face in faces:
            pts = face.points
            if not isinstance(pts, np.ndarray) or pts.shape != (16, 3):
                return None
    except Exception:
        return None
    return faces


class Rotating(Animation):
    """Animation that rotates a Mobject.

    Parameters
    ----------
    mobject
        The mobject to be rotated.
    angle
        The rotation angle in radians. Predefined constants such as ``DEGREES``
        can also be used to specify the angle in degrees.
    axis
        The rotation axis as a numpy vector.
    about_point
        The rotation center.
    about_edge
        If ``about_point`` is ``None``, this argument specifies
        the direction of the bounding box point to be taken as
        the rotation center.
    run_time
        The duration of the animation in seconds.
    rate_func
        The function defining the animation progress based on the relative
        runtime (see :mod:`~.rate_functions`) .
    **kwargs
        Additional keyword arguments passed to :class:`~.Animation`.

    Examples
    --------
    .. manim:: RotatingDemo

        class RotatingDemo(Scene):
            def construct(self):
                circle = Circle(radius=1, color=BLUE)
                line = Line(start=ORIGIN, end=RIGHT)
                arrow = Arrow(start=ORIGIN, end=RIGHT, buff=0, color=GOLD)
                vg = VGroup(circle,line,arrow)
                self.add(vg)
                anim_kw = {"about_point": arrow.get_start(), "run_time": 1}
                self.play(Rotating(arrow, 180*DEGREES, **anim_kw))
                self.play(Rotating(arrow, PI, **anim_kw))
                self.play(Rotating(vg, PI, about_point=RIGHT))
                self.play(Rotating(vg, PI, axis=UP, about_point=ORIGIN))
                self.play(Rotating(vg, PI, axis=RIGHT, about_edge=UP))
                self.play(vg.animate.move_to(ORIGIN))

    .. manim:: RotatingDifferentAxis

        class RotatingDifferentAxis(ThreeDScene):
            def construct(self):
                axes = ThreeDAxes()
                cube = Cube()
                arrow2d = Arrow(start=[0, -1.2, 1], end=[0, 1.2, 1], color=YELLOW_E)
                cube_group = VGroup(cube,arrow2d)
                self.set_camera_orientation(gamma=0, phi=40*DEGREES, theta=40*DEGREES)
                self.add(axes, cube_group)
                play_kw = {"run_time": 1.5}
                self.play(Rotating(cube_group, PI), **play_kw)
                self.play(Rotating(cube_group, PI, axis=UP), **play_kw)
                self.play(Rotating(cube_group, 180*DEGREES, axis=RIGHT), **play_kw)
                self.wait(0.5)

    See also
    --------
    :class:`~.Rotate`, :meth:`~.Mobject.rotate`

    """

    def __init__(
        self,
        mobject: Mobject,
        angle: float = TAU,
        axis: Vector3DLike = OUT,
        about_point: Point3DLike | None = None,
        about_edge: Vector3DLike | None = None,
        run_time: float = 5,
        rate_func: Callable[[float], float] = linear,
        **kwargs: Any,
    ) -> None:
        self.angle = angle
        self.axis = axis
        self.about_point = about_point
        self.about_edge = about_edge
        super().__init__(mobject, run_time=run_time, rate_func=rate_func, **kwargs)

    def interpolate_mobject(self, alpha: float) -> None:
        self.mobject.become(self.starting_mobject)
        self.mobject.rotate(
            self.rate_func(alpha) * self.angle,
            axis=self.axis,
            about_point=self.about_point,
            about_edge=self.about_edge,
        )


class Rotate(Transform):
    """Animation that rotates a Mobject.

    Parameters
    ----------
    mobject
        The mobject to be rotated.
    angle
        The rotation angle.
    axis
        The rotation axis as a numpy vector.
    about_point
        The rotation center.
    about_edge
        If ``about_point`` is ``None``, this argument specifies
        the direction of the bounding box point to be taken as
        the rotation center.

    Examples
    --------
    .. manim:: UsingRotate

        class UsingRotate(Scene):
            def construct(self):
                self.play(
                    Rotate(
                        Square(side_length=0.5).shift(UP * 2),
                        angle=2*PI,
                        about_point=ORIGIN,
                        rate_func=linear,
                    ),
                    Rotate(Square(side_length=0.5), angle=2*PI, rate_func=linear),
                    )

    See also
    --------
    :class:`~.Rotating`, :meth:`~.Mobject.rotate`

    """

    def __init__(
        self,
        mobject: Mobject,
        angle: float = PI,
        axis: Vector3DLike = OUT,
        about_point: Point3DLike | None = None,
        about_edge: Vector3DLike | None = None,
        **kwargs: Any,
    ) -> None:
        if "path_arc" not in kwargs:
            kwargs["path_arc"] = angle
        if "path_arc_axis" not in kwargs:
            kwargs["path_arc_axis"] = axis
        self.angle = angle
        self.axis = axis
        self.about_edge = about_edge
        self.about_point = about_point
        if self.about_point is None:
            self.about_point = mobject.get_center()
        super().__init__(mobject, path_arc_centers=self.about_point, **kwargs)

        # A dense Surface rotated by Rotate was re-deriving 9,800 faces
        # through Transform copies and `family_members_with_points()` every
        # frame (~156 ms/frame on Linux).  The same motion is a rigid rotation
        # of one contiguous (faces, 16, 3) array, which the GPU Surface path
        # consumes directly.  Only use it for the plain rotation path; any
        # custom path/rate/lag stays on Transform's exact implementation.
        self._rtm_fast_surface = None
        if (self.path_arc == self.angle
                and "path_func" not in kwargs
                and float(getattr(self, "lag_ratio", 0.0) or 0.0) == 0.0
                and _dense_surface_faces(mobject) is not None):
            self._rtm_fast_surface = True
            self._rtm_fast_path_ref = self.path_func
            self._rtm_fast_centers = self.path_arc_centers

    def _rtm_fast_ok(self) -> bool:
        return (self._rtm_fast_surface is not None
                and self.path_func is self._rtm_fast_path_ref
                and self.path_arc == self.angle
                and self.path_arc_centers is self._rtm_fast_centers)

    def _rtm_prepare_fast(self) -> None:
        faces = _dense_surface_faces(self.mobject)
        if faces is None:
            raise ValueError("not a dense Surface")
        shared = self.mobject.__dict__.get("_rtm_shared_face_points")
        if (isinstance(shared, np.ndarray)
                and shared.shape == (len(faces), 16, 3)
                and shared.dtype is np.dtype(np.float64)
                and shared.flags.c_contiguous
                and faces[0].points.base is shared
                and faces[len(faces) // 2].points.base is shared
                and faces[-1].points.base is shared
                and faces[0].points.shape == (16, 3)
                and faces[-1].points.shape == (16, 3)):
            Q = shared
        else:
            Q = np.stack([np.asarray(face.points, dtype=np.float64)
                          for face in faces])
        self._rtm_fast_faces = faces
        self._rtm_fast_Q = Q
        self._rtm_fast_Q0 = Q.copy()
        self._rtm_fast_Qf = Q.reshape(-1, 3)
        self._rtm_fast_Q0f = self._rtm_fast_Q0.reshape(-1, 3)
        self._rtm_fast_pivot = np.asarray(
            self.about_point, dtype=np.float64).reshape(3)
        self._rtm_fast_views = [Q[i] for i in range(len(faces))]
        for face, view in zip(faces, self._rtm_fast_views):
            face.points = view
        try:
            self.mobject.__dict__["_rtm_shared_face_points"] = Q
        except Exception:
            pass

    def _rtm_attach_views(self) -> None:
        faces = self._rtm_fast_faces
        views = self._rtm_fast_views
        if (faces[0].points is not views[0]
                or faces[len(faces) // 2].points is not views[len(faces) // 2]
                or faces[-1].points is not views[-1]):
            for face, view in zip(faces, views):
                face.points = view

    def begin(self) -> None:
        if not self._rtm_fast_ok():
            self._rtm_fast_surface = None
            super().begin()
            return
        try:
            self._rtm_prepare_fast()
        except Exception:
            self._rtm_fast_surface = None
            super().begin()
            return
        # Transform.begin would deep-copy the 9,800-face Surface twice and
        # build a rotated target; the rigid-rotation path needs only the
        # start array captured above.
        self.starting_mobject = self.mobject
        self.target_mobject = self.mobject
        self.target_copy = self.mobject
        if getattr(self, "suspend_mobject_updating", True):
            # Dense Surface: setting the root flag is enough for
            # _run_mobject_updaters (it prunes a suspended subtree).  The
            # recursive suspend/resume walks 9,800 faces twice per play and
            # measured ~0.05 s on Windows.
            self.mobject.updating_suspended = True
        self.interpolate(0)

    def finish(self) -> None:
        if self._rtm_fast_surface is None:
            super().finish()
            return
        self.interpolate(1)
        if getattr(self, "suspend_mobject_updating", True):
            self.mobject.updating_suspended = False

    def interpolate_mobject(self, alpha: float) -> None:
        if self._rtm_fast_surface is None:
            super().interpolate_mobject(alpha)
            return
        self._rtm_attach_views()
        sub_alpha = self.get_sub_alpha(alpha, 0, 1)
        R = rotation_matrix(sub_alpha * self.angle, self.axis)
        RT = np.ascontiguousarray(R.T)
        out = self._rtm_fast_Qf
        from real_time_manim.utils.rotate import rotate_points_3d
        Rarr = np.ascontiguousarray(R, dtype=np.float64)
        piv = np.ascontiguousarray(self._rtm_fast_pivot, dtype=np.float64)
        if not rotate_points_3d(out, self._rtm_fast_Q0f, len(out), Rarr, piv):
            np.matmul(self._rtm_fast_Q0f, RT, out=out)
            shift = self._rtm_fast_pivot - R @ self._rtm_fast_pivot
            out += shift

    def create_target(self) -> Mobject | OpenGLMobject:
        if self._rtm_fast_surface is not None:
            return self.mobject
        target = self.mobject.copy()
        target.rotate(
            self.angle,
            axis=self.axis,
            about_point=self.about_point,
            about_edge=self.about_edge,
        )
        return target
