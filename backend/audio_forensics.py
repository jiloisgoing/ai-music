"""
Robot Songs - Audio Forensic Analysis Engine
Real DSP-based analysis using librosa for detecting AI-generated audio.
Implements: MFCC stability, Formant Jitter/Shimmer, Breath Detection,
Neural Haze scanning, Lossy Codec analysis, Prosody & Emotional Drift.
"""

import numpy as np
import librosa
import io
import logging

logger = logging.getLogger(__name__)

# --- Thresholds ---
JITTER_HUMAN_MIN = 0.008      # Human vocal jitter typically > 0.8%
SHIMMER_HUMAN_MIN = 0.015     # Human shimmer typically > 1.5%
MFCC_VARIANCE_HUMAN_MIN = 3.5 # MFCCs should vary naturally
NEURAL_HAZE_THRESHOLD = -55   # dB threshold for 16k-22k Hz artifact band
BREATH_NOISE_FLOOR_NATURAL = -45  # Natural room tone dB


def analyze_audio_bytes(audio_bytes: bytes, sr_target: int = 22050) -> dict:
    """Full forensic analysis pipeline on raw audio bytes."""
    try:
        y, sr = librosa.load(io.BytesIO(audio_bytes), sr=sr_target, mono=True)
        duration = librosa.get_duration(y=y, sr=sr)

        results = {
            "duration_seconds": round(duration, 2),
            "sample_rate": sr,
            "has_vocals": False,
        }

        # Run all analyses
        mfcc_result = analyze_mfcc_stability(y, sr)
        jitter_shimmer = analyze_jitter_shimmer(y, sr)
        breath_result = analyze_breath_detection(y, sr)
        neural_haze = analyze_neural_haze(y, sr)
        codec_result = analyze_lossy_codec(y, sr)
        prosody_result = analyze_prosody_drift(y, sr)

        results["mfcc_analysis"] = mfcc_result
        results["jitter_shimmer"] = jitter_shimmer
        results["breath_detection"] = breath_result
        results["neural_haze"] = neural_haze
        results["codec_analysis"] = codec_result
        results["prosody_drift"] = prosody_result

        # Determine if vocals are present
        results["has_vocals"] = jitter_shimmer.get("vocal_detected", False)

        # Compute detection triggers
        triggers = compute_detection_triggers(results)
        results["detection_triggers"] = triggers

        # Compute overall forensic confidence
        results["forensic_confidence"] = compute_forensic_confidence(results)

        # Generate waveform from real audio data
        results["real_waveform"] = extract_waveform_envelope(y, neural_haze.get("flagged_regions", []), duration)

        return results

    except Exception as e:
        logger.error(f"Audio forensic analysis failed: {e}")
        return {"error": str(e), "detection_triggers": [], "forensic_confidence": 0}


def analyze_mfcc_stability(y: np.ndarray, sr: int) -> dict:
    """
    MFCC analysis: AI vocals (RVC/So-VITS-SVC) have unnaturally stable formants.
    Human vocals show natural variance in MFCCs due to breath, mouth shape changes.
    """
    mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, hop_length=512)

    # Per-coefficient variance across time
    mfcc_variances = np.var(mfccs, axis=1)
    mean_variance = float(np.mean(mfcc_variances))

    # Delta MFCCs (rate of change) - humans have more dynamic deltas
    delta_mfccs = librosa.feature.delta(mfccs)
    delta_variance = float(np.mean(np.var(delta_mfccs, axis=1)))

    # Coefficient-by-coefficient stability scores
    stability_per_coeff = []
    for i in range(13):
        cv = float(np.std(mfccs[i]) / (np.abs(np.mean(mfccs[i])) + 1e-8))
        stability_per_coeff.append(round(cv, 4))

    # Low variance = suspiciously stable = likely AI
    is_suspiciously_stable = mean_variance < MFCC_VARIANCE_HUMAN_MIN

    return {
        "mean_variance": round(mean_variance, 4),
        "delta_variance": round(delta_variance, 4),
        "stability_per_coefficient": stability_per_coeff,
        "is_suspiciously_stable": is_suspiciously_stable,
        "human_likeness_score": round(min(100, (mean_variance / MFCC_VARIANCE_HUMAN_MIN) * 70), 1),
        "interpretation": (
            "MFCC coefficients show unnaturally low variance — indicative of AI vocal synthesis"
            if is_suspiciously_stable
            else "MFCC variance within natural human range — formant shifts consistent with biological voice production"
        ),
    }


