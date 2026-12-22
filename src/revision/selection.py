from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from revision.paths import SELECTION


@dataclass(frozen=True)
class Selection:
    takes: tuple[str, ...]
    chosen_take: str
    chosen_first_cycle: int
    dancing: tuple[str, ...]
    audiencing: tuple[str, ...]
    all_modes: tuple[str, ...]
    phase_bandwidth: float
    period_bandwidth: float
    ioi_bandwidth: float
    ioi_minimum: float
    bootstrap_draws: int
    seed: int
    period_selector: str
    tempo_bootstrap_draws: int
    voice_channels: tuple[str, ...]
    held: frozenset[str]

    @classmethod
    def load(cls, path: Path = SELECTION) -> "Selection":
        with path.open("rb") as handle:
            raw = tomllib.load(handle)
        fig01 = raw["fig01"]
        modes = raw["modes"]
        analysis = raw["analysis"]
        return cls(
            takes=tuple(fig01["takes"]),
            chosen_take=str(fig01["chosen_take"]),
            chosen_first_cycle=int(fig01["chosen_first_cycle"]),
            dancing=tuple(modes["dancing"]),
            audiencing=tuple(modes["audiencing"]),
            all_modes=tuple(modes["all"]),
            phase_bandwidth=float(analysis["phase_bandwidth"]),
            period_bandwidth=float(analysis["period_bandwidth"]),
            ioi_bandwidth=float(analysis["ioi_bandwidth"]),
            ioi_minimum=float(analysis["ioi_minimum"]),
            bootstrap_draws=int(analysis["bootstrap_draws"]),
            seed=int(analysis["seed"]),
            period_selector=str(analysis["period_selector"]),
            tempo_bootstrap_draws=int(analysis["tempo_bootstrap_draws"]),
            voice_channels=tuple(raw["voice"]["channels"]),
            held=frozenset(raw["held"]["ids"]),
        )
