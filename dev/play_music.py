# pip install pygame

import pygame
import os
import sys
import numpy as np
import wave
import time

def generate_panpipe_wav(filename, frequency, duration=1.5):
    sample_rate = 44100
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # 1. Add Vibrato (slight pitch wobble)
    vibrato_speed = 0.5 # Hz
    vibrato_depth = 1.0 # Hz
    vibrato = np.sin(2 * np.pi * vibrato_speed * t) * vibrato_depth
    
    # 2. Synthesize the Tone
    # Panpipes are rich in odd harmonics
    fundamental = 0.7 * np.sin(2 * np.pi * (frequency + vibrato) * t)
    third_harmonic = 0.2 * np.sin(2 * np.pi * 3 * (frequency + vibrato) * t)
    
    # 3. Add the "Breath" (White Noise)
    # This is loud at the start and fades quickly
    noise = (np.random.rand(len(t)) * 2 - 1) * 0.03
    breath_envelope = np.exp(-3 * t)
    breath_sound = noise * breath_envelope
    
    audio = fundamental + breath_sound #+ third_harmonic 
    
    # # 4. ADSR Envelope (Panpipes have a more percussive 'poof' at the start)
    # SOFTEN THE PERCUSSION: Increase Attack time (0.05 -> 0.15)
    # A longer attack creates a "fade-in" effect rather than a sudden "thump."
    attack_time = 0.15  # seconds
    release_time = 0.4  # seconds
    
    attack_samples = int(attack_time * sample_rate)
    release_samples = int(release_time * sample_rate)
    sustain_samples = len(t) - attack_samples - release_samples
    
    # Using a "raised cosine" or "Hanning" curve for attack makes it even smoother
    attack = 0.5 * (1 - np.cos(np.pi * np.linspace(0, 1, attack_samples)))
    sustain = np.ones(sustain_samples)
    release = np.linspace(1, 0, release_samples)
    
    envelope = np.concatenate([attack, sustain, release])
    attack = np.linspace(0, 1, int(0.05 * sample_rate))
    sustain = np.ones(int(0.8 * sample_rate))
    release = np.linspace(1, 0, int(0.4 * sample_rate))
    envelope = np.concatenate([attack, sustain[:len(t)-len(attack)-len(release)], release])
    
    # # Ensure the envelope matches the audio length
    if len(envelope) < len(audio):
        envelope = np.pad(envelope, (0, len(audio) - len(envelope)), 'constant')
    else:
        envelope = envelope[:len(audio)]

    audio = (audio * envelope * 0.5 * 32767).astype(np.int16)
    # fade_out = np.linspace(1, 0, len(t))
    # audio = (audio * fade_out * 32767).astype(np.int16)

    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(audio.tobytes())


# Generate panpipe notes
notes_to_generate = {
    "B3": 246.94,
    "C4": 261.63,
    "D4": 293.66,
    "E4": 329.63,
    "Fs4": 369.99,  # Using 'Fs' for F# to avoid filename issues
    "G4": 392.00,
    "A4": 440.00,
    "B4": 493.88,
    "C5": 523.25,
    "D5": 587.33,
    "E5": 659.26,
    "Fs5": 739.99,
    "G5": 783.99,
    "A5": 880.00,
    "B5": 987.77,
    "C6": 1046.50,
    "D6": 1174.66,
    "E6": 1318.51,
    "Fs6": 1479.98,
    "G6": 1567.98,
}

for note, freq in notes_to_generate.items():
    generate_panpipe_wav(f"../aux/music/panpipe_{note}.wav", freq)


def play_panpipe(note_name):
    # 1. Initialize the mixer (standard for pygame)
    # We use a try/except so the game doesn't crash if the user has no speakers
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        # 2. Build a cross-platform path to your sound file
        # This works on Windows (\) and Mac/Linux (/)
        sound_path = os.path.join(
            "..", "aux", "music", f"panpipe_{note_name.upper()}.wav"
        )

        if os.path.exists(sound_path):
            note_sound = pygame.mixer.Sound(sound_path)
            note_sound.play()
            time.sleep(2)
        # else:
        #     print(f"♪ Sound file for {note_name} not found at {sound_path} ♪")

    except pygame.error as e:
        # This handles the WSL/No-Audio-Device scenario gracefully
        print(f"♪ [{note_name.upper()}] (Audio disabled: {e}) ♪")

# Example Usage
# play_panpipe("G4")
# play_panpipe("Fs5")
# play_panpipe("A3")
# play_panpipe("B5")