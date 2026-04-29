import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

BG    = "lightgrey"
FG    = "#1a1a1a"
NAVY  = "#1e3a5f"
GRID  = "#8a9ab0"
FONT  = "Nunito Sans, sans-serif"

COLORS = {
    "FF": "#1e3a5f",
    "SL": "#2c6fad",
    "CH": "#4a9eca",
    "CU": "#7db5d8",
    "accent": "#1e3a5f",
}


def apply_mpl_theme():
    mpl.rcParams.update({
        "figure.facecolor":  BG,
        "axes.facecolor":    BG,
        "axes.edgecolor":    GRID,
        "axes.labelcolor":   FG,
        "text.color":        FG,
        "xtick.color":       FG,
        "ytick.color":       FG,
        "grid.color":        GRID,
        "grid.alpha":        0.6,
        "savefig.facecolor": BG,
        "savefig.edgecolor": BG,
        "savefig.dpi":       300,
        "figure.dpi":        150,
        "font.family":       "sans-serif",
        "font.size":         11,
        "axes.titlesize":    13,
        "axes.labelsize":    11,
        "axes.titlecolor":   FG,
    })


def add_title_bar(fig, title):
    """Add a full-width navy title bar at the top of the figure."""
    bar_h = 0.07
    fig.subplots_adjust(top=0.91)
    rect = Rectangle((0, 0.93), 1, bar_h, transform=fig.transFigure,
                      facecolor=NAVY, clip_on=False, zorder=5)
    fig.add_artist(rect)
    fig.text(0.5, 0.965, title, ha="center", va="center",
             color="white", fontsize=13, fontweight="bold",
             transform=fig.transFigure, zorder=6)


def int_axis(ax, axis="x"):
    """Format axis ticks as integers (no .0)."""
    fmt = plt.FuncFormatter(lambda v, _: f"{int(v)}")
    if axis == "x":
        ax.xaxis.set_major_formatter(fmt)
    else:
        ax.yaxis.set_major_formatter(fmt)


def register_altair_theme():
    import altair as alt
    def _theme():
        return {
            "config": {
                "background": BG,
                "font": FONT,
                "view": {"stroke": "transparent"},
                "axis": {
                    "gridColor":   GRID,
                    "labelColor":  FG,
                    "titleColor":  FG,
                    "domainColor": GRID,
                    "tickColor":   GRID,
                },
                "title":  {"color": FG, "fontSize": 13, "font": FONT},
                "legend": {
                    "labelColor": FG,
                    "titleColor": FG,
                    "fillColor":  BG,
                },
            }
        }

    alt.themes.register("baseball", _theme)
    alt.themes.enable("baseball")