def analyze_jitter_shimmer(y: np.ndarray, sr: int) -> dict:
    """
    Biological Friction Test: Human vocal cords produce natural micro-variations.
    Jitter = pitch period variation, Shimmer = amplitude variation.
    AI voices often have sub-threshold jitter/shimmer.
    """
    # Extract pitch using pyin
    f0, voiced_flag, voiced_probs = librosa.pyin(
        y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'),
        sr=sr, hop_length=512
    )

    voiced_f0 = f0[~np.isnan(f0)]
    vocal_detected = len(voiced_f0) > 20  # Need enough voiced frames

    if not vocal_detected:
        return {
            "vocal_detected": False,
            "jitter_percent": 0,
            "shimmer_percent": 0,
            "jitter_flag": False,
            "shimmer_flag": False,
            "biological_friction_score": 0,
            "interpretation": "Insufficient vocal content detected for jitter/shimmer analysis",
        }

    # Jitter: relative average perturbation of pitch periods
    periods = 1.0 / (voiced_f0 + 1e-8)
    period_diffs = np.abs(np.diff(periods))
    jitter = float(np.mean(period_diffs) / (np.mean(periods) + 1e-8))

    # Shimmer: amplitude variation in voiced segments
    # Use RMS energy per frame
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    voiced_rms = rms[:len(voiced_flag)][voiced_flag > 0.5]
    if len(voiced_rms) > 2:
        rms_diffs = np.abs(np.diff(voiced_rms))
        shimmer = float(np.mean(rms_diffs) / (np.mean(voiced_rms) + 1e-8))
    else:
        shimmer = 0.0

    jitter_flag = jitter < JITTER_HUMAN_MIN
    shimmer_flag = shimmer < SHIMMER_HUMAN_MIN

    # Combined biological friction score (higher = more human)
    jitter_score = min(100, (jitter / JITTER_HUMAN_MIN) * 60)
    shimmer_score = min(100, (shimmer / SHIMMER_HUMAN_MIN) * 60)
    bio_score = round((jitter_score + shimmer_score) / 2, 1)

    return {
        "vocal_detected": True,
        "jitter_percent": round(jitter * 100, 3),
        "shimmer_percent": round(shimmer * 100, 3),
        "jitter_flag": jitter_flag,
        "shimmer_flag": shimmer_flag,
        "biological_friction_score": bio_score,
        "pitch_mean_hz": round(float(np.mean(voiced_f0)), 1),
        "pitch_std_hz": round(float(np.std(voiced_f0)), 2),
        "voiced_frames_ratio": round(float(np.sum(voiced_flag > 0.5) / len(voiced_flag)), 3),
        "interpretation": (
            f"Jitter ({round(jitter*100,2)}%) {'BELOW' if jitter_flag else 'within'} human threshold, "
            f"Shimmer ({round(shimmer*100,2)}%) {'BELOW' if shimmer_flag else 'within'} human threshold. "
            + ("Vocal texture appears synthetic — lacking natural biological micro-variations."
               if jitter_flag or shimmer_flag
               else "Vocal friction patterns consistent with natural human voice production.")
        ),
    }


