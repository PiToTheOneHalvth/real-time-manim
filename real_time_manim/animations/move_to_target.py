from real_time_manim.animations.transform import Transform


class MoveToTarget(Transform):
    def __init__(self, mobject, **kwargs):
        # CE's ``check_validity_of_input`` tests ``hasattr(mobject, "target")``,
        # which is always true (``Mobject.target`` starts as None), so the check
        # never fired and ``None`` reached ``Transform.begin()``, which crashed
        # with ``AttributeError: 'NoneType' object has no attribute 'copy'``.
        # Check the value instead and raise the error CE meant to raise.
        if getattr(mobject, 'target', None) is None:
            raise ValueError(
                "MoveToTarget called on a mobject without a 'target'; call "
                "generate_target() first")
        super().__init__(mobject, mobject.target, **kwargs)
