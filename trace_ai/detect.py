"""Rule-based incident detection and severity scoring for TRACE AI."""

from __future__ import annotations

import csv
import json
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path

from trace_ai.config import Settings
from trace_ai.masking import mask
from trace_ai.schemas import Detection, Evidence, SeverityType, Signal
from trace_ai.tools import _parse_iso, safe_path


def load_signal(folder: str | Path) -> Signal:
    """Load signal.json from the incident folder."""
    path = safe_path(folder, "signal.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    return Signal.model_validate(data)


def history_for_same_time(folder: str | Path, signal: Signal) -> list[float]:
    """Load historical metric values from earlier days at the same time of day."""
    if not signal.metric:
        return []
    metrics_path = safe_path(folder, "metrics.csv")
    if not metrics_path.exists():
        return []

    target_date = signal.time.date()
    target_minutes = signal.time.hour * 60 + signal.time.minute
    values: list[float] = []

    with metrics_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            if row.get("service") != signal.service or row.get("metric") != signal.metric:
                continue
            try:
                if not row.get("time"):
                    continue
                row_dt = _parse_iso(str(row["time"]))
                val = float(row["value"])
            except (ValueError, TypeError, KeyError):
                continue
            if row_dt.date() >= target_date:
                continue
            row_minutes = row_dt.hour * 60 + row_dt.minute
            diff = abs(row_minutes - target_minutes)
            if min(diff, 1440 - diff) <= 30:
                values.append(val)
    return values


def _severity_from_deviation(abs_dev_pct: float, downstream_count: int) -> SeverityType:
    if abs_dev_pct >= 80.0 and downstream_count >= 2:
        return "critical"
    if abs_dev_pct >= 80.0 or (abs_dev_pct >= 50.0 and downstream_count >= 1):
        return "high"
    if abs_dev_pct >= 30.0:
        return "medium"
    return "low"


def _severity_without_numbers(message: str | None, downstream_count: int) -> SeverityType:
    msg = (message or "").lower()
    is_severe = bool(re.search(r"\b(?:critical|fatal|abort|failed|crash|down)\b", msg))
    if is_severe and downstream_count >= 2:
        return "critical"
    if is_severe or downstream_count >= 2:
        return "high"
    if downstream_count >= 1:
        return "medium"
    return "low"


def detect(
    signal: Signal,
    history: list[float],
    downstream_count: int,
    settings: Settings,
) -> Detection:
    """Determine whether the signal is a real incident and assign rule-based severity."""
    if signal.value is None:
        severity = _severity_without_numbers(signal.message, downstream_count)
        return Detection(
            is_incident=True,
            severity=severity,
            deviation_percent=None,
            reason=(
                "Alert has no numeric metric value; treating as a real incident "
                f"(downstream_count={downstream_count})."
            ),
        )

    if len(history) >= settings.min_history_points:
        mean = statistics.mean(history)
        stdev = statistics.pstdev(history)
        dev_pct = ((signal.value - mean) / mean) * 100.0 if mean != 0 else 0.0

        if stdev == 0:
            is_anomalous = signal.value != mean
            z_score = float("inf") if is_anomalous else 0.0
        else:
            z_score = abs(signal.value - mean) / stdev
            is_anomalous = z_score >= settings.history_zscore_threshold

        within_rel_tolerance = abs(dev_pct) < settings.min_relative_change * 100.0
        if not is_anomalous or within_rel_tolerance:
            return Detection(
                is_incident=False,
                severity="none",
                deviation_percent=round(dev_pct, 2),
                reason=(
                    f"False alarm: value {signal.value} is within normal range for this time of day "
                    f"(history mean={mean:.2f}, stdev={stdev:.2f}, z={z_score:.2f}, dev={dev_pct:.1f}%)."
                ),
            )

        severity = _severity_from_deviation(abs(dev_pct), downstream_count)
        return Detection(
            is_incident=True,
            severity=severity,
            deviation_percent=round(dev_pct, 2),
            reason=(
                f"Anomaly detected vs same-time history: value={signal.value}, "
                f"mean={mean:.2f}, z={z_score:.2f}, deviation={dev_pct:.1f}%, "
                f"downstream_count={downstream_count}."
            ),
        )

    if signal.baseline is not None and signal.baseline != 0:
        dev_ratio = abs(signal.value - signal.baseline) / abs(signal.baseline)
        dev_pct = ((signal.value - signal.baseline) / signal.baseline) * 100.0
        if dev_ratio < settings.baseline_deviation_threshold:
            return Detection(
                is_incident=False,
                severity="none",
                deviation_percent=round(dev_pct, 2),
                reason=(
                    f"False alarm: deviation {dev_pct:.1f}% is below threshold "
                    f"{settings.baseline_deviation_threshold * 100:.0f}%."
                ),
            )
        severity = _severity_from_deviation(abs(dev_pct), downstream_count)
        return Detection(
            is_incident=True,
            severity=severity,
            deviation_percent=round(dev_pct, 2),
            reason=(
                f"Baseline deviation detected (insufficient history): value={signal.value}, "
                f"baseline={signal.baseline}, deviation={dev_pct:.1f}%, "
                f"downstream_count={downstream_count}."
            ),
        )

    severity = _severity_without_numbers(signal.message, downstream_count)
    return Detection(
        is_incident=True,
        severity=severity,
        deviation_percent=None,
        reason="Insufficient history and no baseline; treating alert as a real incident.",
    )


def build_detection_evidence(
    signal: Signal,
    detection: Detection,
    history: list[float],
    settings: Settings,
) -> Evidence:
    """Build a masked Evidence record summarizing the signal and detection result."""
    metric_str = signal.metric if signal.metric is not None else "N/A"
    value_str = str(signal.value) if signal.value is not None else "N/A"

    if len(history) >= settings.min_history_points:
        ref_label = f"historical_mean={statistics.mean(history):.2f}"
    elif signal.baseline is not None:
        ref_label = f"baseline={signal.baseline}"
    else:
        ref_label = "baseline=N/A"

    dev_str = (
        f"{detection.deviation_percent:.2f}%"
        if detection.deviation_percent is not None
        else "N/A"
    )
    msg_part = f" message={signal.message}" if signal.message else ""
    raw_text = (
        f"Alert detected at time={signal.time.isoformat()} service={signal.service} "
        f"metric={metric_str} value={value_str} {ref_label} "
        f"deviation_percent={dev_str} severity={detection.severity}.{msg_part}"
    )
    return Evidence(
        id="",
        source="signal.json + detection",
        time=signal.time,
        service=signal.service,
        text=mask(raw_text),
    )
