"""Deterministic image, mask, and area-ratio metrics for SEM evaluation."""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np


EPSILON = 1e-12


def quantitative_score(mae: float, tolerance: float, *, max_points: float = 5.0) -> float:
    """Map MAE continuously to (0, max_points] using a persistence-calibrated tolerance."""
    mae = float(mae)
    tolerance = float(tolerance)
    if not np.isfinite(mae) or mae < 0:
        raise ValueError("MAE must be finite and non-negative")
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("tolerance must be finite and positive")
    return float(max_points * tolerance / (tolerance + mae))


def persistence_tolerances(
    truth_frames: list[dict[str, Any]],
    last_input_crack: np.ndarray,
    last_input_pore: np.ndarray,
) -> dict[str, float]:
    """Calculate per-task tolerances from a last-input persistence baseline."""
    crack = np.asarray(last_input_crack, dtype=bool)
    pore = np.asarray(last_input_pore, dtype=bool)
    if crack.shape != pore.shape or crack.size == 0:
        raise ValueError("last-input crack and pore masks must share a non-empty shape")
    persistence = {
        "defect_area_ratio": float((crack | pore).mean()),
        "crack_area_ratio": float(crack.mean()),
        "pore_area_ratio": float(pore.mean()),
        "new_defect_area_ratio": 0.0,
    }
    if not truth_frames:
        raise ValueError("at least one target truth frame is required")
    pixel_floor = 1.0 / float(crack.size)
    tolerances: dict[str, float] = {}
    for key, baseline_value in persistence.items():
        errors = [abs(baseline_value - float(frame[key])) for frame in truth_frames]
        tolerances[key] = max(float(np.mean(errors)), pixel_floor)
    return tolerances


def _as_float_gray(image: np.ndarray) -> np.ndarray:
    if image.ndim == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if image.ndim != 2:
        raise ValueError(f"expected a 2-D grayscale image, got shape {image.shape}")
    return image.astype(np.float64, copy=False)


def _phase_congruency(
    image: np.ndarray,
    scales: int = 4,
    min_wavelength: float = 3.0,
    multiplier: float = 2.1,
    sigma_on_frequency: float = 0.55,
    noise_k: float = 2.0,
) -> np.ndarray:
    """Compute a rotation-neutral log-Gabor phase-congruency feature map."""
    image = _as_float_gray(image)
    rows, cols = image.shape
    fy = np.fft.fftfreq(rows)[:, None]
    fx = np.fft.fftfreq(cols)[None, :]
    radius = np.sqrt(fx * fx + fy * fy)
    radius[0, 0] = 1.0
    spectrum = np.fft.fft2(image)
    sum_even = np.zeros_like(image)
    sum_odd = np.zeros_like(image)
    sum_amplitude = np.zeros_like(image)
    first_amplitude: np.ndarray | None = None
    for scale in range(scales):
        center_frequency = 1.0 / (min_wavelength * multiplier**scale)
        log_gabor = np.exp(
            -(np.log(radius / center_frequency) ** 2)
            / (2.0 * np.log(sigma_on_frequency) ** 2)
        )
        log_gabor[0, 0] = 0.0
        response = np.fft.ifft2(spectrum * log_gabor)
        even = response.real
        odd = response.imag
        amplitude = np.hypot(even, odd)
        if first_amplitude is None:
            first_amplitude = amplitude
        sum_even += even
        sum_odd += odd
        sum_amplitude += amplitude

    energy = np.hypot(sum_even, sum_odd)
    assert first_amplitude is not None
    # Rayleigh-noise estimate from the smallest-scale response.
    tau = np.median(first_amplitude) / np.sqrt(np.log(4.0) + EPSILON)
    total_tau = tau * (1.0 - (1.0 / multiplier) ** scales) / (1.0 - 1.0 / multiplier)
    noise_mean = total_tau * np.sqrt(np.pi / 2.0)
    noise_sigma = total_tau * np.sqrt((4.0 - np.pi) / 2.0)
    energy = np.maximum(energy - (noise_mean + noise_k * noise_sigma), 0.0)
    return energy / (sum_amplitude + EPSILON)


def fsim(
    reference: np.ndarray,
    prediction: np.ndarray,
    *,
    pc_t: float = 0.85,
    gradient_t: float = 160.0,
) -> float:
    """Feature Similarity Index for two same-sized 8-bit grayscale images."""
    reference = _as_float_gray(reference)
    prediction = _as_float_gray(prediction)
    if reference.shape != prediction.shape:
        raise ValueError("FSIM inputs must have the same shape")
    if np.array_equal(reference, prediction):
        return 1.0
    pc_ref = _phase_congruency(reference)
    pc_pred = _phase_congruency(prediction)
    grad_ref = np.hypot(
        cv2.Scharr(reference, cv2.CV_64F, 1, 0) / 16.0,
        cv2.Scharr(reference, cv2.CV_64F, 0, 1) / 16.0,
    )
    grad_pred = np.hypot(
        cv2.Scharr(prediction, cv2.CV_64F, 1, 0) / 16.0,
        cv2.Scharr(prediction, cv2.CV_64F, 0, 1) / 16.0,
    )
    pc_similarity = (2.0 * pc_ref * pc_pred + pc_t) / (
        pc_ref * pc_ref + pc_pred * pc_pred + pc_t
    )
    gradient_similarity = (2.0 * grad_ref * grad_pred + gradient_t) / (
        grad_ref * grad_ref + grad_pred * grad_pred + gradient_t
    )
    weight = np.maximum(pc_ref, pc_pred)
    denominator = float(weight.sum())
    if denominator <= EPSILON:
        return float(np.clip(gradient_similarity.mean(), 0.0, 1.0))
    value = float((pc_similarity * gradient_similarity * weight).sum() / denominator)
    return float(np.clip(value, 0.0, 1.0))


