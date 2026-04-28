import cv2
import os
import sys
import json
import argparse
import logging
import time
from pathlib import Path
from datetime import datetime
from tqdm import tqdm


BASE_DIR = Path(__file__).parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

DEFAULT_FPS = 10 #frames/sec
DEFAULT_FORMAT = "jpg"
DEFAULT_QUALITY = 95
DEFAULT_RESIZE = None
DEFAULT_PREFIX = "frame"


def setup_logging(video_name):
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_fp = LOGS_DIR / f"{video_name}_{ts}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(message)s",
        handlers=[
            logging.FileHandler(log_fp),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger(__name__)


def get_video_info(cap):
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    native_fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration_sec = total_frames / native_fps if native_fps > 0 else 0

    return {
        "total_frames": total_frames,
        "native_fps": native_fps,
        "width": width,
        "height": height,
        "duration_sec": round(duration_sec, 2),
        "duration_hms": time.strftime("%H:%M:%S", time.gmtime(duration_sec)),
    }


def extract_frames(video_path, output_dir, target_fps=DEFAULT_FPS, img_format=DEFAULT_FORMAT,
                   jpeg_quality=DEFAULT_QUALITY, resize=DEFAULT_RESIZE, prefix=DEFAULT_PREFIX):
    logger = logging.getLogger(__name__)

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise IOError(f"Cannot open video: {video_path}")

    info = get_video_info(cap)
    interval = max(1, int(round(info["native_fps"] / target_fps)))
    estimated = info["total_frames"] // interval

    logger.info(f"Video: {video_path.name}")
    logger.info(f"Resolution: {info['width']}x{info['height']}")
    logger.info(f"Duration: {info['duration_hms']} ({info['duration_sec']}s)")
    logger.info(f"Native FPS: {info['native_fps']:.2f}")
    logger.info(f"Target FPS: {target_fps}, interval: every {interval} frames")
    logger.info(f"Estimated output: ~{estimated} frames")
    logger.info(f"Output: {output_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    ext = img_format.lower()
    if ext == "jpg":
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, jpeg_quality]
    elif ext == "png":
        encode_params = [cv2.IMWRITE_PNG_COMPRESSION, 1]
    else:
        encode_params = []

    saved_count = 0
    native_idx = 0
    metadata_rows = []
    start_time = time.time()

    with tqdm(total=estimated, unit="frame", desc="Extracting") as pbar:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if native_idx % interval == 0:
                if resize:
                    frame = cv2.resize(frame, resize, interpolation=cv2.INTER_AREA)

                timestamp_sec = native_idx / info["native_fps"]
                filename = f"{prefix}_{saved_count:06d}.{ext}"
                out_path = output_dir / filename

                cv2.imwrite(str(out_path), frame, encode_params)

                metadata_rows.append({
                    "frame_index": saved_count,
                    "native_frame": native_idx,
                    "timestamp_sec": round(timestamp_sec, 4),
                    "filename": filename,
                })
                saved_count += 1
                pbar.update(1)

            native_idx += 1

    cap.release()
    elapsed = round(time.time() - start_time, 2)

    meta = {
        "source_video": video_path.name,
        "target_fps": target_fps,
        "interval": interval,
        "total_saved": saved_count,
        "image_format": ext,
        "jpeg_quality": jpeg_quality if ext == "jpg" else "n/a",
        "resize": resize,
        "elapsed_sec": elapsed,
        "video_info": info,
        "frames": metadata_rows,
    }

    meta_path = output_dir / "metadata.json"
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    logger.info(f"Saved {saved_count} frames in {elapsed}s")
    logger.info(f"Metadata written to {meta_path}")
    return meta


def find_videos(directory):
    exts = ("*.mp4", "*.avi", "*.mov", "*.mkv", "*.webm", "*.m4v", "*.flv")
    videos = []
    for ext in exts:
        videos.extend(sorted(directory.glob(ext)))
    return videos


def parse_args():
    parser = argparse.ArgumentParser(description="Extract frames from video files")
    parser.add_argument("--video", default=None,
                        help="Specific video filename inside input/")
    parser.add_argument("--fps", type=float, default=DEFAULT_FPS,
                        help=f"Frames per second to extract (default: {DEFAULT_FPS})")
    parser.add_argument("--every_n_sec", type=float, default=None,
                        help="Extract one frame every N seconds, overrides --fps")
    parser.add_argument("--format", choices=["jpg", "png"], default=DEFAULT_FORMAT,
                        help="Output image format (default: jpg)")
    parser.add_argument("--quality", type=int, default=DEFAULT_QUALITY,
                        help=f"JPEG quality 1-100 (default: {DEFAULT_QUALITY})")
    parser.add_argument("--resize", nargs=2, type=int, metavar=("W", "H"), default=None,
                        help="Resize frames to W H pixels")
    parser.add_argument("--prefix", default=DEFAULT_PREFIX,
                        help=f"Filename prefix (default: {DEFAULT_PREFIX})")
    return parser.parse_args()


def main():
    args = parse_args()

    target_fps = args.fps
    if args.every_n_sec is not None:
        target_fps = 1.0 / args.every_n_sec

    resize = tuple(args.resize) if args.resize else None

    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.video:
        videos = [INPUT_DIR / args.video]
        if not videos[0].exists():
            print(f"File not found: {videos[0]}")
            sys.exit(1)
    else:
        videos = find_videos(INPUT_DIR)

    if not videos:
        print(f"No videos found in {INPUT_DIR}")
        sys.exit(0)

    print(f"Found {len(videos)} video(s) to process")

    for video_path in videos:
        logger = setup_logging(video_path.stem)
        vid_output = OUTPUT_DIR / video_path.stem
        vid_output.mkdir(parents=True, exist_ok=True)

        try:
            extract_frames(
                video_path=video_path,
                output_dir=vid_output,
                target_fps=target_fps,
                img_format=args.format,
                jpeg_quality=args.quality,
                resize=resize,
                prefix=args.prefix,
            )
        except Exception as e:
            logger.error(f"Failed to process {video_path.name}: {e}")
            continue

    print("Done. Check the output/ folder.")


if __name__ == "__main__":
    main()
