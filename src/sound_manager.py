import pygame
import os
import sys
import wave
import struct
import math

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def _writable_asset_path(relative_path):
    """For generated assets - always points to source tree, never sys._MEIPASS."""
    return os.path.join(os.path.abspath("."), relative_path)

class SoundManager:
    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        self.bgm_path = resource_path("assets/bgm/background.wav")
        self.tension_bgm_path = resource_path("assets/bgm/tension.wav") # New tension music
        self.stone_sfx_path = resource_path("assets/sfx/stone.wav")

        self.stone_sfx = None
        self.bgm_volume = 0.5
        self.sfx_volume = 0.5
        self.current_bgm_type = "normal" # "normal" or "tension"
        self._ensure_tension_bgm()
        self.load_assets()

    def _ensure_tension_bgm(self):
        """Procedurally synthesize a tension BGM (heartbeat + low drone) if missing."""
        if os.path.exists(self.tension_bgm_path):
            return
        # Try to write to the resolved path; if writing fails (e.g., frozen bundle),
        # fall back to a writable location next to the executable.
        target = self.tension_bgm_path
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
        except Exception:
            target = _writable_asset_path("assets/bgm/tension.wav")
            try:
                os.makedirs(os.path.dirname(target), exist_ok=True)
            except Exception:
                return
        try:
            sample_rate = 22050
            duration = 4.0  # seconds (will be looped by mixer)
            n_samples = int(sample_rate * duration)
            bpm = 120  # heartbeat tempo
            beat_period = 60.0 / bpm
            # Audible drone in the mid range so laptop speakers reproduce it.
            # Minor 2nd dissonance (A4 vs B4-ish) for tension.
            drone_freqs = [220.0, 277.0, 440.0]
            frames = []
            for i in range(n_samples):
                t = i / sample_rate
                # Slow tremolo on the drone (0.7 Hz) for unease
                tremolo = 0.65 + 0.35 * math.sin(2 * math.pi * 0.7 * t)
                drone = 0.0
                for f in drone_freqs:
                    drone += math.sin(2 * math.pi * f * t)
                drone *= 0.12 * tremolo  # mix-down
                # Heartbeat: two thumps per beat (lub-dub) with exponential decay,
                # using mid-frequency content so it actually punches through speakers.
                phase = t % beat_period
                thump = 0.0
                if phase < 0.18:
                    env = math.exp(-phase * 14.0)
                    thump = 0.7 * env * (
                        math.sin(2 * math.pi * 180.0 * phase)
                        + 0.5 * math.sin(2 * math.pi * 360.0 * phase)
                    )
                elif 0.22 <= phase < 0.40:
                    p2 = phase - 0.22
                    env = math.exp(-p2 * 16.0)
                    thump = 0.5 * env * (
                        math.sin(2 * math.pi * 150.0 * p2)
                        + 0.4 * math.sin(2 * math.pi * 300.0 * p2)
                    )
                sample = max(-1.0, min(1.0, drone + thump))
                frames.append(struct.pack('<h', int(sample * 30000)))
            with wave.open(target, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(b''.join(frames))
            self.tension_bgm_path = target
            print(f"[Sound] Generated tension BGM: {target}")
        except Exception as e:
            print(f"[Sound] Could not generate tension BGM: {e}")

    def load_assets(self):
        if os.path.exists(self.stone_sfx_path):
            try:
                self.stone_sfx = pygame.mixer.Sound(self.stone_sfx_path)
                self.stone_sfx.set_volume(self.sfx_volume)
            except Exception as e: print(f"Error loading SFX: {e}")

        if os.path.exists(self.bgm_path):
            try:
                pygame.mixer.music.load(self.bgm_path)
                pygame.mixer.music.set_volume(self.bgm_volume)
            except Exception as e: print(f"Error loading BGM: {e}")

    def play_bgm(self, tension=False):
        try:
            target_bgm = self.tension_bgm_path if tension else self.bgm_path
            new_type = "tension" if tension else "normal"

            if self.current_bgm_type != new_type:
                if os.path.exists(target_bgm):
                    pygame.mixer.music.load(target_bgm)
                    # Boost tension a touch so the heartbeat reads as urgent
                    vol = min(1.0, self.bgm_volume * 1.15) if tension else self.bgm_volume
                    pygame.mixer.music.set_volume(vol)
                    pygame.mixer.music.play(-1)
                    self.current_bgm_type = new_type
                elif not tension: # Fallback to normal if tension file is missing
                    pygame.mixer.music.load(self.bgm_path)
                    pygame.mixer.music.set_volume(self.bgm_volume)
                    pygame.mixer.music.play(-1)
                    self.current_bgm_type = "normal"
            elif not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(-1)
        except Exception as e:
            print(f"Error playing BGM: {e}")

    def set_bgm_volume(self, vol):
        self.bgm_volume = max(0.0, min(1.0, vol))
        pygame.mixer.music.set_volume(self.bgm_volume)

    def set_sfx_volume(self, vol):
        self.sfx_volume = max(0.0, min(1.0, vol))
        if self.stone_sfx:
            self.stone_sfx.set_volume(self.sfx_volume)

    def play_stone_sfx(self):
        if self.stone_sfx:
            try:
                self.stone_sfx.play()
            except Exception as e:
                print(f"Error playing SFX: {e}")

    def stop_bgm(self):
        pygame.mixer.music.stop()
