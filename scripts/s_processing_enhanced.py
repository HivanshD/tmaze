"""
Enhanced S Matrix Processing Module - FIXED VERSION
==============================================================================

CRITICAL FIXES:
1. Unit bug fixed: max_jump_cm converted to px using px_per_cm
2. SNR computed from continuous signal BEFORE thresholding
3. Amplitude mode fully supported (no forced binarization)
4. Correlation metric made optional

Author: Enhanced for T-maze remapping study
Date: February 2026
Version: 2.1 (FIXED)
"""

import numpy as np
import h5py
from scipy.ndimage import gaussian_filter1d
import warnings


# =============================================================================
# CONFIGURATION
# =============================================================================

def get_default_config():
    """
    Default configuration for S processing.
    """
    return {
        # Behavioral parameters
        'fps': 20.0,
        'px_per_cm': 5.0,  # CRITICAL for unit conversion
        'likelihood_threshold': 0.9,
        'speed_threshold': 2.0,  # cm/s
        'max_jump_cm': 50.0,  # Will be converted to px
        
        # SNR filtering
        'use_snr_filter': False,  # Disabled by default for CNMF S
        'snr_threshold': 6.0,
        
        # Temporal processing
        'temporal_method': 'condense',  # 'condense', 'smooth', or 'none'
        'condense_window': 3,
        'smooth_sigma': 1.0,
        
        # Output
        'output_mode': 'amplitude',  # 'amplitude' or 'binary'
        'validate': True
    }


# =============================================================================
# BEHAVIOR MASK (FIXED UNITS)
# =============================================================================

def create_behavior_mask(x, y, likelihood, speed=None, config=None):
    """
    Create behavior mask based on tracking quality and movement.
    
    🔧 FIXED: Proper unit handling for max_jump
    
    Parameters
    ----------
    x, y : arrays
        Position in PIXELS (aligned to neural time)
    likelihood : array
        DLC likelihood scores
    speed : array, optional
        Speed in cm/s
    config : dict
        Configuration with px_per_cm for unit conversion
    
    Returns
    -------
    mask : boolean array
        True for good frames, False for bad
    stats : dict
        Masking statistics
    """
    if config is None:
        config = get_default_config()
    
    n_frames = len(x)
    
    # Initialize all as good
    mask = np.ones(n_frames, dtype=bool)
    
    # 1) Likelihood filtering
    lik_thresh = config.get('likelihood_threshold', 0.9)
    bad_lik = likelihood < lik_thresh
    mask &= ~bad_lik
    
    # 2) Position validity
    bad_pos = ~(np.isfinite(x) & np.isfinite(y))
    mask &= ~bad_pos
    
    # 3) Speed filtering (if provided)
    if speed is not None:
        speed_thresh = config.get('speed_threshold', 2.0)  # cm/s
        bad_speed = speed < speed_thresh
        mask &= ~bad_speed
    else:
        bad_speed = np.zeros(n_frames, dtype=bool)
    
    # 4) Jump detection - 🔧 FIXED UNITS!
    max_jump_cm = config.get('max_jump_cm', 50.0)
    px_per_cm = config.get('px_per_cm', 5.0)
    
    # Convert to pixels for comparison
    max_jump_px = max_jump_cm * px_per_cm
    
    # Compute jumps in pixels
    dx = np.diff(x, prepend=x[0])
    dy = np.diff(y, prepend=y[0])
    jumps = np.sqrt(dx**2 + dy**2)
    bad_jumps = jumps > max_jump_px
    mask &= ~bad_jumps
    
    # Statistics
    stats = {
        'n_frames': n_frames,
        'n_bad_likelihood': bad_lik.sum(),
        'pct_bad_likelihood': 100 * bad_lik.sum() / n_frames,
        'n_bad_position': bad_pos.sum(),
        'pct_bad_position': 100 * bad_pos.sum() / n_frames,
        'n_bad_speed': bad_speed.sum() if speed is not None else 0,
        'pct_bad_speed': 100 * bad_speed.sum() / n_frames if speed is not None else 0,
        'n_bad_jumps': bad_jumps.sum(),
        'pct_bad_jumps': 100 * bad_jumps.sum() / n_frames,
        'n_good': mask.sum(),
        'pct_good': 100 * mask.sum() / n_frames,
        'max_jump_cm': max_jump_cm,
        'max_jump_px': max_jump_px,
        'px_per_cm': px_per_cm
    }
    
    return mask, stats


