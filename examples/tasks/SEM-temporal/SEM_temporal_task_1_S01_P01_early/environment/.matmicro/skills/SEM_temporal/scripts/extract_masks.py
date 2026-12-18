#!/usr/bin/env python3
"""Extract fixed crack/pore masks from one or more SEM images."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import cv2
import numpy as np


BIN_THRESHOLD = 128


def extract_joint_mask(image: np.ndarray) -> np.ndarray:
    """Return the fixed joint-defect mask used to construct the benchmark."""
    gray = image.copy()
    if gray.ndim == 3:
        gray = cv2.cvtColor(gray, cv2.COLOR_BGR2GRAY)
    gray = cv2.fastNlMeansDenoising(gray, None, 7, 7, 21)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray = clahe.apply(gray)
    adaptive = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        31,
        5,
    )
    _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    mask = cv2.bitwise_and(adaptive, otsu)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    return cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)


def split_pore_crack(mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Split a joint mask using the benchmark's fixed connected-component rules."""
    _, binary = cv2.threshold(mask, BIN_THRESHOLD, 255, cv2.THRESH_BINARY)
    labels_count, labels, stats, _ = cv2.connectedComponentsWithStats(
        (binary > 0).astype(np.uint8), connectivity=8
    )
    pore = np.zeros_like(binary, dtype=np.uint8)
    crack = np.zeros_like(binary, dtype=np.uint8)
    for label in range(1, labels_count):
        _, _, width, height, area = stats[label]
        if area < 5:
            continue
        component = (labels == label).astype(np.uint8) * 255
        contours, _ = cv2.findContours(component, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            continue
        perimeter = cv2.arcLength(contours[0], True)
        if perimeter <= 0:
            continue
        aspect_ratio = max(width, height) / (min(width, height) + 1e-6)
        circularity = 4.0 * np.pi * area / (perimeter**2 + 1e-6)
        target = pore if circularity > 0.6 and aspect_ratio < 2.0 else crack
        target[labels == label] = 255
    return pore, crack


def inferred_frame_id(path: Path) -> str:
    stem = re.sub(r"_sem$", "", path.stem, flags=re.IGNORECASE)
    if not stem or stem in {".", ".."}:
        raise ValueError(f"cannot infer a frame ID from {path}")
    return stem


def process(input_path: Path, output_dir: Path, frame_id: str, overwrite: bool) -> tuple[Path, Path]:
    image = cv2.imread(str(input_path), cv2.IMREAD_UNCHANGED)
    if image is None:
        raise ValueError(f"cannot read image: {input_path}")
    if image.dtype != np.uint8:
        raise ValueError(f"input must decode to 8-bit pixels: {input_path}")
    output_dir.mkdir(parents=True, exist_ok=True)
    crack_path = output_dir / f"{frame_id}_crack.png"
    pore_path = output_dir / f"{frame_id}_pore.png"
    existing = [path for path in (crack_path, pore_path) if path.exists()]
    if existing and not overwrite:
        raise FileExistsError(f"refusing to overwrite: {', '.join(map(str, existing))}")
    pore, crack = split_pore_crack(extract_joint_mask(image))
    if np.any((pore > 0) & (crack > 0)):
        raise RuntimeError("internal error: crack and pore masks overlap")
    if not cv2.imwrite(str(crack_path), crack) or not cv2.imwrite(str(pore_path), pore):
        raise OSError(f"failed to write masks under {output_dir}")
    return crack_path, pore_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--frame-id", help="override the inferred ID; valid only for one image")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.frame_id and len(args.images) != 1:
        parser.error("--frame-id can only be used with one input image")
    for image_path in args.images:
        frame_id = args.frame_id or inferred_frame_id(image_path)
        crack_path, pore_path = process(image_path, args.output_dir, frame_id, args.overwrite)
        print(f"{image_path}: crack={crack_path} pore={pore_path}")


if __name__ == "__main__":
    main()
