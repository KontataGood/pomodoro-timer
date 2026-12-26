"""Воспроизведение звуков завершения и предварительного прослушивания."""
from pathlib import Path

from PySide6.QtCore import QObject, QUrl
from PySide6.QtMultimedia import QSoundEffect


class AudioService(QObject):
    def __init__(self, assets_dir: Path, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._effects: dict[str, QSoundEffect] = {}
        for name in ("classic", "soft", "digital"):
            effect = QSoundEffect(self)
            effect.setSource(QUrl.fromLocalFile(str(assets_dir / "sounds" / f"{name}.wav")))
            effect.setVolume(1.0)
            self._effects[name] = effect

    def play_completion(self, name: str) -> None:
        self._play(self._effects.get(name, self._effects["classic"]))

    def preview(self, name: str | None) -> None:
        self._play(self._effects.get(name))

    @staticmethod
    def _play(effect: QSoundEffect | None) -> None:
        if effect is not None:
            effect.stop()
            effect.play()
