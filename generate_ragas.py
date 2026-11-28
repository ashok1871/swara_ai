import os
import wave
import numpy as np

os.makedirs("ragas", exist_ok=True)
SAMPLE_RATE = 44100
BASE_SA = 216.0  # Calming 432 Hz / 2 (Mandra/Madhya Sa)

# Frequency ratios (Just Intonation Shrutis) relative to Sa
SWARA_RATIOS = {
    "S": 1.0,        # Shadja
    "r": 16/15,      # Komal Rishabh
    "R": 9/8,        # Shuddha Rishabh
    "g": 6/5,        # Komal Gandhar
    "G": 5/4,        # Shuddha Gandhar
    "m": 4/3,        # Shuddha Madhyam
    "M": 45/32,      # Tivra Madhyam
    "P": 3/2,        # Pancham
    "d": 8/5,        # Komal Dhaivat
    "D": 5/3,        # Shuddha Dhaivat
    "n": 9/5,        # Komal Nishad
    "N": 15/8,       # Shuddha Nishad
    "S'": 2.0        # Taar Shadja
}

# Authentic Raga Alap Sequences (Note, Duration in seconds)
RAGA_SCALES = {
    "darbari": [  # Slow, deep, grounding (Angry/Stressed)
        ("S", 3.0), ("n", 2.5), ("d", 3.5), ("P", 3.0),
        ("m", 2.5), ("P", 3.0), ("g", 4.0), ("R", 3.0), ("S", 4.5)
    ],
    "hamsadhwani": [  # Bright, uplifting pentatonic (Sad/Low Energy)
        ("S", 2.0), ("R", 1.8), ("G", 2.0), ("P", 2.2),
        ("N", 2.0), ("S'", 3.0), ("N", 1.8), ("P", 2.0), ("G", 1.8), ("R", 1.8), ("S", 3.0)
    ],
    "bageshri": [  # Soothing, anxiety-relieving (Anxious/Fearful)
        ("S", 2.5), ("n", 2.5), ("D", 3.0), ("m", 3.0),
        ("P", 2.5), ("D", 2.5), ("g", 3.5), ("m", 2.5), ("g", 3.0), ("R", 2.5), ("S", 4.0)
    ],
    "bhairavi": [  # Balanced, fatigue-relieving (Neutral/Tired)
        ("S", 2.5), ("r", 2.5), ("g", 2.5), ("m", 3.0),
        ("P", 2.5), ("d", 2.5), ("n", 2.5), ("S'", 3.5), ("n", 2.5), ("d", 2.5), ("P", 2.5), ("m", 2.5), ("g", 2.5), ("r", 2.5), ("S", 4.0)
    ]
}

def synthesize_note(freq, duration):
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), False)
    # Soft flute-like harmonic blend (fundamental + gentle 2nd & 3rd overtones)
    tone = (
        0.65 * np.sin(2 * np.pi * freq * t) +
        0.25 * np.sin(2 * np.pi * (freq * 2) * t) +
        0.10 * np.sin(2 * np.pi * (freq * 3) * t)
    )
    # Smooth fade-in and fade-out envelope (prevents clicking)
    fade_len = int(SAMPLE_RATE * 0.35)
    envelope = np.ones_like(tone)
    envelope[:fade_len] = np.linspace(0, 1, fade_len)
    envelope[-fade_len:] = np.linspace(1, 0, fade_len)
    return tone * envelope

def build_raga_track(name, sequence, repeats=2):
    full_audio = np.array([], dtype=np.float32)
    for _ in range(repeats):
        for swara, dur in sequence:
            freq = BASE_SA * SWARA_RATIOS[swara]
            note_wave = synthesize_note(freq, dur)
            full_audio = np.concatenate((full_audio, note_wave))

    # Add subtle background Tanpura drone (Sa + Pa) throughout the track
    total_t = np.linspace(0, len(full_audio) / SAMPLE_RATE, len(full_audio), False)
    drone = 0.15 * np.sin(2 * np.pi * (BASE_SA * 0.5) * total_t) + 0.10 * np.sin(2 * np.pi * (BASE_SA * 0.75) * total_t)
    mixed = full_audio + drone

    # Normalize to 16-bit PCM WAV
    mixed = np.int16((mixed / np.max(np.abs(mixed))) * 32767 * 0.85)
    filepath = f"ragas/{name}.wav"
    with wave.open(filepath, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(mixed.tobytes())
    print(f"Generated: {filepath}")

if __name__ == "__main__":
    for raga_name, seq in RAGA_SCALES.items():
        build_raga_track(raga_name, seq, repeats=2)
