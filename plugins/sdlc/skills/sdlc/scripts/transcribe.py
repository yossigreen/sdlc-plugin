# /// script
# requires-python = ">=3.11,<3.14"
# # av 18+ breaks faster-whisper 1.2.1, so it stays pinned.
# dependencies = ["faster-whisper==1.2.1", "av==17.1.0"]
# ///
"""Transcribe a meeting recording, locally, into a timestamped text file.

The recording is transcribed twice, cut at pauses and uncut, because each way makes different mistakes.
Where they disagree, a "[CHECK]" line shows: what the transcript says -> what the second pass heard.

If the recording has exactly 3 audio tracks (1 everything, 2 microphone, 3 computer sound), each side is
transcribed from its own track, and each line says who spoke: ME or THEM.

The first run downloads the model, about 1.6 GB. After that nothing is sent or fetched.

Usage: uv run transcribe.py <recording> <transcript.txt> [--language he] [--device mps|cpu] [--single-pass]
"""

import argparse
import difflib
import os
import platform
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import av  # noqa: E402
import numpy as np  # noqa: E402
from faster_whisper import WhisperModel  # noqa: E402
from faster_whisper.vad import VadOptions, get_speech_timestamps  # noqa: E402

# A model tuned for the language when there is one. It also handles English mixed into the speech.
MODELS_BY_LANGUAGE = {"he": "ivrit-ai/whisper-large-v3-turbo-ct2"}
GENERAL_MODEL = "large-v3-turbo"
SAMPLE_RATE = 16_000
CPU_THREADS = os.cpu_count() or 4
COMPUTE_TYPES = {"cpu": "int8", "mps": "float16"}

# Whisper reads 30-second windows, and this model silently drops the rest of a window when the
# speaker switches language inside it. Short pieces cut at pauses avoid that.
PIECE_OPTIONS = VadOptions(min_silence_duration_ms=400, max_speech_duration_s=15, speech_pad_ms=200)

# Normal speech is roughly 10-15 characters per second. Far less suggests that words were dropped.
MINIMUM_CHARACTERS_PER_SECOND = 4

# Tracks are compared by their loudness in each tenth of a second.
FRAME_SAMPLES = SAMPLE_RATE // 10
SILENCE_LEVEL = 0.002


@dataclass
class Piece:
    start_seconds: float
    speaker: str
    warning: str
    text: str
    checks: list[str] = field(default_factory=list)

    def format(self) -> str:
        line = f"[{format_timestamp(self.start_seconds)}]{self.speaker}{self.warning} {self.text}\n"
        return line + "".join(f"        [CHECK] {check}\n" for check in self.checks)


def format_timestamp(total_seconds: float) -> str:
    minutes, seconds = divmod(int(total_seconds), 60)
    return f"{minutes:02d}:{seconds:02d}"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("recording", type=Path)
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--language", default="he", help="the main language spoken, such as he or en (default: he)")
    is_apple_silicon = platform.system() == "Darwin" and platform.machine() == "arm64"
    parser.add_argument("--device", default="mps" if is_apple_silicon else "cpu", choices=["mps", "cpu"])
    parser.add_argument("--single-pass", action="store_true", help="skip the second pass; about twice as fast")
    return parser.parse_args()


def decode_track(recording: Path, track_index: int) -> np.ndarray:
    resampler = av.AudioResampler(format="s16", layout="mono", rate=SAMPLE_RATE)
    chunks = []
    with av.open(str(recording), metadata_errors="ignore") as container:
        for frame in container.decode(audio=track_index):
            chunks += [part.to_ndarray().reshape(-1) for part in resampler.resample(frame)]
    chunks += [part.to_ndarray().reshape(-1) for part in resampler.resample(None)]
    return np.concatenate(chunks).astype(np.float32) / 32768


def count_audio_tracks(recording: Path) -> int:
    with av.open(str(recording), metadata_errors="ignore") as container:
        return len(container.streams.audio)


def measure_loudness(audio: np.ndarray) -> np.ndarray:
    whole_frames = len(audio) // FRAME_SAMPLES * FRAME_SAMPLES
    frames = audio[:whole_frames].reshape(-1, FRAME_SAMPLES)
    return np.sqrt((frames**2).mean(axis=1))


def are_tracks_separate(everything: np.ndarray, microphone: np.ndarray, computer: np.ndarray) -> bool:
    """A track equal to track 1 holds both sources, unless the other source never made a sound."""
    loudness = [measure_loudness(track) for track in (everything, microphone, computer)]
    length = min(len(track) for track in loudness)
    everything_level, microphone_level, computer_level = (track[:length] for track in loudness)

    def is_same(level: np.ndarray, other: np.ndarray) -> bool:
        return bool(np.abs(level - other).max(initial=0) < SILENCE_LEVEL)

    def is_silent(level: np.ndarray) -> bool:
        return is_same(level, np.zeros_like(level))

    is_microphone_mixed = is_same(microphone_level, everything_level) and not is_silent(computer_level)
    is_computer_mixed = is_same(computer_level, everything_level) and not is_silent(microphone_level)
    return not is_microphone_mixed and not is_computer_mixed