def analyze_breath_detection(y: np.ndarray, sr: int) -> dict:
    """
    Breath Detection: Isolate low-decibel gaps between words.
    Natural recordings have room ambience in gaps; AI generates clean silence.
    """
    hop = 512
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    rms_db = librosa.amplitude_to_db(rms, ref=np.max)

    # Find silent/quiet regions (below -35 dB from peak)
    silence_threshold = -35
    quiet_mask = rms_db < silence_threshold
    quiet_regions = []
    in_quiet = False
    start_idx = 0

    for i, is_quiet in enumerate(quiet_mask):
        if is_quiet and not in_quiet:
            start_idx = i
            in_quiet = True
        elif not is_quiet and in_quiet:
            if i - start_idx > 3:  # At least ~70ms gap
                quiet_regions.append((start_idx, i))
            in_quiet = False

    if len(quiet_regions) == 0:
        return {
            "gap_count": 0,
            "avg_gap_noise_floor_db": 0,
            "natural_ambience_detected": False,
            "generated_silence_suspected": False,
            "breath_score": 50,
            "interpretation": "No significant gaps detected — continuous audio content.",
        }

    # Analyze noise floor in quiet regions
    gap_floors = []
    for s, e in quiet_regions:
        s_sample = s * hop
        e_sample = min(e * hop, len(y))
        gap_audio = y[s_sample:e_sample]
        if len(gap_audio) > 0:
            gap_rms = float(np.sqrt(np.mean(gap_audio**2)))
            gap_db = float(20 * np.log10(gap_rms + 1e-10))
            gap_floors.append(gap_db)

    avg_floor = float(np.mean(gap_floors)) if gap_floors else -80

    # Very low noise floor (< -70dB) suggests generated silence
    # Natural room tone is typically -40 to -55 dB
    generated_silence = avg_floor < -65
    natural_ambience = -55 < avg_floor < -35

    # Variance in gap noise floors (natural rooms have consistent but varied noise)
    floor_variance = float(np.var(gap_floors)) if len(gap_floors) > 1 else 0

    breath_score = round(min(100, max(0, (avg_floor + 70) * 3 + floor_variance * 10)), 1)

    return {
        "gap_count": len(quiet_regions),
        "avg_gap_noise_floor_db": round(avg_floor, 2),
        "noise_floor_variance": round(floor_variance, 4),
        "natural_ambience_detected": natural_ambience,
        "generated_silence_suspected": generated_silence,
        "breath_score": breath_score,
        "interpretation": (
            f"Detected {len(quiet_regions)} inter-word gaps. "
            + ("Noise floor ({:.1f} dB) is suspiciously low — consistent with digitally generated silence rather than natural room ambience.".format(avg_floor)
               if generated_silence
               else "Gap noise floor ({:.1f} dB) contains natural room ambience characteristics.".format(avg_floor))
        ),
    }


