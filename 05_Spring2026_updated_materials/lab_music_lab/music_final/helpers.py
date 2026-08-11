import numpy as np
import struct as _struct
import wave as _wave_mod
from typing import List, Tuple
from scipy.linalg import expm


def _read_variable_length(data, offset):
    """Read a MIDI variable-length quantity."""
    value = 0
    while True:
        byte = data[offset]; offset += 1
        value = (value << 7) | (byte & 0x7F)
        if not (byte & 0x80):
            break
    return value, offset


def parse_midi(filename: str) -> List[Tuple[int, float]]:
    """
    Parse a MIDI file and extract (midi_note, duration_seconds) pairs.
    
    Handles Format 0 and Format 1 MIDI files. Uses only the Python standard
    library. Assumes monophonic (single-voice) input for best results.
    
    Args:
        filename: Path to a .mid file.
    
    Returns:
        A list of (midi_note_number, duration_in_seconds) tuples,
        ordered by note start time.
    """
    with open(filename, 'rb') as f:
        data = f.read()

    assert data[:4] == b'MThd', "Not a valid MIDI file"
    header_len = _struct.unpack('>I', data[4:8])[0]
    fmt, ntracks, tpb = _struct.unpack('>HHH', data[8:14])

    us_per_beat = 500000  # default 120 BPM
    all_notes = []
    offset = 14

    for track_idx in range(ntracks):
        assert data[offset:offset+4] == b'MTrk'
        track_len = _struct.unpack('>I', data[offset+4:offset+8])[0]
        offset += 8
        track_end = offset + track_len
        active = {}
        current_tick = 0

        while offset < track_end:
            delta, offset = _read_variable_length(data, offset)
            current_tick += delta
            byte = data[offset]

            if byte == 0xFF:
                offset += 1
                meta_type = data[offset]; offset += 1
                length, offset = _read_variable_length(data, offset)
                if meta_type == 0x51 and length == 3:
                    us_per_beat = (data[offset] << 16) | (data[offset+1] << 8) | data[offset+2]
                offset += length
            elif byte & 0x80:
                status = byte; offset += 1
                if (status & 0xF0) == 0x90:
                    note = data[offset]; vel = data[offset+1]; offset += 2
                    if vel > 0:
                        active[note] = current_tick
                    elif note in active:
                        all_notes.append((note, current_tick - active[note], active[note]))
                        del active[note]
                elif (status & 0xF0) == 0x80:
                    note = data[offset]; vel = data[offset+1]; offset += 2
                    if note in active:
                        all_notes.append((note, current_tick - active[note], active[note]))
                        del active[note]
                elif (status & 0xF0) in (0xC0, 0xD0):
                    offset += 1
                elif status in (0xF0, 0xF7):
                    length, offset = _read_variable_length(data, offset)
                    offset += length
                else:
                    offset += 2
            else:
                offset += 2

    all_notes.sort(key=lambda x: x[2])
    seconds_per_tick = us_per_beat / (tpb * 1_000_000)
    return [(note, dur * seconds_per_tick) for note, dur, _ in all_notes]


def midi_note_to_name(midi_num: int) -> str:
    """Convert MIDI note number to name (e.g., 60 -> 'C4')."""
    names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    return f"{names[midi_num % 12]}{(midi_num // 12) - 1}"


# ============================================================
# Audio Synthesis
# ============================================================

def midi_to_freq(midi_note: int) -> float:
    """Convert a MIDI note number to frequency in Hz."""
    return 440.0 * 2**((midi_note - 69) / 12.0)


