"""Save the distinct screens of a meeting video as images named by timestamp, plus overview sheets.

Usage: python3 extract_frames.py <video> <output-folder> [--every 5]
Requires ffmpeg.
"""

import argparse
import subprocess
from pathlib import Path


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output_folder", type=Path)
    parser.add_argument("--every", type=int, default=5, help="Seconds between sampled frames")
    return parser.parse_args()


def run_ffmpeg(*options: str) -> None:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *options], check=True)


def has_video_stream(video: Path) -> bool:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=index", "-of", "csv=p=0", str(video)],
        capture_output=True,
        text=True,
        check=True,
    )
    return bool(probe.stdout.strip())


def extract_distinct_frames(video: Path, output_folder: Path, seconds_between_frames: int) -> list[Path]:
    # mpdecimate drops frames that barely differ from the last one kept, such as a static shared screen.
    # The time base of 1 second makes ffmpeg number each file by its second in the video.
    filters = f"fps=1/{seconds_between_frames}:round=up,mpdecimate,scale='min(1600,iw)':-2,settb=1"
    run_ffmpeg(
        "-i", str(video), "-vf", filters, "-fps_mode", "passthrough", "-enc_time_base", "1",
        "-frame_pts", "1", str(output_folder / "second_%05d.jpg"),
    )

    frames = []
    for numbered_frame in sorted(output_folder.glob("second_*.jpg")):
        total_seconds = int(numbered_frame.stem.removeprefix("second_"))
        minutes, seconds = divmod(total_seconds, 60)
        frames.append(numbered_frame.rename(output_folder / f"{minutes:02d}m{seconds:02d}s.jpg"))
    return frames


def build_overview_sheets(output_folder: Path) -> list[Path]:
    run_ffmpeg(
        "-pattern_type", "glob", "-i", str(output_folder / "*m*s.jpg"),
        "-vf", "scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:-1:-1,tile=4x5",
        str(output_folder / "overview_%02d.png"),
    )
    return sorted(output_folder.glob("overview_*.png"))


def main() -> None:
    arguments = parse_arguments()
    if not arguments.video.is_file():
        raise SystemExit(f"Video not found: {arguments.video}")
    if not has_video_stream(arguments.video):
        raise SystemExit("This file has no video, only audio. There are no frames to extract.")
    if arguments.output_folder.exists() and any(arguments.output_folder.iterdir()):
        raise SystemExit(f"Output folder is not empty: {arguments.output_folder}")

    arguments.output_folder.mkdir(parents=True, exist_ok=True)
    frames = extract_distinct_frames(arguments.video, arguments.output_folder, arguments.every)
    sheets = build_overview_sheets(arguments.output_folder)
    print(f"{len(frames)} distinct frames: {', '.join(frame.stem for frame in frames)}")
    print(f"Overview sheets (frames in time order, left to right): {', '.join(str(sheet) for sheet in sheets)}")


if __name__ == "__main__":
    main()
