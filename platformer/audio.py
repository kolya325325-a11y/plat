import array
import math
import sys

import pygame


class AudioManager:
    SAMPLE_RATE = 22050
    MUSIC_VOLUME = 0.2
    EFFECT_VOLUME = 0.42

    def __init__(self) -> None:
        self.available = pygame.mixer.get_init() is not None
        self.muted = False
        if not self.available:
            try:
                pygame.mixer.init(frequency=self.SAMPLE_RATE, size=-16, channels=2, buffer=512)
                self.available = True
            except pygame.error as error:
                print(f"Audio unavailable: {error}", file=sys.stderr)
                return

        audio_format = pygame.mixer.get_init()
        if audio_format is None or audio_format[1] != -16:
            print("Audio unavailable: Little Star requires signed 16-bit mixer output.", file=sys.stderr)
            self.available = False
            return

        self.sample_rate = audio_format[0]
        self.channels = audio_format[2]
        pygame.mixer.set_num_channels(max(16, pygame.mixer.get_num_channels()))
        pygame.mixer.set_reserved(1)
        self.music_channel = pygame.mixer.Channel(0)
        self.music = self._create_music()
        self.effects = {
            "jump": self._create_effect(((620, 0.0, 0.07), (850, 0.045, 0.1))),
            "coin": self._create_effect(((880, 0.0, 0.08), (1175, 0.065, 0.12))),
            "stomp": self._create_effect(((392, 0.0, 0.07), (587, 0.055, 0.11))),
            "hurt": self._create_effect(((260, 0.0, 0.1), (185, 0.075, 0.16))),
            "shoot": self._create_effect(((740, 0.0, 0.045), (420, 0.025, 0.09))),
            "level": self._create_effect((
                (523, 0.0, 0.12), (659, 0.11, 0.12),
                (784, 0.22, 0.12), (1047, 0.33, 0.22),
            )),
            "victory": self._create_effect((
                (523, 0.0, 0.14), (659, 0.12, 0.14),
                (784, 0.24, 0.14), (1047, 0.36, 0.14), (1319, 0.48, 0.3),
            )),
        }
        self.music_channel.set_volume(self.MUSIC_VOLUME)
        for effect in self.effects.values():
            effect.set_volume(self.EFFECT_VOLUME)
        self.music_channel.play(self.music, loops=-1)

    def _create_music(self) -> pygame.mixer.Sound:
        beat = 60 / 96
        eighth = beat / 2
        bar = beat * 4
        duration = bar * 4
        samples = [0.0] * round(self.sample_rate * duration)

        melody = (
            (523.25, 659.25, 783.99, 659.25, 587.33, 659.25, 783.99, 659.25),
            (523.25, 587.33, 659.25, 783.99, 659.25, 587.33, 523.25, 392.00),
            (440.00, 523.25, 659.25, 523.25, 587.33, 659.25, 783.99, 659.25),
            (392.00, 493.88, 587.33, 783.99, 659.25, 587.33, 493.88, 392.00),
        )
        chords = (
            ((130.81, 261.63, 329.63, 392.00), 130.81),
            ((110.00, 220.00, 261.63, 329.63), 110.00),
            ((87.31, 174.61, 220.00, 261.63), 87.31),
            ((98.00, 196.00, 246.94, 293.66), 98.00),
        )

        for bar_index, (chord, bass) in enumerate(chords):
            bar_start = bar_index * bar
            for frequency in chord[:3]:
                self._mix_note(samples, frequency, bar_start, bar - 0.08, 0.028, 0.32)
            for beat_index in range(4):
                self._mix_note(samples, bass, bar_start + beat_index * beat, beat * 0.78, 0.07, 0.25)
            for note_index, frequency in enumerate(melody[bar_index]):
                self._mix_note(
                    samples,
                    frequency,
                    bar_start + note_index * eighth,
                    eighth * 0.86,
                    0.095,
                    0.035,
                )
        return self._sound_from_samples(samples)

    def _create_effect(self, notes: tuple[tuple[float, float, float], ...]) -> pygame.mixer.Sound:
        duration = max(start + length for _, start, length in notes) + 0.025
        samples = [0.0] * round(self.sample_rate * duration)
        for frequency, start, length in notes:
            self._mix_note(samples, frequency, start, length, 0.32, 0.12)
        return self._sound_from_samples(samples)

    def _mix_note(
        self,
        samples: list[float],
        frequency: float,
        start: float,
        duration: float,
        volume: float,
        brightness: float,
    ) -> None:
        first_sample = round(start * self.sample_rate)
        sample_count = min(round(duration * self.sample_rate), len(samples) - first_sample)
        attack = min(0.035, duration * 0.25)
        release = min(0.1, duration * 0.3)
        phase_step = math.tau * frequency / self.sample_rate
        for offset in range(max(0, sample_count)):
            time = offset / self.sample_rate
            envelope = min(1.0, time / attack, (duration - time) / release)
            phase = phase_step * offset
            tone = math.sin(phase) + brightness * math.sin(phase * 2)
            samples[first_sample + offset] += tone * max(0.0, envelope) * volume

    def _sound_from_samples(self, samples: list[float]) -> pygame.mixer.Sound:
        pcm = array.array("h")
        for sample in samples:
            value = round(max(-1.0, min(1.0, sample)) * 32767)
            for _ in range(self.channels):
                pcm.append(value)
        if sys.byteorder == "big":
            pcm.byteswap()
        return pygame.mixer.Sound(buffer=pcm.tobytes())

    def play(self, effect_name: str) -> None:
        if self.available and not self.muted:
            self.effects[effect_name].play()

    def toggle_mute(self) -> None:
        self.muted = not self.muted
        if not self.available:
            return
        volume = 0.0 if self.muted else self.MUSIC_VOLUME
        self.music_channel.set_volume(volume)
        effect_volume = 0.0 if self.muted else self.EFFECT_VOLUME
        for effect in self.effects.values():
            effect.set_volume(effect_volume)

    def stop(self) -> None:
        if self.available:
            self.music_channel.stop()
