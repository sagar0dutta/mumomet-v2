"""Cached calls into mumomet. No second copy of the estimators."""

from __future__ import annotations

from functools import cached_property

import numpy as np

from revision.paths import ensure_mumomet_importable
from revision.selection import Selection

ensure_mumomet_importable()

from mumomet.config import Settings  # noqa: E402
from mumomet.figures.context import FigureContext  # noqa: E402
from mumomet.processing.ioi import interval_take_groups, pooled_foot_take_groups  # noqa: E402
from mumomet.processing.periodicity import modality_periodicity  # noqa: E402
from mumomet.processing.weighting import (  # noqa: E402
    PIECES,
    kde_bands,
    period_curve_bands,
    pieces_in_mask,
    recording_phase_bands,
    weighted_phase_bands,
)


class Session:
    def __init__(self, selection: Selection | None = None):
        self.selection = selection or Selection.load()
        self._phase: dict[tuple, tuple] = {}
        self._ioi: dict[tuple, tuple] = {}
        self._period: dict[tuple, object] = {}

    @cached_property
    def settings(self) -> Settings:
        return Settings.discover()

    @cached_property
    def context(self) -> FigureContext:
        context = FigureContext(self.settings)
        context.weighted = True
        return context

    @property
    def metadata(self):
        return self.context.presentation.metadata

    def mask(self, modes: tuple[str, ...], **filters) -> np.ndarray:
        selected = np.zeros(len(self.metadata), dtype=bool)
        for mode in modes:
            selected |= self.metadata.mask(mode=mode, **filters)
        return selected

    def phase(self, modes: tuple[str, ...], rows: tuple[str, ...], *, equal_pieces: bool, **filters):
        key = (modes, rows, equal_pieces, tuple(sorted(filters.items())))
        if key not in self._phase:
            mask = self.mask(modes, **filters)
            bandwidth = self.selection.phase_bandwidth
            draws = self.selection.bootstrap_draws
            if equal_pieces:
                curves, bands = weighted_phase_bands(
                    self.context.trajectories,
                    self.metadata,
                    mask,
                    rows,
                    bandwidth=bandwidth,
                    pieces=pieces_in_mask(self.metadata, mask),
                    draws=draws,
                    seed=self.selection.seed,
                )
            else:
                curves, bands = recording_phase_bands(
                    self.context.trajectories,
                    self.metadata,
                    mask,
                    rows,
                    bandwidth=bandwidth,
                    draws=draws,
                    seed=self.selection.seed,
                )
            self._phase[key] = (curves, bands, mask)
        return self._phase[key]

    def ioi(self, kind: str, modes: tuple[str, ...], *, piece: str | None = None, equal_pieces: bool = True):
        """kind is 'drums' (J1, J2, Dun intervals pooled), 'feet', or one instrument name."""

        key = (kind, modes, piece, equal_pieces)
        if key not in self._ioi:
            grid = np.arange(0, 4.0001, 0.005)
            if kind == "feet":
                groups = pooled_foot_take_groups(
                    self.context.presentation,
                    modes,
                    None if piece is None and not equal_pieces else (piece,) if piece else PIECES,
                )
            else:
                instruments = ("Dun", "J1", "J2") if kind == "drums" else (kind,)
                groups = interval_take_groups(
                    self.context.iois,
                    instruments,
                    modes=modes,
                    pieces=None if piece is None and not equal_pieces else (piece,) if piece else PIECES,
                )
            if piece is not None or not equal_pieces:
                curve, band = kde_bands(
                    groups,
                    grid,
                    self.selection.ioi_bandwidth,
                    equal_pieces=False,
                    maximum=float(grid.max()),
                    draws=self.selection.bootstrap_draws,
                    seed=self.selection.seed,
                )
            else:
                curve, band = kde_bands(
                    groups,
                    grid,
                    self.selection.ioi_bandwidth,
                    equal_pieces=True,
                    maximum=float(grid.max()),
                    draws=self.selection.bootstrap_draws,
                    seed=self.selection.seed,
                )
            self._ioi[key] = (grid, curve, band)
        return self._ioi[key]

    def body_periods(self, modes: tuple[str, ...]):
        key = ("body", modes)
        if key not in self._period:
            self._period[key] = self.context.body_periods_for(modes)
        return self._period[key]

    def drum_periods(self, modes: tuple[str, ...]):
        """Same estimator as mumomet. The file is the corpus copy named by the user."""

        key = ("drum", modes)
        if key not in self._period:
            from revision.paths import CORPUS
            from mumomet.io.matlab import load_array_dataset

            data, metadata, _fields = load_array_dataset(
                CORPUS / "data" / "drum_envelope" / "cluster_drum_envelope_08jun.mat",
                data_field="envelopes",
                extra_fields=("drum_labels",),
            )
            self._period[key] = modality_periodicity(
                data,
                metadata,
                ("M-Dun", "M-Jem-1", "M-Jem-2", "P-Dun", "P-Jem-1", "P-Jem-2"),
                selector=self.selection.period_selector,
                bandwidth=self.selection.period_bandwidth,
                channel_indices=(0, 1, 2),
                modes=modes,
            )
        return self._period[key]

    def voice_periods(self):
        """Pitch only. The file is already the group-dance song."""

        if "voice" not in self._period:
            data, metadata, _fields = self.context.voice
            labels = ("Pitch", "Envelope")
            indices = tuple(labels.index(name) for name in self.selection.voice_channels)
            self._period["voice"] = modality_periodicity(
                data,
                metadata,
                labels,
                selector=self.selection.period_selector,
                bandwidth=self.selection.period_bandwidth,
                channel_indices=indices,
            )
        return self._period["voice"]

    def period_curve(self, result, *, key: str | None = None):
        return period_curve_bands(
            result,
            self.selection.period_bandwidth,
            equal_pieces=True,
            draws=self.selection.bootstrap_draws,
            seed=self.selection.seed,
            key=key,
        )