def analyze_neural_haze(y: np.ndarray, sr: int) -> dict:
    """
    Mel-Spectrogram Neural Haze Detection.
    Neural codec models (Encodec, SoundStream) leave artifacts in the 16k-22k Hz range.
    """
    # Compute mel spectrogram with high frequency resolution
    n_fft = 4096
    S = librosa.stft(y, n_fft=n_fft, hop_length=512)
    S_db = librosa.amplitude_to_db(np.abs(S), ref=np.max)

    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)

    # Isolate 16k-22k Hz band
    high_band_mask = (freqs >= 16000) & (freqs <= min(22050, sr // 2))
    if not np.any(high_band_mask):
        return {
            "neural_haze_detected": False,
            "high_band_energy_db": -80,
            "haze_score": 0,
            "flagged_regions": [],
            "interpretation": "Sample rate too low for neural haze analysis (needs > 32kHz).",
        }

    high_band_energy = S_db[high_band_mask, :]
    mean_high_energy = float(np.mean(high_band_energy))

    # Full spectrum for comparison
    mid_band_mask = (freqs >= 2000) & (freqs <= 8000)
    mid_energy = float(np.mean(S_db[mid_band_mask, :])) if np.any(mid_band_mask) else -60

    # Ratio: neural codecs often have disproportionately high energy in the haze band
    energy_ratio = mean_high_energy - mid_energy
    haze_detected = mean_high_energy > NEURAL_HAZE_THRESHOLD and energy_ratio > -20

    # Find temporal regions where haze is strongest
    flagged_regions = []
    frame_energies = np.mean(high_band_energy, axis=0)
    times = librosa.frames_to_time(np.arange(len(frame_energies)), sr=sr, hop_length=512)

    # Sliding window to find hotspots
    window = 20
    for i in range(0, len(frame_energies) - window, window):
        segment_energy = float(np.mean(frame_energies[i:i + window]))
        if segment_energy > NEURAL_HAZE_THRESHOLD:
            start_t = times[i] if i < len(times) else 0
            end_t = times[min(i + window, len(times) - 1)]
            flagged_regions.append({
                "start": round(start_t, 1),
                "end": round(end_t, 1),
                "energy_db": round(segment_energy, 1),
            })

    haze_score = round(max(0, min(100, (mean_high_energy + 80) * 2)), 1)

    return {
        "neural_haze_detected": haze_detected,
        "high_band_energy_db": round(mean_high_energy, 2),
        "mid_band_energy_db": round(mid_energy, 2),
        "energy_ratio_db": round(energy_ratio, 2),
        "haze_score": haze_score,
        "flagged_regions": flagged_regions[:10],  # Limit to top 10
        "interpretation": (
            f"Neural Haze {'DETECTED' if haze_detected else 'not detected'} in 16k-22kHz band. "
            f"High-band energy: {round(mean_high_energy, 1)} dB "
            + ("— spectral artifacts consistent with neural codec reconstruction (Encodec/SoundStream)."
               if haze_detected
               else "— high-frequency content appears natural.")
        ),
    }


def analyze_lossy_codec(y: np.ndarray, sr: int) -> dict:
    """
    Lossy Codec Analysis: Detect telltale signs of multiple codec passes.
    AI-generated audio often goes through multiple encode/decode cycles,
    leaving characteristic spectral holes and banding.
    """
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512))
    S_db = librosa.amplitude_to_db(S, ref=np.max)
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)

    # Check for spectral banding (codec artifacts create regular frequency holes)
    spectral_mean = np.mean(S_db, axis=1)
    spectral_diff = np.diff(spectral_mean)
    sharp_transitions = np.sum(np.abs(spectral_diff) > 8)
    banding_score = float(sharp_transitions / len(spectral_diff) * 100)

    # Check for hard frequency cutoff (lossy codecs cut at specific frequencies)
    high_idx = np.where(freqs > 15000)[0]
    if len(high_idx) > 0:
        high_energy = np.mean(S_db[high_idx, :])
        has_hard_cutoff = high_energy < -70
    else:
        high_energy = -80
        has_hard_cutoff = True

    # Spectral flatness (codec artifacts reduce flatness in certain bands)
    flatness = librosa.feature.spectral_flatness(y=y, hop_length=512)[0]
    mean_flatness = float(np.mean(flatness))
    flatness_variance = float(np.var(flatness))

    # Multi-pass detection: look for periodic spectral nulls
    null_count = int(np.sum(spectral_mean < -70))
    multi_pass_suspected = null_count > len(spectral_mean) * 0.15

    codec_integrity_score = round(max(0, min(100,
        100 - banding_score * 3 - (10 if has_hard_cutoff else 0) - (20 if multi_pass_suspected else 0)
    )), 1)

    return {
        "banding_score": round(banding_score, 2),
        "has_hard_cutoff": has_hard_cutoff,
        "cutoff_energy_db": round(float(high_energy), 2),
        "spectral_flatness": round(mean_flatness, 6),
        "flatness_variance": round(flatness_variance, 8),
        "spectral_null_count": null_count,
        "multi_pass_suspected": multi_pass_suspected,
        "codec_integrity_score": codec_integrity_score,
        "interpretation": (
            f"Spectral banding: {round(banding_score, 1)}%. "
            + ("Hard frequency cutoff detected. " if has_hard_cutoff else "")
            + ("Multiple codec passes suspected — periodic spectral nulls found. " if multi_pass_suspected else "")
            + (f"Codec integrity: {codec_integrity_score}%.")
        ),
    }


