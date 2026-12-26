from enum import Enum

import pytest

from pomodoro_timer.services import audio_service


class FakeSignal:
    def __init__(self):
        self.callbacks = []

    def connect(self, callback):
        self.callbacks.append(callback)

    def emit(self):
        for callback in self.callbacks:
            callback()


class FakeSoundEffect:
    class Status(Enum):
        Loading = 1
        Ready = 2
        Error = 3

    initial_status = Status.Ready

    def __init__(self, parent):
        self.calls = []
        self.statusChanged = FakeSignal()
        self._status = self.initial_status

    def status(self):
        return self._status

    def change_status(self, status):
        self._status = status
        self.statusChanged.emit()

    def setSource(self, source):
        self.source = source

    def setVolume(self, volume):
        self.volume = volume

    def stop(self):
        self.calls.append("stop")

    def play(self):
        self.calls.append("play")


@pytest.fixture
def audio(qapp, monkeypatch, tmp_path):
    monkeypatch.setattr(audio_service, "_sound_effect_type", lambda: FakeSoundEffect)
    return audio_service.AudioService(tmp_path)


@pytest.mark.parametrize("name", ["classic", "soft", "digital"])
def test_completion_sound(audio, name):
    assert not audio._effects
    audio.play_completion(name)
    assert set(audio._effects) == {name}
    effect = audio._effects[name]
    assert effect.calls == ["stop", "play"]
    assert effect.source.toLocalFile().endswith(f"/sounds/{name}.wav")
    assert effect.volume == 1.0
    audio.play_completion(name)
    assert audio._effects[name] is effect
    assert effect.calls == ["stop", "play"] * 2


def test_unknown_completion_falls_back(audio):
    audio.play_completion("unknown")
    assert set(audio._effects) == {"classic"}
    assert audio._effects["classic"].calls == ["stop", "play"]


def test_preview(audio):
    audio.preview("soft")
    assert set(audio._effects) == {"soft"}
    assert audio._effects["soft"].calls == ["stop", "play"]


@pytest.mark.parametrize("name", [None, "unknown"])
def test_invalid_preview_is_ignored(audio, name):
    audio.preview(name)
    assert not audio._effects


def test_first_play_waits_for_ready(audio, monkeypatch):
    monkeypatch.setattr(FakeSoundEffect, "initial_status", FakeSoundEffect.Status.Loading)
    audio.play_completion("classic")
    effect = audio._effects["classic"]
    assert not effect.calls
    audio.play_completion("classic")
    effect.change_status(FakeSoundEffect.Status.Ready)
    assert effect.calls == ["stop", "play"]
    effect.statusChanged.emit()
    assert effect.calls == ["stop", "play"]
    assert not audio._pending


def test_load_error_clears_pending(audio, monkeypatch):
    monkeypatch.setattr(FakeSoundEffect, "initial_status", FakeSoundEffect.Status.Loading)
    audio.preview("digital")
    effect = audio._effects["digital"]
    effect.change_status(FakeSoundEffect.Status.Error)
    assert not audio._pending
    assert not effect.calls


def test_constructor_does_not_load_multimedia(qapp, monkeypatch, tmp_path):
    def unexpected():
        raise AssertionError("Multimedia loaded during startup")

    monkeypatch.setattr(audio_service, "_sound_effect_type", unexpected)
    service = audio_service.AudioService(tmp_path)
    service.preview(None)
    assert not service._effects
