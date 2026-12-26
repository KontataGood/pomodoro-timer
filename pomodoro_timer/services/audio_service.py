"""Воспроизведение звуков с ленивой загрузкой ресурсов."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtCore import QObject, QUrl
if TYPE_CHECKING:
    from PySide6.QtMultimedia import QSoundEffect


def _sound_effect_type():
    from PySide6.QtMultimedia import QSoundEffect
    return QSoundEffect


class AudioService(QObject):
    _names = ("classic", "soft", "digital")

    def __init__(self, assets_dir: Path, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._assets_dir = assets_dir
        self._effects: dict[str, QSoundEffect] = {}
        self._pending: set[str] = set()

    def _effect(self, name: str) -> QSoundEffect:
        if name not in self._effects:
            effect = _sound_effect_type()(self)
            self._effects[name] = effect
            effect.statusChanged.connect(lambda: self._on_status(name))
            effect.setVolume(1.0)
            effect.setSource(QUrl.fromLocalFile(str(
                self._assets_dir / "sounds" / f"{name}.wav"
            )))
        return self._effects[name]

    def _on_status(self, name: str) -> None:
        if name not in self._pending:
            return
        effect = self._effects[name]
        status = effect.status()
        if status == type(effect).Status.Ready:
            self._pending.discard(name)
            effect.stop()
            effect.play()
        elif status == type(effect).Status.Error:
            self._pending.discard(name)

    def _play(self, name: str) -> None:
        effect = self._effect(name)
        self._pending.add(name)
        self._on_status(name)

    def play_completion(self, name: str) -> None:
        self._play(name if name in self._names else "classic")

    def preview(self, name: str | None) -> None:
        if name in self._names:
            self._play(name)