def analyze_prosody_drift(y: np.ndarray, sr: int) -> dict:
    """
    Prosody and Emotional Drift Analysis.
    Human speech has natural prosodic variation (pitch contour, timing, energy).
    AI-generated speech often has mechanically consistent prosody.
    """
    # Extract pitch contour
    f0, voiced_flag, _ = librosa.pyin(
        y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'),
        sr=sr, hop_length=512
    )

    voiced_f0 = f0[~np.isnan(f0)]
    if len(voiced_f0) < 10:
        return {
            "prosody_variance": 0,
            "energy_drift": 0,
            "tempo_regularity": 0,
            "emotional_range_score": 0,
            "interpretation": "Insufficient voiced content for prosody analysis.",
        }

    # Pitch range and variance (emotional drift indicator)
    pitch_range = float(np.max(voiced_f0) - np.min(voiced_f0))
    pitch_cv = float(np.std(voiced_f0) / (np.mean(voiced_f0) + 1e-8))

    # Energy contour analysis
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    # Segment into ~2s chunks and measure energy drift
    chunk_size = max(1, int(2 * sr / 512))
    energy_chunks = [float(np.mean(rms[i:i+chunk_size])) for i in range(0, len(rms), chunk_size)]
    energy_drift = float(np.std(energy_chunks) / (np.mean(energy_chunks) + 1e-8)) if len(energy_chunks) > 1 else 0

    # Tempo analysis: onset detection for rhythm regularity
    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=512)
    tempo, beats = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=512)
    if len(beats) > 2:
        beat_intervals = np.diff(librosa.frames_to_time(beats, sr=sr, hop_length=512))
        tempo_regularity = float(1 - np.std(beat_intervals) / (np.mean(beat_intervals) + 1e-8))
    else:
        tempo_regularity = 0.5

    # Emotional range score (higher = more natural variation)
    emotional_range = round(min(100, pitch_cv * 200 + energy_drift * 150), 1)

    return {
        "prosody_variance": round(pitch_cv, 4),
        "pitch_range_hz": round(pitch_range, 1),
        "energy_drift": round(energy_drift, 4),
        "tempo_regularity": round(tempo_regularity, 4),
        "estimated_bpm": round(float(tempo) if np.isscalar(tempo) else float(tempo[0]), 1),
        "emotional_range_score": emotional_range,
        "interpretation": (
            f"Pitch variation coefficient: {round(pitch_cv, 3)}, Energy drift: {round(energy_drift, 3)}. "
            + ("Prosody shows natural emotional variation — pitch and energy contours drift organically."
               if emotional_range > 40
               else "Prosody appears mechanically consistent — limited emotional variation detected, potential AI synthesis indicator.")
        ),
    }


def extract_waveform_envelope(y: np.ndarray, flagged_regions: list, duration: float) -> list:
    """Extract real waveform envelope data for frontend visualization."""
    n_bars = 60
    chunk_size = len(y) // n_bars
    bars = []

    for i in range(n_bars):
        start = i * chunk_size
        end = min(start + chunk_size, len(y))
        chunk = y[start:end]
        rms_val = float(np.sqrt(np.mean(chunk**2)))
        # Normalize to 0-1 range
        normalized = min(1.0, rms_val * 8)

        # Check if this bar falls in a flagged region
        bar_time = (i / n_bars) * duration
        flagged = any(
            r["start"] <= bar_time <= r["end"]
            for r in flagged_regions
        )

        bars.append({
            "value": round(max(0.05, normalized), 3),
            "flagged": flagged,
        })

    return bars