def synthesize_melody(melody: List[Tuple[str, float]], sample_rate: int = 22050,
                      amplitude: float = 0.3) -> np.ndarray:
    """
    Synthesize a melody as a numpy array of audio samples.
    
    Each note is rendered as a sine wave at the corresponding MIDI frequency,
    with a simple attack/release envelope to avoid clicks.
    
    Args:
        melody: List of (note_name, duration_seconds) tuples.
        sample_rate: Audio sample rate in Hz.
        amplitude: Peak amplitude (0 to 1).
    
    Returns:
        A 1D numpy array of float64 audio samples.
    """
    # Build name -> MIDI lookup
    name_to_midi = {}
    for m in range(21, 109):
        name_to_midi[midi_note_to_name(m)] = m

    audio = []
    for note_name, duration in melody:
        midi = name_to_midi.get(note_name)
        if midi is None:
            continue
        freq = midi_to_freq(midi)
        n_samples = int(duration * sample_rate)
        if n_samples == 0:
            continue
        t = np.linspace(0, duration, n_samples, endpoint=False)
        waveform = amplitude * np.sin(2 * np.pi * freq * t)
        attack = min(int(0.01 * sample_rate), n_samples // 4)
        release = min(int(0.02 * sample_rate), n_samples // 4)
        if attack > 0:
            waveform[:attack] *= np.linspace(0, 1, attack)
        if release > 0:
            waveform[-release:] *= np.linspace(1, 0, release)
        audio.append(waveform)
    return np.concatenate(audio) if audio else np.array([])


def save_wav(audio: np.ndarray, filename: str, sample_rate: int = 22050):
    """Save a numpy audio array as a WAV file."""
    audio_int = np.int16(audio / (np.max(np.abs(audio)) + 1e-10) * 32767 * 0.8)
    with _wave_mod.open(filename, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_int.tobytes())
    print(f"Saved {filename} ({len(audio)/sample_rate:.1f} seconds)")


# ============================================================
# Trigram CTMC Builder
# ============================================================

def build_trigram_ctmc_from_midi(midi_notes: List[Tuple[int, float]]) -> dict:
    """
    Build a trigram CTMC from MIDI data.
    
    Each state is a triple of consecutive note names. Transition rates and
    empirical duration distributions are recorded for each transition.
    A trigram (A, B, C) can only transition to (B, C, X) for some X.
    
    Args:
        midi_notes: List of (midi_note_number, duration_seconds) from parse_midi().
    
    Returns:
        A dict with keys:
        - 'Q': rate matrix (n_trigrams x n_trigrams), numpy array
        - 'trigrams': list of (str, str, str) trigram states
        - 'durations': dict mapping (from_idx, to_idx) -> list of observed durations
        - 'note_names': sorted list of unique note name strings
    """
    names = [midi_note_to_name(n) for n, d in midi_notes]
    durations = [d for n, d in midi_notes]

    # Build trigram sequence
    trigram_seq = []
    for i in range(2, len(names)):
        tri = (names[i-2], names[i-1], names[i])
        trigram_seq.append((tri, durations[i]))

    # Identify unique trigrams
    unique_trigrams = sorted(set(tg for tg, d in trigram_seq))
    tg_to_idx = {tg: i for i, tg in enumerate(unique_trigrams)}
    n_tg = len(unique_trigrams)

    # Count transitions and record durations
    transition_count = np.zeros((n_tg, n_tg))
    time_in_state = np.zeros(n_tg)
    empirical_durations = {}

    for k in range(len(trigram_seq) - 1):
        tg_curr, dur_curr = trigram_seq[k]
        tg_next, dur_next = trigram_seq[k + 1]

        # Trigrams must chain: (A,B,C) -> (B,C,X)
        if tg_curr[1:] == tg_next[:2]:
            i = tg_to_idx[tg_curr]
            j = tg_to_idx[tg_next]
            transition_count[i, j] += 1
            time_in_state[i] += dur_curr
            if (i, j) not in empirical_durations:
                empirical_durations[(i, j)] = []
            empirical_durations[(i, j)].append(dur_curr)

    # Build rate matrix
    Q = np.zeros((n_tg, n_tg))
    for i in range(n_tg):
        if time_in_state[i] > 0:
            for j in range(n_tg):
                if i != j and transition_count[i, j] > 0:
                    Q[i, j] = transition_count[i, j] / time_in_state[i]
            Q[i, i] = -np.sum(Q[i, :])

    return {
        'Q': Q,
        'trigrams': unique_trigrams,
        'durations': empirical_durations,
        'note_names': sorted(set(names))
    }



def simulate_trigram_ctmc(model: dict, T: float,
                          rng: np.random.Generator) -> List[Tuple[str, float]]:
    """
    Simulate the trigram CTMC with quantized (empirical) durations.
    
    Instead of raw exponential holding times, durations are sampled from the
    empirical distribution observed for each specific transition in the training
    data. Falls back to exponential holding times for unseen transitions.
    
    Args:
        model: Output of build_trigram_ctmc_from_midi().
        T: Total duration in seconds.
        rng: NumPy random generator.
    
    Returns:
        List of (note_name, duration_seconds) tuples.
    """
    Q = model['Q']
    trigrams = model['trigrams']
    emp_durs = model['durations']
    n = Q.shape[0]

    valid_starts = [i for i in range(n) if -Q[i, i] > 0]
    if not valid_starts:
        raise RuntimeError("No valid starting states.")
    current = rng.choice(valid_starts)

    melody = []
    elapsed = 0.0

    while elapsed < T:
        q_i = -Q[current, current]
        if q_i <= 0:
            break

        rates = Q[current, :].copy()
        rates[current] = 0
        if rates.sum() <= 0:
            break
        probs = rates / rates.sum()
        next_state = rng.choice(n, p=probs)

        # Quantized duration from empirical data
        if (current, next_state) in emp_durs and len(emp_durs[(current, next_state)]) > 0:
            duration = rng.choice(emp_durs[(current, next_state)])
        else:
            duration = rng.exponential(1.0 / q_i)

        note_name = trigrams[current][2]  # emit the last note of the trigram
        melody.append((note_name, float(duration)))
        elapsed += duration
        current = next_state

    return melody
