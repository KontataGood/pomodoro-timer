import pytest

from pomodoro_timer.services import audio_service


class FakeSoundEffect:
    def __init__(self, parent):
        self.calls = []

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
    monkeypatch.setattr(audio_service, "QSoundEffect", FakeSoundEffect)
    return audio_service.AudioService(tmp_path)


@pytest.mark.parametrize("name", ["classic", "soft", "digital"])
def test_completion_sound(audio, name):
    audio.play_completion(name)
    for key, effect in audio._effects.items():
        assert effect.calls == (["stop", "play"] if key == name else [])
        assert effect.source.toLocalFile().endswith(f"/sounds/{key}.wav")
        assert effect.volume == 1.0


def test_unknown_completion_falls_back(audio):
    audio.play_completion("unknown")
    assert audio._effects["classic"].calls == ["stop", "play"]


def test_preview(audio):
    audio.preview("soft")
    assert audio._effects["soft"].calls == ["stop", "play"]


@pytest.mark.parametrize("name", [None, "unknown"])
def test_invalid_preview_is_ignored(audio, name):
    audio.preview(name)
    assert all(not effect.calls for effect in audio._effects.values())
