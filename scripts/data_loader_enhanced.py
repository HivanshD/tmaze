"""
================================================================================
ENHANCED DATA LOADER - Load CNMF (C, S, A) and DLC Behavioral Data
================================================================================

Handles loading of:
- HDF5 files containing neural data (C, S, A matrices)
- DLC CSV files containing behavioral tracking data
- CNMF metadata and quality components (NEW!)

File naming convention:
- DLC: {date}_trial{1/2}_DLC.csv (e.g., "0703_trial1_DLC.csv")
- HDF5: YYYY-MM-DD_cnmf.hdf5 and YYYY-MM-DD_cnmf(1).hdf5

Conventions:
- Neural data shape: ALWAYS (neurons, frames)
- Positions: pixels (convert to cm using px_per_cm later)
- No preprocessing in loading - raw data only

Enhancements (v5.0):
- Load quality components (idx_components) for filtering
- Load additional CNMF metadata if available
- Better error messages
- Validation checks

Author: Hivansh Dhakne (enhanced)
Date: February 2026
Version: 5.0 (Enhanced Production)
================================================================================
"""

import numpy as np
import pandas as pd
import h5py
from pathlib import Path
from typing import Dict, Tuple, Optional
import warnings


def load_cnmf_hdf5(filepath: str, load_quality_idx: bool = True) -> Dict[str, np.ndarray]:
    """
    Load CNMF estimates from HDF5 file.
    
    Args:
        filepath: Path to CNMF .hdf5 file
        load_quality_idx: Whether to load quality component indices (NEW!)
        
    Returns:
        dict with keys:
            'C': Calcium traces, shape (neurons, frames)
            'S': Deconvolved spikes, shape (neurons, frames)
            'A': Spatial components (sparse matrix or dense array)
            'idx_components': Quality filtered neuron indices (NEW!)
            'b': Background components (if available)
            'f': Temporal background (if available)
            
    Note:
        C and S are ALWAYS returned as (neurons, frames).
        If loaded as (frames, neurons), they will be transposed.
        idx_components are 0-indexed (converted from MATLAB 1-indexed)
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"HDF5 file not found: {filepath}")
    
    with h5py.File(filepath, 'r') as f:
        # Navigate to estimates group
        if 'estimates' not in f:
            raise ValueError(f"'estimates' group not found in {filepath}")
        
        estimates = f['estimates']
        
        # Load C (calcium traces) - REQUIRED
        if 'C' not in estimates:
            raise ValueError(f"'C' not found in estimates group")
        C = np.array(estimates['C'])
        
        # Load S (deconvolved spikes) - REQUIRED for good analysis
        if 'S' not in estimates:
            warnings.warn(f"'S' not found in {filepath} - this is unusual!")
            S = None
        else:
            S = np.array(estimates['S'])
        
        # Ensure shape is (neurons, frames)
        # If shape[0] > shape[1], it's likely (frames, neurons) - transpose
        if C.shape[0] > C.shape[1]:
            print(f"  Transposing C from {C.shape} to {C.T.shape}")
            C = C.T
            if S is not None:
                print(f"  Transposing S from {S.shape} to {S.T.shape}")
                S = S.T
        
        result = {'C': C, 'S': S}
        
        # Load A (spatial components) - OPTIONAL but useful
        if 'A' in estimates:
            result['A'] = estimates['A']  # Keep as h5py dataset (can be sparse)
            # Note: Don't convert to array yet - may be huge
        else:
            result['A'] = None
        
        # NEW: Load quality component indices
        if load_quality_idx and 'idx_components' in estimates:
            idx = np.array(estimates['idx_components'])
            idx = idx.flatten().astype(int) - 1  # Convert MATLAB 1-indexed to Python 0-indexed
            result['idx_components'] = idx
            print(f"  ✓ Quality components: {len(idx)} / {C.shape[0]} neurons")
        else:
            result['idx_components'] = None
        
        # NEW: Load background components (optional)
        if 'b' in estimates:
            result['b'] = np.array(estimates['b'])
        else:
            result['b'] = None
        
        if 'f' in estimates:
            result['f'] = np.array(estimates['f'])
        else:
            result['f'] = None
        
        return result


def load_dlc_csv(filepath: str, bodypart: str = 'bodypart1') -> Dict[str, np.ndarray]:
    """
    Load DeepLabCut tracking CSV.
    
    Args:
        filepath: Path to DLC CSV file
        bodypart: Name of bodypart to extract
        
    Returns:
        dict with keys:
            'x': X coordinates in pixels
            'y': Y coordinates in pixels  
            'likelihood': DLC confidence scores
            'n_frames': Number of frames
            
    Note:
        - NO filtering or interpolation - raw data only
        - Positions are in PIXELS (not cm)
        - Skips first row (which is usually a duplicate header)
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"DLC CSV file not found: {filepath}")
    
    # Read DLC CSV with 3-row header
    df = pd.read_csv(filepath, header=[0, 1, 2])
    
    # Get scorer name (first non-empty entry in level 0, usually row 1)
    scorer = df.columns.get_level_values(0)[1]
    
    # Extract bodypart data
    try:
        x = df[(scorer, bodypart, 'x')].values[1:].astype(float)  # Skip first row
        y = df[(scorer, bodypart, 'y')].values[1:].astype(float)
        likelihood = df[(scorer, bodypart, 'likelihood')].values[1:].astype(float)
    except KeyError:
        # Bodypart not found - list available options
        available = df.columns.get_level_values(1).unique().tolist()
        raise ValueError(
            f"Bodypart '{bodypart}' not found.\n"
            f"Available bodyparts: {available}"
        )
    
    return {
        'x': x,
        'y': y,
        'likelihood': likelihood,
        'n_frames': len(x)
    }