# =============================================================================
# SNR FILTERING (FIXED - Compute from continuous signal)
# =============================================================================

def compute_snr_from_continuous(S, use_snr=True, snr_threshold=6.0):
    """
    Compute SNR from continuous signal BEFORE thresholding.
    
    🔧 FIXED: Computes baseline noise from continuous S, not sparse E
    
    Parameters
    ----------
    S : array (n_neurons, n_frames)
        Continuous deconvolved signal
    use_snr : bool
        Whether to apply SNR filtering
    snr_threshold : float
        SNR threshold (6.0 typical)
    
    Returns
    -------
    snr_mask : boolean array (n_neurons, n_frames)
        True for events passing SNR
    snr_per_neuron : array
        Median SNR per neuron
    """
    n_neurons, n_frames = S.shape
    
    if not use_snr:
        return np.ones((n_neurons, n_frames), dtype=bool), np.zeros(n_neurons)
    
    snr_mask = np.ones((n_neurons, n_frames), dtype=bool)
    snr_per_neuron = np.zeros(n_neurons)
    n_skipped = 0
    
    for i in range(n_neurons):
        # Compute baseline noise from continuous signal
        # robust_sigma = 1.4826 * MAD
        signal = S[i, :]
        median = np.median(signal)
        mad = np.median(np.abs(signal - median))
        baseline_sigma = 1.4826 * mad
        
        if baseline_sigma < 1e-6:
            # Skip this neuron - baseline too low
            n_skipped += 1
            continue
        
        # Compute SNR for each frame
        snr = (signal - median) / baseline_sigma
        snr_per_neuron[i] = np.median(snr[snr > 0]) if (snr > 0).any() else 0
        
        # Mask frames below threshold
        snr_mask[i, :] = snr >= snr_threshold
    
    if n_skipped > 0:
        print(f"  ⚠️  Skipped SNR filtering for {n_skipped}/{n_neurons} neurons (baseline_sigma ≈ 0)")
    
    return snr_mask, snr_per_neuron


# =============================================================================
# TEMPORAL PROCESSING
# =============================================================================