def load_voices(recording: Path, everything: np.ndarray) -> list[tuple[str, np.ndarray]]:
    """Each speaker's label and audio, or the whole recording without a label if they can't be told apart."""
    if count_audio_tracks(recording) != 3:
        return [("", everything)]
    microphone, computer = decode_track(recording, 1), decode_track(recording, 2)
    if not are_tracks_separate(everything, microphone, computer):
        print("No speaker labels: the tracks are assigned wrongly. In OBS: microphone on 1 and 2, screen capture on 1 and 3.")
        return [("", everything)]
    # Without headphones the microphone also hears the other side, so it is muted while they speak.
    # If both speak at once, my words are lost here, and the second pass is what reveals them.
    for span in get_speech_timestamps(computer, PIECE_OPTIONS):
        microphone[span["start"] : span["end"]] = 0
    return [(" ME:", microphone), (" THEM:", computer)]


def load_model(language: str, device: str) -> WhisperModel:
    """Uses the downloaded copy, so nothing is fetched. Downloads it only the first time."""
    name = MODELS_BY_LANGUAGE.get(language, GENERAL_MODEL)
    options = {"device": device, "compute_type": COMPUTE_TYPES[device], "cpu_threads": CPU_THREADS}
    try:
        return WhisperModel(name, local_files_only=True, **options)
    except Exception:
        print(f"Downloading the model {name} once, about 1.6 GB...")
        return WhisperModel(name, **options)


def transcribe_audio(model: WhisperModel, audio: np.ndarray, language: str) -> str:
    segments, _ = model.transcribe(audio, language=language, condition_on_previous_text=False)
    return " ".join(segment.text.strip() for segment in segments)


def normalize_word(word: str) -> str:
    return re.sub(r"[^\w]", "", word).lower()


def add_checks(pieces: list[Piece], second_text: str) -> None:
    """Compare the two passes word by word, and note each difference on the piece where it falls."""
    first = [(word, piece) for piece in pieces for word in piece.text.split() if normalize_word(word)]
    second = [word for word in second_text.split() if normalize_word(word)]
    matcher = difflib.SequenceMatcher(
        None, [normalize_word(word) for word, _ in first], [normalize_word(word) for word in second], autojunk=False
    )
    for operation, first_start, first_end, second_start, second_end in matcher.get_opcodes():
        if operation == "equal" or not first:
            continue
        in_transcript = " ".join(word for word, _ in first[first_start:first_end]) or "(nothing)"
        in_second_pass = " ".join(second[second_start:second_end]) or "(nothing)"
        piece = first[min(first_start, len(first) - 1)][1]
        piece.checks.append(f"{in_transcript} -> {in_second_pass}")


def main() -> None:
    arguments = parse_arguments()
    if not arguments.recording.is_file():
        raise SystemExit(f"Recording not found: {arguments.recording}")

    started_at = time.monotonic()
    audio = decode_track(arguments.recording, 0)
    spans = [
        (span["start"], span["end"], speaker, voice)
        for speaker, voice in load_voices(arguments.recording, audio)
        for span in get_speech_timestamps(voice, PIECE_OPTIONS)
    ]
    spans.sort(key=lambda span: span[0])
    model = load_model(arguments.language, arguments.device)

    pieces: list[Piece] = []
    # Written piece by piece, so a partial transcript is readable while the rest is still running.
    with arguments.transcript.open("w", encoding="utf-8") as transcript_file:
        for start, end, speaker, voice in spans:
            text = transcribe_audio(model, voice[start:end], arguments.language)
            duration_seconds = (end - start) / SAMPLE_RATE
            is_short = len(text) < duration_seconds * MINIMUM_CHARACTERS_PER_SECOND
            piece = Piece(
                start_seconds=start / SAMPLE_RATE,
                speaker=speaker,
                warning=" [POSSIBLY INCOMPLETE]" if is_short else "",
                text=text,
            )
            pieces.append(piece)
            transcript_file.write(piece.format())
            transcript_file.flush()

    if not arguments.single_pass:
        add_checks(pieces, transcribe_audio(model, audio, arguments.language))
        arguments.transcript.write_text("".join(piece.format() for piece in pieces), encoding="utf-8")

    audio_seconds = len(audio) / SAMPLE_RATE
    elapsed_seconds = time.monotonic() - started_at
    print(f"Transcribed {audio_seconds:.0f}s of audio in {elapsed_seconds:.0f}s -> {arguments.transcript}")
    print(f"Places where the two passes disagree: {sum(len(piece.checks) for piece in pieces)}")
    incomplete = [format_timestamp(piece.start_seconds) for piece in pieces if piece.warning]
    if incomplete:
        print(f"Possibly incomplete at: {', '.join(incomplete)}")


if __name__ == "__main__":
    main()
