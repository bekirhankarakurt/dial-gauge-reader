"""Linear dial calibration: maps a needle angle to a gauge value and back.

Angles are in degrees, measured clockwise from the 12 o'clock position of the dial.
The scale starts at ``min_angle`` (value ``min_value``) and sweeps clockwise to
``max_angle`` (value ``max_value``). A typical pressure gauge uses
``min_angle=-135`` and ``max_angle=135``, which is a 270 degree sweep through 12 o'clock.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Calibration:
    """Linear dial calibration.

    Attributes:
        min_angle: Needle angle (degrees, clockwise from 12 o'clock) at the scale minimum.
        max_angle: Needle angle at the scale maximum. The sweep is taken clockwise
            from ``min_angle``.
        min_value: Gauge value at the scale minimum.
        max_value: Gauge value at the scale maximum.
        unit: Unit label, for example ``"bar"`` or ``"C"``.
    """

    min_angle: float = -135.0
    max_angle: float = 135.0
    min_value: float = 0.0
    max_value: float = 100.0
    unit: str = ""

    def __post_init__(self) -> None:
        """Reject a degenerate scale with identical minimum and maximum values."""
        if self.max_value == self.min_value:
            raise ValueError("max_value must differ from min_value")

    @property
    def sweep(self) -> float:
        """Clockwise angular span from ``min_angle`` to ``max_angle``.

        Returns:
            The span in degrees, in (0, 360]. Identical angles give a full 360 degree sweep.
        """
        span = (self.max_angle - self.min_angle) % 360.0
        return span if span != 0.0 else 360.0

    def angle_to_value(self, angle: float) -> tuple[float, bool]:
        """Map a needle angle to a gauge value.

        Args:
            angle: Needle angle in degrees, clockwise from 12 o'clock. Any real value is
                accepted and wrapped modulo 360.

        Returns:
            A tuple ``(value, in_range)``. Angles inside the dead zone (outside the sweep)
            are clamped to the nearer scale end and ``in_range`` is False.
        """
        offset = (angle - self.min_angle) % 360.0
        if offset <= self.sweep:
            fraction = offset / self.sweep
            return self.min_value + fraction * (self.max_value - self.min_value), True
        dist_to_max = offset - self.sweep
        dist_to_min = 360.0 - offset
        end = self.max_value if dist_to_max <= dist_to_min else self.min_value
        return end, False

    def value_to_angle(self, value: float) -> float:
        """Map a gauge value to the needle angle.

        Args:
            value: Gauge value. Values outside the scale extrapolate linearly.

        Returns:
            The needle angle in degrees, normalised to the interval [-180, 180).
        """
        fraction = (value - self.min_value) / (self.max_value - self.min_value)
        angle = self.min_angle + fraction * self.sweep
        return (angle + 180.0) % 360.0 - 180.0

    def to_dict(self) -> dict[str, Any]:
        """Return the calibration as a plain dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Calibration:
        """Build a calibration from a dictionary with the same keys as ``to_dict``."""
        return cls(**data)