def temporal_condense(S, window=3):
    """
    Condense bursts: keep max within sliding window.
    """
    n_neurons, n_frames = S.shape
    S_condensed = np.zeros_like(S)
    
    for i in range(n_neurons):
        for t in range(n_frames):
            start = max(0, t - window // 2)
            end = min(n_frames, t + window // 2 + 1)
            S_condensed[i, t] = np.max(S[i, start:end])
    
    return S_condensed


def temporal_smooth(S, sigma=1.0):
    """
    Gaussian smoothing along time axis.
    """
    n_neurons = S.shape[0]
    S_smooth = np.zeros_like(S)
    
    for i in range(n_neurons):
        S_smooth[i, :] = gaussian_filter1d(S[i, :], sigma)
    
    return S_smooth


# =============================================================================
# MAIN PROCESSING FUNCTION
# =============================================================================

def process_s_matrix_complete(S_raw, behavior_dict, config=None):
    """
    Complete S matrix processing pipeline.
    
    🔧 FIXED:
    - Proper unit conversion (px vs cm)
    - SNR from continuous signal
    - Amplitude mode support
    
    Parameters
    ----------
    S_raw : array (n_neurons, n_frames) or (n_frames, n_neurons)
        Raw S matrix from CNMF
    behavior_dict : dict
        Must contain: 'x', 'y', 'likelihood'
        Optional: 'speed'
    config : dict
        Processing configuration
    
    Returns
    -------
    E_processed : array (n_neurons, n_frames)
        Processed activity matrix
    stats : dict
        Processing statistics
    """
    if config is None:
        config = get_default_config()
    
    # Ensure correct shape (n_neurons, n_frames)
    if S_raw.shape[0] > S_raw.shape[1]:
        S_raw = S_raw.T
        print(f"  🔧 Transposed S: → {S_raw.shape}")
    
    n_neurons, n_frames = S_raw.shape
    
    # Extract behavior
    x = behavior_dict['x']
    y = behavior_dict['y']
    likelihood = behavior_dict['likelihood']
    speed = behavior_dict.get('speed', None)
    
    print(f"\n  Processing S matrix: {S_raw.shape}")
    print(f"  Config: {config.get('output_mode', 'amplitude')} mode, "
          f"temporal={config.get('temporal_method', 'condense')}")
    
    # Step 1: Clip negatives
    S = np.maximum(S_raw, 0)
    
    # Step 2: SNR filtering (FIXED - from continuous signal)
    if config.get('use_snr_filter', False):
        print("  Applying SNR filter...")
        snr_mask, snr_per_neuron = compute_snr_from_continuous(
            S, use_snr=True, 
            snr_threshold=config.get('snr_threshold', 6.0)
        )
        S = S * snr_mask  # Zero out low-SNR events
        median_snr = np.median(snr_per_neuron[snr_per_neuron > 0])
        print(f"    Median SNR: {median_snr:.2f}")
    else:
        snr_per_neuron = np.zeros(n_neurons)
        median_snr = 0
    
    # Step 3: Temporal processing
    temporal_method = config.get('temporal_method', 'condense')
    if temporal_method == 'condense':
        window = config.get('condense_window', 3)
        S = temporal_condense(S, window=window)
        print(f"  Temporal condensation (window={window})")
    elif temporal_method == 'smooth':
        sigma = config.get('smooth_sigma', 1.0)
        S = temporal_smooth(S, sigma=sigma)
        print(f"  Temporal smoothing (sigma={sigma})")
    
    # Step 4: Behavior masking (FIXED UNITS)
    behavior_mask, mask_stats = create_behavior_mask(x, y, likelihood, speed, config)
    
    print(f"\n  Behavior masking:")
    print(f"    Likelihood bad: {mask_stats['pct_bad_likelihood']:.1f}%")
    print(f"    Position bad: {mask_stats['pct_bad_position']:.1f}%")
    if speed is not None:
        print(f"    Speed bad: {mask_stats['pct_bad_speed']:.1f}%")
    print(f"    Jumps bad: {mask_stats['pct_bad_jumps']:.1f}% "
          f"(threshold: {mask_stats['max_jump_cm']:.1f} cm = {mask_stats['max_jump_px']:.1f} px)")
    print(f"    → Valid: {mask_stats['pct_good']:.1f}%")
    
    # Apply mask
    S[:, ~behavior_mask] = 0
    
    # Step 5: Output mode
    output_mode = config.get('output_mode', 'amplitude')
    if output_mode == 'binary':
        E_processed = (S > 0).astype(float)
        print(f"  Output: Binary mode")
    else:
        E_processed = S
        print(f"  Output: Amplitude mode (Tong-compatible)")
    
    # Step 6: Validation
    if config.get('validate', True):
        stats = compute_validation_stats(E_processed, config['fps'])
        stats['behavior_mask_stats'] = mask_stats
        stats['median_snr'] = median_snr
        
        print(f"\n  Validation:")
        print(f"    Mean rate: {stats['mean_rate_hz']:.3f} Hz")
        print(f"    Sparsity: {stats['mean_sparsity']:.3f}")
        print(f"    Active neurons: {stats['n_active_neurons']}/{n_neurons}")
    else:
        stats = {'behavior_mask_stats': mask_stats, 'median_snr': median_snr}
    
    return E_processed, stats


def compute_validation_stats(E, fps):
    """
    Compute validation statistics.
    """
    n_neurons, n_frames = E.shape
    
    # Per-neuron stats
    active = (E > 0).sum(axis=1) > 0
    sparsity = (E > 0).mean(axis=1)
    rate_hz = (E > 0).sum(axis=1) / (n_frames / fps)
    
    stats = {
        'n_neurons': n_neurons,
        'n_frames': n_frames,
        'n_active_neurons': active.sum(),
        'mean_sparsity': sparsity[active].mean() if active.any() else 0,
        'mean_rate_hz': rate_hz[active].mean() if active.any() else 0,
        'median_rate_hz': np.median(rate_hz[active]) if active.any() else 0
    }
    
    return stats


# =============================================================================
# CONVENIENCE WRAPPER
# =============================================================================

def process_s_matrix_simple(S_raw, x, y, likelihood, speed=None, 
                            fps=20.0, px_per_cm=5.0,
                            use_snr=False, output_mode='amplitude'):
    """
    Simplified wrapper for common use case.
    """
    behavior_dict = {
        'x': x,
        'y': y,
        'likelihood': likelihood,
        'speed': speed
    }
    
    config = get_default_config()
    config.update({
        'fps': fps,
        'px_per_cm': px_per_cm,
        'use_snr_filter': use_snr,
        'output_mode': output_mode
    })
    
    return process_s_matrix_complete(S_raw, behavior_dict, config)