def gmsd(reference: np.ndarray, prediction: np.ndarray, *, gradient_t: float = 170.0) -> float:
    """Gradient Magnitude Similarity Deviation in its native 0--1 scale."""
    reference = _as_float_gray(reference)
    prediction = _as_float_gray(prediction)
    if reference.shape != prediction.shape:
        raise ValueError("GMSD inputs must have the same shape")
    average_kernel = np.full((2, 2), 0.25, dtype=np.float64)
    # Keep the evaluator portable across agent images: OpenCV is already required
    # for image I/O, whereas SciPy is not installed in every MatMicroBench backend.
    # anchor=(0, 0) matches scipy.ndimage.convolve's alignment for this even kernel.
    reference = cv2.filter2D(
        reference,
        cv2.CV_64F,
        average_kernel,
        anchor=(0, 0),
        borderType=cv2.BORDER_REFLECT,
    )[::2, ::2]
    prediction = cv2.filter2D(
        prediction,
        cv2.CV_64F,
        average_kernel,
        anchor=(0, 0),
        borderType=cv2.BORDER_REFLECT,
    )[::2, ::2]
    horizontal = np.asarray([[1, 0, -1], [1, 0, -1], [1, 0, -1]], dtype=np.float64) / 3.0
    vertical = horizontal.T

    def magnitude(image: np.ndarray) -> np.ndarray:
        gx = cv2.filter2D(image, cv2.CV_64F, horizontal, borderType=cv2.BORDER_REFLECT)
        gy = cv2.filter2D(image, cv2.CV_64F, vertical, borderType=cv2.BORDER_REFLECT)
        return np.hypot(gx, gy)

    grad_ref, grad_pred = magnitude(reference), magnitude(prediction)
    quality_map = (2.0 * grad_ref * grad_pred + gradient_t) / (
        grad_ref * grad_ref + grad_pred * grad_pred + gradient_t
    )
    return float(np.clip(quality_map.std(ddof=0), 0.0, 1.0))


def binary_mask_score(reference: np.ndarray, prediction: np.ndarray) -> dict[str, float]:
    """Return Dice, IoU, and their equally weighted class score."""
    reference = np.asarray(reference, dtype=bool)
    prediction = np.asarray(prediction, dtype=bool)
    if reference.shape != prediction.shape:
        raise ValueError("mask inputs must have the same shape")
    intersection = int(np.count_nonzero(reference & prediction))
    ref_area = int(np.count_nonzero(reference))
    pred_area = int(np.count_nonzero(prediction))
    if ref_area == 0 and pred_area == 0:
        dice = iou = 1.0
    elif ref_area == 0 or pred_area == 0:
        dice = iou = 0.0
    else:
        dice = 2.0 * intersection / (ref_area + pred_area)
        iou = intersection / int(np.count_nonzero(reference | prediction))
    return {"dice": float(dice), "iou": float(iou), "class_score": float(0.5 * (dice + iou))}


def area_metrics(
    crack: np.ndarray,
    pore: np.ndarray,
    previous_crack: np.ndarray,
    previous_pore: np.ndarray,
) -> dict[str, float]:
    """Calculate the four benchmark ratios from current and predecessor masks."""
    crack = np.asarray(crack, dtype=bool)
    pore = np.asarray(pore, dtype=bool)
    previous_crack = np.asarray(previous_crack, dtype=bool)
    previous_pore = np.asarray(previous_pore, dtype=bool)
    if len({arr.shape for arr in (crack, pore, previous_crack, previous_pore)}) != 1:
        raise ValueError("all masks must have the same shape")
    joint = crack | pore
    previous_joint = previous_crack | previous_pore
    return {
        "defect_area_ratio": float(joint.mean()),
        "crack_area_ratio": float(crack.mean()),
        "pore_area_ratio": float(pore.mean()),
        "new_defect_area_ratio": float((joint & ~previous_joint).mean()),
    }


def finite_metric_payload(payload: Any, keys: tuple[str, ...]) -> dict[str, float]:
    """Validate and normalize a submitted metric object."""
    if not isinstance(payload, dict):
        raise ValueError("metric payload must be an object")
    result: dict[str, float] = {}
    for key in keys:
        value = float(payload[key])
        if not np.isfinite(value) or not 0.0 <= value <= 1.0:
            raise ValueError(f"{key} must be a finite value in [0, 1]")
        result[key] = value
    return result
