"""
Core movement-smoothness metrics.

Cross-comparable (dimensionless, amplitude/duration-normalized) metrics used to
compare Rem (Live2D param curves) vs MekaHime (optical-flow body motion):

  * SPARC  - Spectral Arc Length (Balasubramanian et al. 2015, IEEE TBME).
             Computed on the SPEED (velocity-magnitude) profile.
             Less-negative (closer to 0) = SMOOTHER. Spikier motion adds
             high-frequency content -> longer spectral arc -> more negative.
  * LDLJ-V - Log Dimensionless Jerk from velocity (Balasubramanian 2015,
             Melendez-Calderon). Dimensionless, amplitude+duration normalized.
             Less-negative = SMOOTHER. Snapping -> huge jerk -> very negative.

Reference implementation adapted from the authors' canonical repo
github.com/siva82kb/smoothness (Balasubramanian / Melendez-Calderon).

Scale-DEPENDENT diagnostics (good for Rem before/after, NOT cross-model):
  * njerk_rms     - RMS jerk normalized by peak speed and duration^... (raw feel)
  * max_framedelta- largest single-frame change in position (the "snap")
  * vel_peak/mean - velocity profile stats
"""
import numpy as np


def _as_speed(signal):
    signal = np.asarray(signal, dtype=float)
    return signal


def sparc(speed, fs, padlevel=4, fc=10.0, amp_th=0.05):
    """Spectral Arc Length of a speed profile. Less negative = smoother.

    speed : 1D velocity-magnitude (speed) profile
    fs    : sampling rate (Hz)
    Returns scalar SAL (<=0). Returns np.nan for degenerate signals.
    """
    speed = _as_speed(speed)
    if speed.size < 4 or np.allclose(speed, speed[0]):
        return np.nan
    nfft = int(pow(2, np.ceil(np.log2(len(speed))) + padlevel))
    f = np.arange(0, fs, fs / nfft)
    Mf = np.abs(np.fft.fft(speed, nfft))
    if Mf.max() == 0:
        return np.nan
    Mf = Mf / Mf.max()
    fc_inx = ((f <= fc) * 1).nonzero()[0]
    f_sel = f[fc_inx]
    Mf_sel = Mf[fc_inx]
    inx = ((Mf_sel >= amp_th) * 1).nonzero()[0]
    if inx.size < 2:
        return np.nan
    fc_inx = range(inx[0], inx[-1] + 1)
    f_sel = f_sel[fc_inx]
    Mf_sel = Mf_sel[fc_inx]
    sal = -np.sum(np.sqrt(
        np.power(np.diff(f_sel) / (f_sel[-1] - f_sel[0]), 2) +
        np.power(np.diff(Mf_sel), 2)))
    return float(sal)


def dimensionless_jerk_from_speed(speed, fs):
    """Dimensionless jerk (DLJ-V) computed from a speed profile.
    jerk = d2(speed)/dt2. Scaled by dur^3 / peak_speed^2. <=0."""
    speed = _as_speed(speed)
    if speed.size < 3:
        return np.nan
    peak = np.max(np.abs(speed))
    if peak == 0:
        return np.nan
    dt = 1.0 / fs
    dur = len(speed) * dt
    jerk = np.diff(speed, 2) / (dt ** 2)
    scale = (dur ** 3) / (peak ** 2)
    return float(-scale * np.sum(jerk ** 2) * dt)


def ldlj_v(speed, fs):
    """Log Dimensionless Jerk (velocity-based). Less negative = smoother."""
    dlj = dimensionless_jerk_from_speed(speed, fs)
    if dlj is None or np.isnan(dlj) or dlj == 0:
        return np.nan
    return float(-np.log(abs(dlj)))


def derivatives(pos, fs):
    """Return speed, accel, jerk time-series from a POSITION series."""
    pos = np.asarray(pos, dtype=float)
    dt = 1.0 / fs
    vel = np.gradient(pos, dt)
    acc = np.gradient(vel, dt)
    jrk = np.gradient(acc, dt)
    return vel, acc, jrk


def position_metrics(pos, fs):
    """Full smoothness scorecard for a single POSITION time-series.
    Used for Rem param curves (pos = param value over time)."""
    pos = np.asarray(pos, dtype=float)
    rng = float(np.ptp(pos))
    vel, acc, jrk = derivatives(pos, fs)
    speed = np.abs(vel)
    dur = len(pos) / fs
    out = {
        "n": int(len(pos)),
        "dur_s": float(dur),
        "range": rng,
        "vel_mean": float(np.mean(speed)),
        "vel_peak": float(np.max(speed)) if speed.size else np.nan,
        "acc_peak": float(np.max(np.abs(acc))) if acc.size else np.nan,
        "jerk_rms": float(np.sqrt(np.mean(jrk ** 2))) if jrk.size else np.nan,
        # max single-frame change in position = the "snap"
        "max_framedelta": float(np.max(np.abs(np.diff(pos)))) if pos.size > 1 else np.nan,
        # integrated squared jerk (raw, scale-dependent)
        "int_sq_jerk": float(np.sum(jrk ** 2) / fs) if jrk.size else np.nan,
        # cross-comparable, dimensionless:
        "sparc": sparc(speed, fs),
        "ldlj_v": ldlj_v(speed, fs),
    }
    return out


def speed_metrics(speed, fs):
    """Scorecard when the input IS ALREADY a speed/velocity profile
    (e.g. optical-flow magnitude for MekaHime)."""
    speed = np.asarray(speed, dtype=float)
    dt = 1.0 / fs
    acc = np.gradient(speed, dt)        # d(speed)/dt
    jrk = np.gradient(acc, dt)          # d2(speed)/dt2  ~ jerk
    out = {
        "n": int(len(speed)),
        "dur_s": float(len(speed) / fs),
        "vel_mean": float(np.mean(speed)),
        "vel_peak": float(np.max(speed)) if speed.size else np.nan,
        "acc_peak": float(np.max(np.abs(acc))) if acc.size else np.nan,
        "jerk_rms": float(np.sqrt(np.mean(jrk ** 2))) if jrk.size else np.nan,
        "max_framedelta": float(np.max(np.abs(np.diff(speed)))) if speed.size > 1 else np.nan,
        "sparc": sparc(speed, fs),
        "ldlj_v": ldlj_v(speed, fs),
    }
    return out
