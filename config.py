"""
Configuration file for Hard Techno Analyzer
Adjust these parameters to fine-tune the detection for your specific tracks
"""

# BPM Detection
BPM_START = 150  # Starting BPM for detection (typical hard techno)
BPM_MIN = 140    # Minimum expected BPM
BPM_MAX = 160    # Maximum expected BPM
BPM_TIGHTNESS = 100  # Beat tracking tightness (higher = stricter)

# Energy Detection
INTRO_ENERGY_THRESHOLD = 0.3  # Threshold for intro detection (0-1)
DROP_ENERGY_THRESHOLD = 0.7   # Threshold for main drop classification (0-1)
BREAKDOWN_ENERGY_THRESHOLD = 0.4  # Max energy for breakdown sections (0-1)

# Structural Parameters
BEATS_PER_BAR = 4  # 4/4 time signature
BARS_PER_PHRASE = 32  # Typical phrase length in hard techno
MIN_DROP_DISTANCE = 16  # Minimum seconds between drops

# Buildup Detection
BUILDUP_SEARCH_DURATION = 20  # Seconds to look back for buildups before drops
BUILDUP_MIN_SLOPE = 0.0001   # Minimum spectral slope to consider a buildup

# Breakdown Detection
BREAKDOWN_WINDOW_SIZE = 8  # Seconds for breakdown detection window

# Loop Lengths (in beats)
LOOP_LENGTH_DROP = 32    # Loop length for drops (8 bars)
LOOP_LENGTH_BREAKDOWN = 16  # Loop length for breakdowns (4 bars)

# Hot Cue Colors (standard DJ software colors)
COLOR_INTRO = 'red'
COLOR_INTRO_END = 'yellow'
COLOR_MAIN_DROP = 'green'
COLOR_MINI_DROP = 'blue'
COLOR_BREAKDOWN = 'purple'
COLOR_OUTRO = 'orange'

# Analysis Settings
SAMPLE_RATE = 44100  # Target sample rate for analysis
N_MELS = 256  # Number of mel bands for onset detection
FMAX = 8000   # Maximum frequency for onset detection
HOP_LENGTH = 512  # Hop length for frame-based analysis

# Frequency Ranges (Hz)
LOW_FREQ_MAX = 150   # Kick drum range
HIGH_FREQ_MIN = 8000  # Hi-hat and cymbal range

# Export Settings
EXPORT_FORMAT = 'json'  # Output format
INDENT_JSON = 2  # JSON indentation for readability