class SessionLoader:
    """
    Load data for a single session (one date/drug condition).
    
    A session contains two trials:
    - Trial 1: Familiar context (novelty arm blocked)
    - Trial 2: Novelty context (novelty arm open)
    
    File structure per session:
        data/raw/{date}_{drug}/
        ├── {date}_trial1_DLC.csv
        ├── {date}_trial2_DLC.csv
        ├── YYYY-MM-DD_cnmf.hdf5       # Trial 1
        └── YYYY-MM-DD_cnmf(1).hdf5    # Trial 2
    
    Example:
        >>> loader = SessionLoader('0703', 'Peptide', base_path='./data/raw')
        >>> data = loader.load_both_trials()
        >>> neural_fam, behavior_fam = data['trial1']
    """
    
    def __init__(self, date: str, drug: str, base_path: str):
        """
        Initialize session data loader.
        
        Args:
            date: Date string (e.g., '0703' for July 3)
            drug: Drug condition (e.g., 'Peptide', 'TW1', 'Saline')
            base_path: Path to data/raw directory
        """
        self.date = date
        self.drug = drug
        self.session_name = f"{date}_{drug}"
        self.base_path = Path(base_path)
        self.session_dir = self.base_path / self.session_name
        
        if not self.session_dir.exists():
            raise FileNotFoundError(
                f"Session directory not found: {self.session_dir}\n"
                f"Expected structure: {self.base_path}/{self.session_name}/"
            )
    
    def _find_hdf5_file(self, trial_num: int) -> Path:
        """
        Find HDF5 file for a trial.
        
        Args:
            trial_num: 1 or 2
            
        Returns:
            Path to HDF5 file
            
        Note:
            Trial 1: *_cnmf.hdf5 (without (1))
            Trial 2: *_cnmf(1).hdf5 (with (1))
        """
        if trial_num == 1:
            # Trial 1: Look for *_cnmf.hdf5 (without (1))
            pattern = "*_cnmf.hdf5"
            files = [f for f in self.session_dir.glob(pattern) if '(1)' not in f.name]
        else:
            # Trial 2: Look for *_cnmf(1).hdf5 (with (1))
            pattern = "*_cnmf(1).hdf5"
            files = list(self.session_dir.glob(pattern))
        
        if not files:
            raise FileNotFoundError(
                f"No HDF5 file found for trial {trial_num} in {self.session_dir}\n"
                f"Expected pattern: {pattern}"
            )
        
        if len(files) > 1:
            print(f"⚠️  Multiple files found for trial {trial_num}: {[f.name for f in files]}")
            print(f"   Using: {files[0].name}")
        
        return files[0]
    
    def _find_dlc_file(self, trial_num: int) -> Path:
        """
        Find DLC CSV file for a trial.
        
        Args:
            trial_num: 1 or 2
            
        Returns:
            Path to DLC CSV file
            
        Note:
            Expected format: {date}_trial{1/2}_DLC.csv
            Example: 0703_trial1_DLC.csv
        """
        filename = f"{self.date}_trial{trial_num}_DLC.csv"
        filepath = self.session_dir / filename
        
        if not filepath.exists():
            raise FileNotFoundError(
                f"DLC file not found: {filepath}\n"
                f"Expected: {filename} in {self.session_dir}"
            )
        
        return filepath
    
    def load_trial(self, trial_num: int, bodypart: str = 'bodypart1', 
                   load_quality_idx: bool = True) -> Tuple[Dict, Dict, Path]:
        """
        Load neural and behavioral data for one trial.
        
        Args:
            trial_num: 1 (familiar) or 2 (novelty)
            bodypart: DLC bodypart name (default: 'bodypart1')
            load_quality_idx: Load quality component indices (NEW!)
            
        Returns:
            neural: dict with 'C', 'S', 'A', 'idx_components', etc.
            behavior: dict with 'x', 'y', 'likelihood', 'n_frames'
            cnmf_filepath: Path to CNMF file (NEW! - for s_processing)
        """
        context = "FAMILIAR" if trial_num == 1 else "NOVELTY"
        
        print(f"\n{'='*80}")
        print(f"Loading {self.session_name} - Trial {trial_num} ({context})")
        print(f"{'='*80}")
        
        # Find files
        hdf5_file = self._find_hdf5_file(trial_num)
        dlc_file = self._find_dlc_file(trial_num)
        
        print(f"HDF5: {hdf5_file.name}")
        print(f"DLC:  {dlc_file.name}")
        
        # Load data
        neural = load_cnmf_hdf5(str(hdf5_file), load_quality_idx=load_quality_idx)
        behavior = load_dlc_csv(str(dlc_file), bodypart=bodypart)
        
        # Report
        n_neurons, n_frames = neural['C'].shape
        print(f"\nNeural data:")
        print(f"  C shape: {neural['C'].shape} (neurons × frames)")
        print(f"  Neurons: {n_neurons:,}")
        print(f"  Frames: {n_frames:,}")
        print(f"  Duration: {n_frames / 20:.1f} sec = {n_frames / 20 / 60:.1f} min")
        
        if neural['S'] is not None:
            print(f"  S shape: {neural['S'].shape} (neurons × frames)")
            sparsity = (neural['S'] == 0).mean() * 100
            print(f"  S sparsity: {sparsity:.1f}% zeros")
            print(f"  ✓ S available - use for place field analysis!")
        else:
            print(f"  ⚠️  S not available - will use C instead")
        
        print(f"\nBehavioral data:")
        print(f"  Frames: {behavior['n_frames']:,}")
        print(f"  Duration: {behavior['n_frames'] / 20:.1f} sec = {behavior['n_frames'] / 20 / 60:.1f} min")
        print(f"  Likelihood: mean={behavior['likelihood'].mean():.3f}, "
              f"min={behavior['likelihood'].min():.3f}, "
              f"max={behavior['likelihood'].max():.3f}")
        
        # NEW: Validate data synchronization
        if n_frames != behavior['n_frames']:
            diff = abs(n_frames - behavior['n_frames'])
            print(f"\n⚠️  WARNING: Frame count mismatch!")
            print(f"   Neural frames: {n_frames}")
            print(f"   Behavior frames: {behavior['n_frames']}")
            print(f"   Difference: {diff} frames")
            print(f"   → Will synchronize to minimum in processing")
        
        return neural, behavior, hdf5_file
    
    def load_both_trials(self, bodypart: str = 'bodypart1', 
                        load_quality_idx: bool = True) -> Dict:
        """
        Load both trials for this session.
        
        Args:
            bodypart: DLC bodypart name (default: 'bodypart1')
            load_quality_idx: Load quality component indices
            
        Returns:
            dict with keys:
                'trial1': (neural, behavior, cnmf_file)
                'trial2': (neural, behavior, cnmf_file)
        """
        trial1_data = self.load_trial(1, bodypart, load_quality_idx)
        trial2_data = self.load_trial(2, bodypart, load_quality_idx)
        
        print(f"\n{'='*80}")
        print(f"✓ Loaded both trials for {self.session_name}")
        print(f"{'='*80}\n")
        
        return {
            'trial1': trial1_data,
            'trial2': trial2_data
        }


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def load_session(session_name: str, base_path: str = './data/raw', 
                bodypart: str = 'bodypart1', load_quality_idx: bool = True) -> Dict:
    """
    Convenience function to load a session.
    
    Args:
        session_name: Session name (e.g., '0703_Peptide')
        base_path: Path to data/raw directory
        bodypart: DLC bodypart name
        load_quality_idx: Load quality component indices (NEW!)
        
    Returns:
        dict with 'trial1' and 'trial2' data
        
    Example:
        >>> data = load_session('0703_Peptide')
        >>> neural, behavior, cnmf_file = data['trial1']
    """
    date, drug = session_name.split('_')
    loader = SessionLoader(date, drug, base_path)
    return loader.load_both_trials(bodypart, load_quality_idx)


