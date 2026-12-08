"""Central configuration: paths, palette and analysis constants."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = ROOT / "data" / "raw" / "Atlantic_United_Kingdom.csv"
COUNTRY_CSV = ROOT / "data" / "reference" / "artist_country.csv"
PROCESSED_CSV = ROOT / "data" / "processed" / "uk_top50_clean.csv"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

PLAYLIST_SIZE = 50

# Credits that contain the delimiter "&" (or a comma) but are ONE act.
PROTECTED_ACTS = [
    "Chase & Status",
    "Earth, Wind & Fire",
    "Tyler, The Creator",
    "Baddiel, Skinner & Lightning Seeds",
    "Richy Mitch & The Coal Miners",
]
# Tokens that appear in the artist field but are not artists.
NON_ARTISTS = {"sped up + slowed", "Various Artists"}

# Duration buckets (milliseconds)
DURATION_BINS = [0, 150_000, 210_000, 270_000, float("inf")]
DURATION_LABELS = ["Short (< 2:30)", "Standard (2:30-3:30)", "Long (3:30-4:30)", "Extended (> 4:30)"]

# Popularity buckets
POP_BINS = [-1, 79, 89, 94, 100]
POP_LABELS = ["Low (< 80)", "Medium (80-89)", "High (90-94)", "Very high (95+)"]

# Album-size buckets (total_tracks)
SIZE_BINS = [0, 1, 6, 12, 20, float("inf")]
SIZE_LABELS = ["1 track", "2-6 (EP length)", "7-12", "13-20", "21+ (deluxe / catalogue)"]

# Rank groups
RANK_BINS = [0, 10, 25, 50]
RANK_LABELS = ["Top 10", "11-25", "26-50"]

# Light-theme palette
NAVY = "#1B2A49"
CORAL = "#E4572E"
TEAL = "#17A398"
GOLD = "#F2A541"
SLATE = "#6B7A90"
LIGHT = "#F6F7FB"
PALETTE = [NAVY, CORAL, TEAL, GOLD, SLATE, "#8E6BBF", "#3D9BE9"]
ORIGIN_COLORS = {
    "Domestic (UK)": NAVY,
    "International": CORAL,
    "Mixed (UK x Intl)": TEAL,
    "Unclassified": "#B8C0CC",
}
