#!/usr/bin/env python3
"""
FLAC Analyzer for Hard Techno / Shranz
Specialized for artists like Vendex, Klangkustler, Kobosil, Klofama, 9999999999

Automatically detects:
- Intro, buildups, drops, breakdowns
- Hot cue positions
- Loop suggestions
- 32-bar cycle markers
"""

import librosa
import numpy as np
import soundfile as sf
from pathlib import Path
from typing import List, Dict, Tuple
import json

try:
    from logger import logger
    USE_COLORS = True
except ImportError:
    USE_COLORS = False
    class DummyLogger:
        def __getattr__(self, name):
            return lambda *args, **kwargs: print(*args) if args else None
    logger = DummyLogger()


class HardTechnoAnalyzer:
    """
    Analyzer specialized in Hard Techno / Shranz structure
    
    Musical characteristics:
    - BPM: 140-155 (typically ~150)
    - 4/4 time signature
    - 32-bar phrases
    - Heavy kick on every beat
    - Minimal but intense
    - Clear buildups with rising tension
    - Powerful drops with energy spikes
    """
    
    def __init__(self, file_path: str, output_dir=None):
        self.file_path = Path(file_path)
        
        # Output directory setup
        if output_dir is None:
            # Use 'analyzed_tracks' folder in project root
            project_root = Path(__file__).parent
            self.output_dir = project_root / "analyzed_tracks"
        else:
            self.output_dir = Path(output_dir)
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(exist_ok=True)
        
        self.y = None
        self.sr = None
        self.tempo = None
        self.beats = None
        self.bars = None
        self.onset_env = None
        self.hot_cues = []
        self.loops = []
        self.markers = {}
        
    def load_audio(self):
        """Load FLAC file"""
        logger.info(f"Cargando: {self.file_path.name}")
        self.y, self.sr = librosa.load(str(self.file_path), sr=44100, mono=True)
        duration = librosa.get_duration(y=self.y, sr=self.sr)
        logger.result("Duracion", f"{duration:.2f}s ({duration/60:.2f} min)")
        logger.success("Audio cargado")
        
    def analyze_tempo_and_beats(self):
        """Detect BPM and beat positions"""
        logger.progress_stage("DETECTANDO TEMPO Y BEATS")
        
        # Onset detection with emphasis on percussive content
        self.onset_env = librosa.onset.onset_strength(
            y=self.y, 
            sr=self.sr,
            aggregate=np.median,
            fmax=8000,
            n_mels=256
        )
        
        # Tempo detection
        tempo, self.beats = librosa.beat.beat_track(
            onset_envelope=self.onset_env,
            sr=self.sr,
            start_bpm=150,  # Hard techno típico
            tightness=100
        )
        
        self.tempo = float(tempo)
        
        try:
            from colorama import Fore
            logger.result("BPM", f"{self.tempo:.1f}", Fore.YELLOW)
            logger.result("Beats", f"{len(self.beats)} encontrados", Fore.WHITE)
        except:
            logger.result("BPM", f"{self.tempo:.1f}")
            logger.result("Beats", f"{len(self.beats)} encontrados")
        
        # Calculate bar positions (4 beats per bar in 4/4)
        self.bars = self.beats[::4]
        logger.result("Compases", f"{len(self.bars)} (4/4)")
        logger.success("Tempo y beats detectados")
        
    def analyze_energy_and_structure(self):
        """
        Ultra-fine analysis for SHRANZ/Hard Techno
        Detects harmonics, groove pockets, and hypnotic moments
        """
        logger.progress_stage("ANALISIS ULTRA-FINO (SHRANZ MODE)")
        logger.info("Separando frecuencias y analizando armonias...")
        
        hop = 256  # Smaller hop for finer resolution
        
        # === ENERGY ANALYSIS ===
        rms = librosa.feature.rms(y=self.y, frame_length=4096, hop_length=hop)[0]
        
        # === SPECTRAL FEATURES ===
        spectral_centroid = librosa.feature.spectral_centroid(y=self.y, sr=self.sr, hop_length=hop)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=self.y, sr=self.sr, hop_length=hop, roll_percent=0.85)[0]
        spectral_bandwidth = librosa.feature.spectral_bandwidth(y=self.y, sr=self.sr, hop_length=hop)[0]
        spectral_flatness = librosa.feature.spectral_flatness(y=self.y, hop_length=hop)[0]
        
        # === HARMONIC ANALYSIS (Critical for SHRANZ) ===
        # Separate harmonic and percussive components
        y_harmonic, y_percussive = librosa.effects.hpss(self.y, margin=3.0)
        
        # Chroma features for harmonic content
        chroma_cqt = librosa.feature.chroma_cqt(y=y_harmonic, sr=self.sr, hop_length=hop)
        chroma_energy = np.sum(chroma_cqt, axis=0)
        
        # Tonnetz (tonal centroid features) - detects harmonic tension/resolution
        tonnetz = librosa.feature.tonnetz(y=y_harmonic, sr=self.sr, hop_length=hop)
        harmonic_tension = np.std(tonnetz, axis=0)  # Higher = more tension
        
        # === TIMBRAL ANALYSIS ===
        mfcc = librosa.feature.mfcc(y=self.y, sr=self.sr, n_mfcc=20, hop_length=hop)
        mfcc_delta = librosa.feature.delta(mfcc)
        mfcc_delta2 = librosa.feature.delta(mfcc, order=2)
        
        # Spectral contrast (critical for detecting distortion)
        spectral_contrast = librosa.feature.spectral_contrast(y=self.y, sr=self.sr, hop_length=hop, n_bands=7)
        
        # === FREQUENCY BAND ANALYSIS (Ultra-precise for SHRANZ) ===
        S = np.abs(librosa.stft(self.y, n_fft=4096, hop_length=hop))
        freqs = librosa.fft_frequencies(sr=self.sr, n_fft=4096)
        
        # Sub-bass (SHRANZ fundamental): 20-60 Hz
        sub_bass_mask = (freqs >= 20) & (freqs < 60)
        sub_bass = np.mean(S[sub_bass_mask], axis=0)
        
        # Kick fundamental (distorted): 60-100 Hz
        kick_fundamental_mask = (freqs >= 60) & (freqs < 100)
        kick_fundamental = np.mean(S[kick_fundamental_mask], axis=0)
        
        # Kick harmonics: 100-150 Hz
        kick_harmonics_mask = (freqs >= 100) & (freqs < 150)
        kick_harmonics = np.mean(S[kick_harmonics_mask], axis=0)
        
        # Bass/distortion layer: 150-400 Hz
        bass_distortion_mask = (freqs >= 150) & (freqs < 400)
        bass_distortion = np.mean(S[bass_distortion_mask], axis=0)
        
        # Mids (vocals/synths): 400-3000 Hz
        mids_mask = (freqs >= 400) & (freqs < 3000)
        mids_energy = np.mean(S[mids_mask], axis=0)
        
        # High mids: 3000-8000 Hz
        highmids_mask = (freqs >= 3000) & (freqs < 8000)
        highmids_energy = np.mean(S[highmids_mask], axis=0)
        
        # Highs (hi-hats): 8000-16000 Hz
        highs_mask = (freqs >= 8000) & (freqs < 16000)
        highs_energy = np.mean(S[highs_mask], axis=0)
        
        # Air/presence: 16000+ Hz
        air_mask = freqs >= 16000
        air_energy = np.mean(S[air_mask], axis=0)
        
        # === SHRANZ-SPECIFIC FEATURES ===
        # Kick distortion indicator (high harmonics relative to fundamental)
        kick_distortion = kick_harmonics / (kick_fundamental + 1e-10)
        
        # Groove pocket detection (temporal regularity)
        tempogram = librosa.feature.tempogram(y=self.y, sr=self.sr, hop_length=hop)
        groove_strength = np.max(tempogram, axis=0)
        
        # Hypnotic quality (repetitive patterns)
        autocorr = librosa.autocorrelate(rms, max_size=200)
        hypnotic_score = np.max(autocorr[1:]) / (autocorr[0] + 1e-10)
        
        # === VOCAL/HARMONIC DETECTION ===
        vocal_indicator = mids_energy * np.mean(spectral_contrast[2:5], axis=0)
        
        # === STRUCTURAL NOVELTY ===
        novelty = librosa.onset.onset_strength(y=self.y, sr=self.sr, hop_length=hop, aggregate=np.median)
        
        # Combine percussive with kick for better drop detection
        kick_total = kick_fundamental + kick_harmonics + sub_bass
        
        times = librosa.frames_to_time(np.arange(len(rms)), sr=self.sr, hop_length=hop)
        
        logger.result("Resolucion", f"{len(times)} frames (~{hop/self.sr*1000:.1f}ms por frame)")
        logger.result("Precision temporal", f"~{hop/self.sr*1000:.1f}ms por medicion")
        logger.success("Analisis de frecuencias completado")
        
        return {
            'rms': librosa.util.normalize(rms),
            'sub_bass': librosa.util.normalize(sub_bass),
            'kick_fundamental': librosa.util.normalize(kick_fundamental),
            'kick_harmonics': librosa.util.normalize(kick_harmonics),
            'kick_total': librosa.util.normalize(kick_total),
            'kick_distortion': librosa.util.normalize(kick_distortion),
            'bass_distortion': librosa.util.normalize(bass_distortion),
            'mids_energy': librosa.util.normalize(mids_energy),
            'highmids_energy': librosa.util.normalize(highmids_energy),
            'highs_energy': librosa.util.normalize(highs_energy),
            'air_energy': librosa.util.normalize(air_energy),
            'vocal_indicator': librosa.util.normalize(vocal_indicator),
            'chroma_energy': librosa.util.normalize(chroma_energy),
            'chroma_cqt': chroma_cqt,
            'harmonic_tension': librosa.util.normalize(harmonic_tension),
            'spectral_centroid': librosa.util.normalize(spectral_centroid),
            'spectral_rolloff': librosa.util.normalize(spectral_rolloff),
            'spectral_flatness': librosa.util.normalize(spectral_flatness),
            'groove_strength': librosa.util.normalize(groove_strength),
            'hypnotic_score': hypnotic_score,
            'novelty': librosa.util.normalize(novelty),
            'mfcc': mfcc,
            'spectral_contrast': spectral_contrast,
            'y_harmonic': y_harmonic,
            'y_percussive': y_percussive,
            'times': times
        }
    
    def detect_intro(self, energy_data: Dict) -> Dict:
        """
        Ultra-precise intro detection for SHRANZ
        """
        logger.progress_stage("DETECTANDO INTRO")
        
        rms = energy_data['rms']
        kick_total = energy_data['kick_total']
        sub_bass = energy_data['sub_bass']
        groove = energy_data['groove_strength']
        novelty = energy_data['novelty']
        times = energy_data['times']
        
        # Check if track starts with full energy (no intro)
        start_window = min(int(4 * self.sr / 256), len(rms))  # 4 seconds
        start_energy = np.mean(rms[:start_window])
        start_kick = np.mean(kick_total[:start_window])
        start_groove = np.mean(groove[:start_window])
        
        if start_energy > 0.70 and start_kick > 0.65 and start_groove > 0.60:
            logger.success("SHRANZ puro: empieza a tope (sin intro)")
            logger.confidence_bar(0.95, "Confianza")
            return {'time': 0.0, 'confidence': 0.95, 'type': 'no_intro'}
        
        # Find first major structural change
        window = int(2 * self.sr / 256)  # 2 second window
        intro_candidates = []
        
        max_search = min(len(rms) // 3, len(rms) - window * 2)
        
        for i in range(window, max_search, window // 4):
            before_energy = np.mean(rms[max(0, i - window):i])
            after_energy = np.mean(rms[i:i + window])
            
            before_kick = np.mean(kick_total[max(0, i - window):i])
            after_kick = np.mean(kick_total[i:i + window])
            
            before_bass = np.mean(sub_bass[max(0, i - window):i])
            after_bass = np.mean(sub_bass[i:i + window])
            
            after_groove = np.mean(groove[i:i + window])
            novelty_peak = np.max(novelty[max(0, i - 10):i + 10])
            
            # Calculate jumps
            energy_jump = after_energy - before_energy
            kick_jump = after_kick - before_kick
            bass_jump = after_bass - before_bass
            
            # SHRANZ intro end: massive kick + sub-bass surge + groove lock
            is_major_transition = (
                energy_jump > 0.30 and
                after_kick > 0.60 and
                kick_jump > 0.25 and
                after_bass > 0.45 and
                after_groove > 0.55 and
                novelty_peak > 0.50
            )
            
            intro_time = times[i]
            
            # Reasonable intro length (4-60 seconds)
            if is_major_transition and 4 < intro_time < 60:
                transition_strength = energy_jump + kick_jump + bass_jump
                confidence = min(0.95, transition_strength * 1.5 + 0.40)
                confidence = max(0.60, confidence)
                
                intro_candidates.append({
                    'time': intro_time,
                    'confidence': confidence,
                    'strength': transition_strength
                })
        
        if intro_candidates:
            best_intro = max(intro_candidates, key=lambda x: x['strength'])
            logger.success(f"Intro detectado: 0s -> {best_intro['time']:.1f}s")
            logger.confidence_bar(best_intro['confidence'], "Confianza")
            return {
                'time': best_intro['time'],
                'confidence': best_intro['confidence'],
                'type': 'intro_detected'
            }
        
        logger.warning("Sin intro claro (empieza rapido)")
        logger.confidence_bar(0.70, "Confianza")
        return {'time': 0.0, 'confidence': 0.70, 'type': 'short_intro'}
    
    def detect_drops(self, energy_data: Dict) -> List[Dict]:
        """
        Ultra-fine drop detection for SHRANZ with confidence scoring
        """
        logger.progress_stage("DETECTANDO DROPS")
        
        from scipy.signal import find_peaks
        
        rms = energy_data['rms']
        kick_total = energy_data['kick_total']
        kick_fund = energy_data['kick_fundamental']
        kick_dist = energy_data['kick_distortion']
        sub_bass = energy_data['sub_bass']
        bass_dist = energy_data['bass_distortion']
        groove = energy_data['groove_strength']
        harmonic_tension = energy_data['harmonic_tension']
        novelty = energy_data['novelty']
        times = energy_data['times']
        
        # === SHRANZ DROP SIGNATURE ===
        # Massive kick + sub-bass surge + distortion spike + groove lock
        
        # Energy surge
        energy_diff = np.diff(rms, prepend=rms[0])
        
        # Kick surge (most important for SHRANZ)
        kick_diff = np.diff(kick_total, prepend=kick_total[0])
        
        # Sub-bass surge
        bass_diff = np.diff(sub_bass, prepend=sub_bass[0])
        
        # Distortion spike
        dist_diff = np.diff(kick_dist, prepend=kick_dist[0])
        
        # Combined SHRANZ drop metric
        drop_metric = (
            kick_diff * 0.45 +           # Kick is king in SHRANZ
            energy_diff * 0.25 +          
            bass_diff * 0.20 +
            (novelty / np.max(novelty)) * 0.10
        )
        
        # Find significant peaks
        min_drop_distance = int(self.sr * 10 / 256)  # Min 10 seconds between drops
        
        peaks, properties = find_peaks(
            drop_metric,
            prominence=0.025,
            distance=min_drop_distance,
            height=0.012
        )
        
        drops = []
        for peak in peaks:
            if peak >= len(times):
                continue
                
            drop_time = times[peak]
            
            # Analyze drop window
            window = int(2 * self.sr / 256)  # 2 second window
            start_idx = max(0, peak - window)
            end_idx = min(len(rms), peak + window)
            
            # Before/after analysis
            before_energy = np.mean(rms[start_idx:peak])
            after_energy = np.mean(rms[peak:end_idx])
            
            before_kick = np.mean(kick_total[start_idx:peak])
            after_kick = np.mean(kick_total[peak:end_idx])
            
            before_bass = np.mean(sub_bass[start_idx:peak])
            after_bass = np.mean(sub_bass[peak:end_idx])
            
            after_groove = np.mean(groove[peak:end_idx])
            after_distortion = np.mean(kick_dist[peak:end_idx])
            harmonic_change = np.mean(harmonic_tension[peak:end_idx])
            
            # Calculate jumps
            energy_jump = after_energy - before_energy
            kick_jump = after_kick - before_kick
            bass_jump = after_bass - before_bass
            
            # === SHRANZ DROP CRITERIA ===
            is_real_drop = (
                energy_jump > 0.12 and
                after_kick > 0.50 and
                kick_jump > 0.15 and
                after_bass > 0.40 and
                after_groove > 0.50
            )
            
            if is_real_drop:
                # Snap to nearest bar
                drop_bar = self._time_to_nearest_bar(drop_time)
                drop_time_snapped = librosa.frames_to_time(self.beats[drop_bar], sr=self.sr)
                
                # === CALCULATE CONFIDENCE SCORE ===
                # Based on: energy, kick strength, bass, distortion, groove
                impact_score = (
                    after_energy * 0.25 +
                    after_kick * 0.35 +
                    after_bass * 0.20 +
                    after_groove * 0.15 +
                    after_distortion * 0.05
                )
                
                confidence = min(0.98, impact_score + 0.30)
                confidence = max(0.55, confidence)
                
                # === CLASSIFY DROP TYPE ===
                total_power = after_energy + after_kick + after_bass
                
                if total_power > 2.3 and after_kick > 0.75:
                    drop_type = 'hard_drop'  # Pure SHRANZ beast
                    drop_name = 'Hard Drop'
                elif total_power > 2.0 and after_kick > 0.65:
                    drop_type = 'main_drop'
                    drop_name = 'Main Drop'
                elif total_power > 1.7:
                    drop_type = 'energy_drop'
                    drop_name = 'Energy Drop'
                else:
                    drop_type = 'groove_drop'
                    drop_name = 'Groove Drop'
                
                drops.append({
                    'time': drop_time_snapped,
                    'bar': drop_bar,
                    'energy': float(after_energy),
                    'kick_strength': float(after_kick),
                    'bass_power': float(after_bass),
                    'distortion': float(after_distortion),
                    'groove': float(after_groove),
                    'type': drop_type,
                    'name': drop_name,
                    'confidence': float(confidence),
                    'impact': float(impact_score)
                })
        
        # Remove duplicates (drops too close)
        filtered_drops = []
        for drop in sorted(drops, key=lambda x: x['time']):
            if not filtered_drops or drop['time'] - filtered_drops[-1]['time'] > 8:
                filtered_drops.append(drop)
        
        # Sort by impact (best drops first)
        filtered_drops.sort(key=lambda x: x['impact'], reverse=True)
        
        logger.detection(len(filtered_drops), "drops", logger.Fore.GREEN if hasattr(logger, 'Fore') else None)
        logger.info("Top drops por impacto:")
        for i, drop in enumerate(filtered_drops[:6], 1):
            logger.hot_cue_summary(i, drop['time'], drop['name'], 'drop', drop['confidence'])
            logger.result(f"    -> Kick power", f"{drop['kick_strength']:.2f}")
        
        return filtered_drops
    
    def detect_buildups(self, energy_data: Dict, drops: List[Dict]) -> List[Dict]:
        """
        Ultra-fine buildup detection before drops
        """
        print("Detectando buildups (analisis fino)...")
        
        buildups = []
        highs = energy_data['highs_energy']
        spectral_rolloff = energy_data['spectral_rolloff']
        rms = energy_data['rms']
        times = energy_data['times']
        
        for drop in drops[:5]:  # Check top 5 drops
            drop_time = drop['time']
            drop_idx = np.argmin(np.abs(times - drop_time))
            
            # Search 8-24 seconds before drop (updated for new hop=256)
            search_duration = 24
            start_idx = max(0, drop_idx - int(search_duration * self.sr / 256))
            
            if drop_idx - start_idx < 150:  # Minimum window size
                continue
            
            # Analyze trends in buildup window
            highs_section = highs[start_idx:drop_idx]
            rolloff_section = spectral_rolloff[start_idx:drop_idx]
            energy_section = rms[start_idx:drop_idx]
            
            # Check for rising trends
            x = np.arange(len(highs_section))
            highs_slope = np.polyfit(x, highs_section, 1)[0] if len(x) > 1 else 0
            rolloff_slope = np.polyfit(x, rolloff_section, 1)[0] if len(x) > 1 else 0
            energy_slope = np.polyfit(x, energy_section, 1)[0] if len(x) > 1 else 0
            
            # Buildup = rising highs + rising energy + increasing brightness
            if highs_slope > 0.0003 and energy_slope > 0.0005:  # Lower thresholds for finer detection
                # Find actual buildup start (where trends start)
                for i in range(len(highs_section) - 80, 0, -15):
                    if highs_section[i] < 0.3:
                        buildup_start_idx = start_idx + i
                        break
                else:
                    buildup_start_idx = start_idx
                
                buildup_time = times[buildup_start_idx]
                buildup_bar = self._time_to_nearest_bar(buildup_time)
                buildup_time_snapped = librosa.frames_to_time(self.beats[buildup_bar], sr=self.sr)
                
                # Avoid duplicates
                if not any(abs(b['time'] - buildup_time_snapped) < 8 for b in buildups):
                    buildups.append({
                        'time': buildup_time_snapped,
                        'bar': buildup_bar,
                        'drop_time': drop_time,
                        'intensity': float(highs_slope * 1000)
                    })
        
        print(f"   {len(buildups)} buildups detectados")
        return buildups
    
    def detect_breakdowns(self, energy_data: Dict) -> List[Dict]:
        """
        Detect breakdown sections with ultra-fine precision
        """
        print("Detectando breakdowns (analisis fino)...")
        
        breakdowns = []
        rms = energy_data['rms']
        kick_total = energy_data['kick_total']
        vocal_indicator = energy_data['vocal_indicator']
        chroma = energy_data['chroma_energy']
        times = energy_data['times']
        
        window_size = int(4 * self.sr / 256)  # 4 second window (updated for new hop)
        
        for i in range(0, len(rms) - window_size, window_size // 3):
            window_rms = np.mean(rms[i:i+window_size])
            window_kick = np.mean(kick_total[i:i+window_size])
            window_vocal = np.mean(vocal_indicator[i:i+window_size])
            window_chroma = np.mean(chroma[i:i+window_size])
            
            # Breakdown: reduced energy + reduced kick BUT may have vocals/harmonics
            is_breakdown = (window_rms < 0.5 and 
                           window_kick < 0.4 and
                           (window_vocal > 0.3 or window_chroma > 0.4))
            
            if is_breakdown:
                breakdown_time = times[i]
                duration = times[-1]
                
                # Must be in middle section
                if 20 < breakdown_time < duration - 20:
                    breakdown_bar = self._time_to_nearest_bar(breakdown_time)
                    breakdown_time_snapped = librosa.frames_to_time(self.beats[breakdown_bar], sr=self.sr)
                    
                    # Avoid duplicates
                    if not any(abs(b['time'] - breakdown_time_snapped) < 12 for b in breakdowns):
                        bd_type = 'vocal_breakdown' if window_vocal > 0.5 else 'atmospheric_breakdown'
                        
                        breakdowns.append({
                            'time': breakdown_time_snapped,
                            'bar': breakdown_bar,
                            'energy': float(window_rms),
                            'has_vocals': window_vocal > 0.5,
                            'type': bd_type
                        })
        
        print(f"   {len(breakdowns)} breakdowns detectados")
        for bd in breakdowns[:3]:
            print(f"   - {bd['time']:.2f}s: {bd['type']}")
        
        return breakdowns
    
    def detect_vocal_sections(self, energy_data: Dict) -> List[Dict]:
        """
        Ultra-precise vocal detection with confidence scoring
        """
        logger.progress_stage("DETECTANDO VOCALES")
        
        vocal_indicator = energy_data['vocal_indicator']
        mids = energy_data['mids_energy']
        highmids = energy_data['highmids_energy']
        kick_total = energy_data['kick_total']
        sub_bass = energy_data['sub_bass']
        harmonic_tension = energy_data['harmonic_tension']
        chroma = energy_data['chroma_energy']
        spectral_contrast = energy_data['spectral_contrast']
        times = energy_data['times']
        
        vocal_sections = []
        window_size = int(2.5 * self.sr / 256)  # 2.5 second window for finer detection
        
        for i in range(0, len(vocal_indicator) - window_size, window_size // 4):
            window_vocal = np.mean(vocal_indicator[i:i+window_size])
            window_mids = np.mean(mids[i:i+window_size])
            window_highmids = np.mean(highmids[i:i+window_size])
            window_kick = np.mean(kick_total[i:i+window_size])
            window_bass = np.mean(sub_bass[i:i+window_size])
            window_chroma = np.mean(chroma[i:i+window_size])
            window_harmonic = np.mean(harmonic_tension[i:i+window_size])
            
            # Spectral contrast in vocal range (bands 2-4)
            window_contrast = np.mean(spectral_contrast[2:5, i:i+window_size])
            
            # === SHRANZ VOCAL PATTERNS ===
            
            # 1. Isolated/a cappella vocals (no kick/bass behind)
            isolated_vocal = (
                window_vocal > 0.35 and
                window_mids > 0.40 and
                window_kick < 0.35 and
                window_bass < 0.30 and
                window_contrast > 0.45
            )
            
            # 2. Vocal hook over kick (common in SHRANZ)
            vocal_with_kick = (
                window_vocal > 0.45 and
                window_mids > 0.48 and
                window_kick > 0.45 and
                window_chroma > 0.40
            )
            
            # 3. Atmospheric vocal (background, ethereal)
            atmospheric_vocal = (
                window_highmids > 0.50 and
                window_chroma > 0.50 and
                window_harmonic > 0.45 and
                window_kick < 0.50
            )
            
            if isolated_vocal or vocal_with_kick or atmospheric_vocal:
                vocal_time = times[i]
                duration = times[-1]
                
                # Must be after first 8 seconds, before last 8 seconds
                if 8 < vocal_time < duration - 8:
                    # Precise beat-level positioning
                    vocal_beat = self._time_to_nearest_beat(vocal_time)
                    vocal_time_precise = librosa.frames_to_time(self.beats[vocal_beat], sr=self.sr)
                    
                    # Avoid duplicates
                    if not any(abs(v['time'] - vocal_time_precise) < 5 for v in vocal_sections):
                        # === CALCULATE CONFIDENCE ===
                        vocal_clarity = (
                            window_vocal * 0.35 +
                            window_mids * 0.25 +
                            window_contrast * 0.25 +
                            window_chroma * 0.15
                        )
                        
                        confidence = min(0.92, vocal_clarity + 0.35)
                        confidence = max(0.55, confidence)
                        
                        # Classify vocal type
                        if isolated_vocal:
                            vocal_type = 'isolated'
                            vocal_name = 'Vocal Break'
                        elif vocal_with_kick:
                            vocal_type = 'with_kick'
                            vocal_name = 'Vocal Hook'
                        else:
                            vocal_type = 'atmospheric'
                            vocal_name = 'Atmos Vocal'
                        
                        vocal_sections.append({
                            'time': vocal_time_precise,
                            'beat': vocal_beat,
                            'strength': float(window_vocal),
                            'mids': float(window_mids),
                            'clarity': float(vocal_clarity),
                            'type': vocal_type,
                            'name': vocal_name,
                            'confidence': float(confidence)
                        })
        
        # Sort by confidence and take best candidates
        vocal_sections.sort(key=lambda x: x['confidence'], reverse=True)
        
        logger.detection(len(vocal_sections), "vocales", logger.Fore.MAGENTA if hasattr(logger, 'Fore') else None)
        if vocal_sections:
            logger.info("Top vocales por confianza:")
            for i, v in enumerate(vocal_sections[:5], 1):
                logger.hot_cue_summary(i, v['time'], v['name'], 'vocal', v['confidence'])
                logger.result(f"    -> Tipo", v['type'])
        
        return vocal_sections
    
    def generate_hot_cues(self, intro_data: Dict, drops: List[Dict], 
                          buildups: List[Dict], breakdowns: List[Dict], vocal_sections: List[Dict]):
        """
        Generate ultra-precise hot cues with confidence scores
        """
        logger.progress_stage("GENERANDO HOT CUES")
        logger.info("Priorizando por confianza y relevancia...")
        
        hot_cues = []
        
        # Hot Cue 1: First Beat
        hot_cues.append({
            'number': 1,
            'name': 'First Beat',
            'time': 0.0,
            'bar': 0,
            'color': 'red',
            'type': 'intro',
            'confidence': 1.0,
            'description': 'Primer beat - inicio absoluto del track'
        })
        
        # Hot Cue 2: Intro end (only if real intro exists)
        intro_time = intro_data['time']
        intro_confidence = intro_data['confidence']
        
        if intro_time > 0 and intro_time < 60:
            hot_cues.append({
                'number': 2,
                'name': 'Intro End',
                'time': intro_time,
                'bar': self._time_to_nearest_bar(intro_time),
                'color': 'yellow',
                'type': 'intro_end',
                'confidence': intro_confidence,
                'description': 'Fin intro - el track despega aqui'
            })
        
        cue_num = len(hot_cues) + 1
        
        # === PRIORITY SYSTEM ===
        # Combine all elements with their confidence scores
        all_elements = []
        
        # Add drops (highest priority)
        for drop in drops[:5]:
            all_elements.append({
                'priority': 1,
                'confidence': drop['confidence'],
                'element': drop,
                'cue_type': 'drop'
            })
        
        # Add vocals (high priority)
        for vocal in vocal_sections[:5]:
            all_elements.append({
                'priority': 2,
                'confidence': vocal['confidence'],
                'element': vocal,
                'cue_type': 'vocal'
            })
        
        # Add breakdowns (lower priority)
        for bd in breakdowns[:2]:
            bd_confidence = 0.75  # Default confidence
            all_elements.append({
                'priority': 3,
                'confidence': bd_confidence,
                'element': bd,
                'cue_type': 'breakdown'
            })
        
        # Sort by priority, then confidence
        all_elements.sort(key=lambda x: (x['priority'], -x['confidence']))
        
        # Generate hot cues from best elements (max 6 additional cues)
        max_cues = 6
        cues_added = 0
        
        for elem_data in all_elements:
            if cues_added >= max_cues:
                break
                
            elem = elem_data['element']
            elem_type = elem_data['cue_type']
            confidence = elem_data['confidence']
            
            if elem_type == 'drop':
                # Use pre-classified drop name
                drop_name = elem['name']
                drop_type = elem['type']
                
                # Generate description
                if drop_type == 'hard_drop':
                    description = f"SHRANZ beast - kick brutal {elem['kick_strength']:.1f} - MIX AQUI!"
                elif drop_type == 'main_drop':
                    description = f"Drop principal - energia perfecta para mix in"
                elif drop_type == 'energy_drop':
                    description = f"Drop energetico - transicion y builds"
                else:
                    description = f"Groove drop - suave pero efectivo"
                
                hot_cues.append({
                    'number': cue_num,
                    'name': drop_name,
                    'time': elem['time'],
                    'bar': elem['bar'],
                    'color': 'green',
                    'type': 'drop',
                    'confidence': confidence,
                    'description': description
                })
                
            elif elem_type == 'vocal':
                vocal_name = elem['name']
                vocal_type = elem['type']
                
                if vocal_type == 'isolated':
                    description = f"Vocal a capella - PERFECTO para mix in/out"
                elif vocal_type == 'with_kick':
                    description = f"Vocal hook con kick - energia vocal"
                else:
                    description = f"Vocal atmosferico - textura y ambiente"
                
                hot_cues.append({
                    'number': cue_num,
                    'name': vocal_name,
                    'time': elem['time'],
                    'beat': elem.get('beat', elem.get('bar')),
                    'color': 'pink',
                    'type': 'vocal',
                    'confidence': confidence,
                    'description': description
                })
                
            elif elem_type == 'breakdown':
                if elem.get('has_vocals'):
                    bd_name = 'Vocal Breakdown'
                    description = 'Breakdown con vocales - PERFECTO para mix out'
                else:
                    bd_name = 'Atmospheric Break'
                    description = 'Breakdown atmosferico - espacio para transiciones'
                
                hot_cues.append({
                    'number': cue_num,
                    'name': bd_name,
                    'time': elem['time'],
                    'bar': elem['bar'],
                    'color': 'purple',
                    'type': 'breakdown',
                    'confidence': confidence,
                    'description': description
                })
            
            cue_num += 1
            cues_added += 1
        
        # Outro marker (always useful)
        total_bars = len(self.bars)
        if total_bars > 32:
            outro_bar = total_bars - 32
            outro_time = librosa.frames_to_time(self.beats[outro_bar * 4], sr=self.sr)
            hot_cues.append({
                'number': cue_num,
                'name': 'Outro Zone',
                'time': outro_time,
                'bar': outro_bar * 4,
                'color': 'orange',
                'type': 'outro',
                'confidence': 0.90,
                'description': 'Ultimos 32 bars - zona segura para mix out'
            })
        
        self.hot_cues = hot_cues
        
        # === SUMMARY ===
        print()
        logger.success(f"Hot cues generados: {len(hot_cues)} cues ultra-precisos")
        logger.divider()
        
        for cue in hot_cues:
            logger.hot_cue_summary(cue['number'], cue['time'], cue['name'], cue['type'], cue['confidence'])
            logger.result(f"    -> Uso", cue['description'])
        
        logger.divider()
        
    def generate_loops(self, drops: List[Dict], breakdowns: List[Dict]):
        """
        Suggest loop points
        Typical loops: 16 or 32 beats (4 or 8 bars)
        """
        print("Generando sugerencias de loops...")
        
        loops = []
        
        # Loop 1: Main drop loop (32 beats)
        if drops:
            main_drop = drops[0]
            drop_bar = main_drop['bar']
            loop_length = 32  # beats
            loop_length_bars = 8
            
            loops.append({
                'name': 'Main Drop Loop',
                'start_time': main_drop['time'],
                'start_bar': drop_bar,
                'length_beats': loop_length,
                'length_bars': loop_length_bars,
                'end_time': librosa.frames_to_time(
                    self.beats[min(drop_bar + loop_length, len(self.beats)-1)], 
                    sr=self.sr
                ),
                'type': 'drop_loop'
            })
        
        # Loop 2: Breakdown loop
        if breakdowns:
            breakdown = breakdowns[0]
            bd_bar = breakdown['bar']
            loop_length = 16  # beats for breakdown
            loop_length_bars = 4
            
            loops.append({
                'name': 'Breakdown Loop',
                'start_time': breakdown['time'],
                'start_bar': bd_bar,
                'length_beats': loop_length,
                'length_bars': loop_length_bars,
                'end_time': librosa.frames_to_time(
                    self.beats[min(bd_bar + loop_length, len(self.beats)-1)], 
                    sr=self.sr
                ),
                'type': 'breakdown_loop'
            })
        
        # Loop 3: Second drop if exists
        if len(drops) > 1:
            second_drop = drops[1]
            drop_bar = second_drop['bar']
            loop_length = 32
            loop_length_bars = 8
            
            loops.append({
                'name': 'Second Drop Loop',
                'start_time': second_drop['time'],
                'start_bar': drop_bar,
                'length_beats': loop_length,
                'length_bars': loop_length_bars,
                'end_time': librosa.frames_to_time(
                    self.beats[min(drop_bar + loop_length, len(self.beats)-1)], 
                    sr=self.sr
                ),
                'type': 'drop_loop'
            })
        
        self.loops = loops
        print(f"   {len(loops)} loops sugeridos")
    
    def generate_32bar_markers(self):
        """
        Generate markers every 32 bars for reference
        32 bars = 128 beats in 4/4
        """
        print("Generando marcadores cada 32 compases...")
        
        markers = []
        beats_per_marker = 128  # 32 bars * 4 beats
        
        current_beat = 0
        marker_num = 1
        
        while current_beat < len(self.beats):
            time = librosa.frames_to_time(self.beats[current_beat], sr=self.sr)
            bar_num = current_beat // 4
            
            markers.append({
                'number': marker_num,
                'time': time,
                'beat': current_beat,
                'bar': bar_num,
                'name': f'32-Bar Marker {marker_num} (Bar {bar_num})'
            })
            
            current_beat += beats_per_marker
            marker_num += 1
        
        self.markers = markers
        print(f"   {len(markers)} marcadores generados")
    
    def _time_to_nearest_bar(self, time: float) -> int:
        """Convert time to nearest bar number"""
        beat_times = librosa.frames_to_time(self.beats, sr=self.sr)
        nearest_beat = np.argmin(np.abs(beat_times - time))
        return nearest_beat
    
    def _time_to_nearest_beat(self, time: float) -> int:
        """Convert time to nearest beat number (more precise than bar)"""
        beat_times = librosa.frames_to_time(self.beats, sr=self.sr)
        nearest_beat = np.argmin(np.abs(beat_times - time))
        return nearest_beat
    
    def export_results(self, output_format='json', export_rekordbox=True):
        """Export analysis results to organized output folder"""
        # Generate output filename based on original track name
        base_name = self.file_path.stem  # Filename without extension
        output_filename = f"{base_name}.analysis.{output_format}"
        output_path = self.output_dir / output_filename
        
        # Convert numpy types to native Python types for JSON serialization
        def convert_numpy_types(obj):
            if isinstance(obj, dict):
                return {k: convert_numpy_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            elif isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            return obj
        
        results = {
            'file': str(self.file_path),
            'file_name': self.file_path.name,
            'duration': float(librosa.get_duration(y=self.y, sr=self.sr)),
            'tempo': float(self.tempo),
            'total_beats': int(len(self.beats)),
            'total_bars': int(len(self.bars)),
            'hot_cues': convert_numpy_types(self.hot_cues),
            'loops': convert_numpy_types(self.loops),
            'markers_32bar': convert_numpy_types(self.markers)
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        logger.success(f"Resultados guardados en: {output_path.name}")
        logger.info(f"Carpeta: {self.output_dir}")
        
        # Export to Rekordbox XML if requested
        if export_rekordbox:
            try:
                from rekordbox_exporter import export_single_track
                rekordbox_path = export_single_track(str(output_path), output_dir=self.output_dir)
                logger.success(f"Rekordbox XML: {Path(rekordbox_path).name}")
            except Exception as e:
                logger.error(f"No se pudo exportar a Rekordbox XML: {e}")
        
        return str(output_path)
    
    def print_summary(self):
        """Print a nice summary of the analysis"""
        print("\n" + "="*70)
        print("RESUMEN DEL ANALISIS")
        print("="*70)
        
        duration = librosa.get_duration(y=self.y, sr=self.sr)
        print(f"\nTrack: {self.file_path.name}")
        print(f"Duracion: {duration:.2f}s ({duration/60:.2f} min)")
        print(f"BPM: {self.tempo:.1f}")
        print(f"Compases: {len(self.bars)}")
        
        print(f"\nHOT CUES ({len(self.hot_cues)}):")
        for cue in self.hot_cues:
            time_str = f"{int(cue['time']//60)}:{int(cue['time']%60):02d}"
            print(f"   {cue['number']}. [{cue['color']:8s}] {time_str} - {cue['name']}")
        
        print(f"\nLOOPS SUGERIDOS ({len(self.loops)}):")
        for loop in self.loops:
            start_str = f"{int(loop['start_time']//60)}:{int(loop['start_time']%60):02d}"
            end_str = f"{int(loop['end_time']//60)}:{int(loop['end_time']%60):02d}"
            print(f"   {loop['name']}: {start_str} - {end_str} ({loop['length_bars']} bars)")
        
        print(f"\nMARCADORES 32-BAR ({len(self.markers)}):")
        for marker in self.markers[:5]:  # Show first 5
            time_str = f"{int(marker['time']//60)}:{int(marker['time']%60):02d}"
            print(f"   {marker['number']}. {time_str} - Bar {marker['bar']}")
        if len(self.markers) > 5:
            print(f"   ... y {len(self.markers)-5} más")
        
        print("\n" + "="*70)
    
    def analyze(self):
        """Run complete ultra-precise analysis"""
        self.load_audio()
        self.analyze_tempo_and_beats()
        
        energy_data = self.analyze_energy_and_structure()
        
        intro_data = self.detect_intro(energy_data)
        drops = self.detect_drops(energy_data)
        buildups = self.detect_buildups(energy_data, drops)
        breakdowns = self.detect_breakdowns(energy_data)
        vocal_sections = self.detect_vocal_sections(energy_data)
        
        self.generate_hot_cues(intro_data, drops, buildups, breakdowns, vocal_sections)
        self.generate_loops(drops, breakdowns)
        self.generate_32bar_markers()
        
        self.print_summary()
        
        return self.export_results()


def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        print("🎛️  FLAC Analyzer - Hard Techno / Shranz Edition")
        print("=" * 70)
        print("\nUso:")
        print("  python flac_analyzer.py <archivo.flac>")
        print("  python flac_analyzer.py <directorio>  # Analiza todos los FLAC")
        print("\nEspecializado en:")
        print("  • Vendex, Klangkustler, Kobosil, Klofama, 9999999999")
        print("  • Hard Techno / Shranz")
        print("  • BPM típico: 140-155")
        print("\nDetecta:")
        print("  ✓ Hot cues automáticos")
        print("  ✓ Drops y buildups")
        print("  ✓ Intros y breakdowns")
        print("  ✓ Loops sugeridos")
        print("  ✓ Marcadores cada 32 compases")
        print()
        sys.exit(1)
    
    path = Path(sys.argv[1])
    
    if path.is_file() and path.suffix.lower() == '.flac':
        analyzer = HardTechnoAnalyzer(str(path))
        analyzer.analyze()
    
    elif path.is_dir():
        flac_files = list(path.glob('*.flac')) + list(path.glob('*.FLAC'))
        
        if not flac_files:
            print(f"❌ No se encontraron archivos FLAC en {path}")
            sys.exit(1)
        
        print(f"📁 Encontrados {len(flac_files)} archivos FLAC")
        print()
        
        for i, flac_file in enumerate(flac_files, 1):
            print(f"\n{'='*70}")
            print(f"Procesando {i}/{len(flac_files)}")
            print(f"{'='*70}")
            
            analyzer = HardTechnoAnalyzer(str(flac_file))
            analyzer.analyze()
    
    else:
        print(f"❌ Archivo o directorio no válido: {path}")
        sys.exit(1)


if __name__ == '__main__':
    main()

