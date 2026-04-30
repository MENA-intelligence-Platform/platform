"""Brand tokens — colors, typography, spacing."""

import os

# ── Identity ───────────────────────────────────────────────────────────────
BRAND_NAME = os.environ.get("BRAND_NAME", "Maghreb Insights")
BRAND_DOMAIN = os.environ.get("BRAND_DOMAIN", "maghrebinsights.co")

# ── Color palette ──────────────────────────────────────────────────────────
NAVY = "#0a2540"       # primary — headings, cover background
GOLD = "#d4a017"       # accent — highlights, CTA buttons
WHITE = "#ffffff"
OFF_WHITE = "#f8f9fa"  # page background

GRAY_900 = "#1a1a2e"
GRAY_700 = "#495057"
GRAY_500 = "#adb5bd"
GRAY_200 = "#e9ecef"
GRAY_100 = "#f1f3f5"

# Chart series — ordered, accessible
CHART_PALETTE = [
    "#0a2540",  # navy
    "#d4a017",  # gold
    "#1a6b9a",  # mid-blue
    "#e07b39",  # orange
    "#2e8b57",  # green
    "#8b4c9e",  # purple
    "#c0392b",  # red
    "#adb5bd",  # gray
]

# ── Typography ─────────────────────────────────────────────────────────────
FONT_BODY = "Inter"
FONT_HEADING = "Source Serif Pro"
FONT_MONO = "JetBrains Mono"

# ── Sizing ─────────────────────────────────────────────────────────────────
PAGE_WIDTH_MM = 210   # A4
PAGE_HEIGHT_MM = 297
MARGIN_MM = 20
CONTENT_WIDTH_MM = PAGE_WIDTH_MM - 2 * MARGIN_MM

# ── Matplotlib seed (deterministic charts) ─────────────────────────────────
MATPLOTLIB_SEED = int(os.environ.get("MATPLOTLIB_SEED", "42"))