def verify_data_files(base_path: str = './data/raw'):
    """
    Verify all session data files are present.
    
    Args:
        base_path: Path to data/raw directory
    """
    base_path = Path(base_path)
    
    print("="*80)
    print("VERIFYING DATA FILES")
    print("="*80)
    
    sessions = ['0703_Peptide', '0711_TW1', '0714_Saline', '0825_Saline']
    
    all_good = True
    
    for session_name in sessions:
        print(f"\n{session_name}:")
        session_dir = base_path / session_name
        
        if not session_dir.exists():
            print(f"  ❌ Directory not found: {session_dir}")
            all_good = False
            continue
        
        # Check files
        date = session_name.split('_')[0]
        required_files = [
            f"{date}_trial1_DLC.csv",
            f"{date}_trial2_DLC.csv",
        ]
        
        for filename in required_files:
            filepath = session_dir / filename
            if filepath.exists():
                size_mb = filepath.stat().st_size / 1024 / 1024
                print(f"  ✓ {filename} ({size_mb:.1f} MB)")
            else:
                print(f"  ❌ {filename} NOT FOUND")
                all_good = False
        
        # Check HDF5 files
        hdf5_files = list(session_dir.glob("*.hdf5"))
        if len(hdf5_files) == 2:
            for hdf5_file in hdf5_files:
                size_mb = hdf5_file.stat().st_size / 1024 / 1024
                print(f"  ✓ {hdf5_file.name} ({size_mb:.1f} MB)")
        else:
            print(f"  ❌ Expected 2 HDF5 files, found {len(hdf5_files)}")
            all_good = False
    
    print("\n" + "="*80)
    if all_good:
        print("✅ ALL FILES VERIFIED")
    else:
        print("❌ SOME FILES MISSING - Check errors above")
    print("="*80)
    
    return all_good


# ============================================================================
# MAIN (for testing)
# ============================================================================

if __name__ == "__main__":
    print("Testing enhanced data loader...\n")
    
    # Verify files first
    verify_data_files()
    
    # Try loading one session
    print("\n" + "="*80)
    print("Testing load_session()...")
    print("="*80)
    
    try:
        data = load_session('0703_Peptide')
        neural, behavior, cnmf_file = data['trial1']
        
        print("\n✓ Successfully loaded 0703_Peptide!")
        print(f"  Quality components available: {neural['idx_components'] is not None}")
        print(f"  CNMF file: {cnmf_file}")
    except Exception as e:
        print(f"\n❌ Error loading session: {e}")