def compute_detection_triggers(results: dict) -> list:
    """Compile list of specific detection triggers from all analyses."""
    triggers = []

    mfcc = results.get("mfcc_analysis", {})
    if mfcc.get("is_suspiciously_stable"):
        triggers.append({
            "trigger": "Unnaturally stable MFCCs",
            "severity": "high",
            "detail": f"Mean MFCC variance ({mfcc.get('mean_variance', 0):.3f}) below human threshold ({MFCC_VARIANCE_HUMAN_MIN})",
        })

    js = results.get("jitter_shimmer", {})
    if js.get("jitter_flag"):
        triggers.append({
            "trigger": "Lack of natural jitter",
            "severity": "high",
            "detail": f"Vocal jitter ({js.get('jitter_percent', 0):.3f}%) below biological threshold ({JITTER_HUMAN_MIN*100}%)",
        })
    if js.get("shimmer_flag"):
        triggers.append({
            "trigger": "Lack of natural shimmer",
            "severity": "high",
            "detail": f"Vocal shimmer ({js.get('shimmer_percent', 0):.3f}%) below biological threshold ({SHIMMER_HUMAN_MIN*100}%)",
        })

    breath = results.get("breath_detection", {})
    if breath.get("generated_silence_suspected"):
        triggers.append({
            "trigger": "Generated silence detected",
            "severity": "medium",
            "detail": f"Inter-word gaps show noise floor ({breath.get('avg_gap_noise_floor_db', 0):.1f} dB) consistent with digital silence, not natural room ambience",
        })

    haze = results.get("neural_haze", {})
    if haze.get("neural_haze_detected"):
        triggers.append({
            "trigger": "Neural codec artifacts detected",
            "severity": "high",
            "detail": f"Spectral artifacts in 16k-22kHz range ({haze.get('high_band_energy_db', 0):.1f} dB) — neural codec reconstruction signature",
        })

    codec = results.get("codec_analysis", {})
    if codec.get("multi_pass_suspected"):
        triggers.append({
            "trigger": "Multiple codec passes detected",
            "severity": "medium",
            "detail": f"Periodic spectral nulls ({codec.get('spectral_null_count', 0)}) suggest multi-pass encoding",
        })

    prosody = results.get("prosody_drift", {})
    if prosody.get("emotional_range_score", 100) < 30:
        triggers.append({
            "trigger": "Mechanical prosody pattern",
            "severity": "medium",
            "detail": f"Emotional range score ({prosody.get('emotional_range_score', 0)}) indicates limited prosodic variation",
        })

    return triggers


def compute_forensic_confidence(results: dict) -> dict:
    """Compute overall confidence score from all analysis modules."""
    scores = {}

    mfcc = results.get("mfcc_analysis", {})
    scores["mfcc"] = mfcc.get("human_likeness_score", 50)

    js = results.get("jitter_shimmer", {})
    scores["biological_friction"] = js.get("biological_friction_score", 50)

    breath = results.get("breath_detection", {})
    scores["breath"] = breath.get("breath_score", 50)

    haze = results.get("neural_haze", {})
    scores["neural_haze"] = max(0, 100 - haze.get("haze_score", 50))

    codec = results.get("codec_analysis", {})
    scores["codec_integrity"] = codec.get("codec_integrity_score", 50)

    prosody = results.get("prosody_drift", {})
    scores["prosody"] = prosody.get("emotional_range_score", 50)

    # Weighted average (vocal analyses weighted more if vocals present)
    has_vocals = results.get("has_vocals", False)
    if has_vocals:
        weights = {"mfcc": 0.2, "biological_friction": 0.25, "breath": 0.1, "neural_haze": 0.15, "codec_integrity": 0.1, "prosody": 0.2}
    else:
        weights = {"mfcc": 0.1, "biological_friction": 0.05, "breath": 0.05, "neural_haze": 0.3, "codec_integrity": 0.3, "prosody": 0.2}

    overall = sum(scores.get(k, 50) * w for k, w in weights.items())

    return {
        "overall": round(overall, 1),
        "component_scores": {k: round(v, 1) for k, v in scores.items()},
        "weights_used": {k: round(v, 2) for k, v in weights.items()},
    }
