"""Design system shared by the two research workspaces.

Tokens, Streamlit styling, Plotly styling, and small HTML components. Presentation only:
nothing here computes or changes a financial result.
"""

from html import escape

# Color tokens. SERIES_A / SERIES_B pass the dataviz palette validator (CVD and contrast)
# and are always paired with a second cue: solid versus dashed lines and text labels.
INK = "#15222F"
SLATE = "#4F5F6E"
FAINT = "#6B7A88"
RULE = "#D9E0E6"
RULE_STRONG = "#B9C4CE"
CANVAS = "#F2F4F6"
SURFACE = "#FFFFFF"
NAVY = "#1E3A5C"
SERIES_A = "#2E6C9E"
SERIES_B = "#B8652A"
NEUTRAL_MID = "#F1F3F5"

# Earlier names kept so existing imports continue to work.
TEAL, INDIGO, MUTED, BORDER = SERIES_A, SERIES_B, SLATE, RULE

# Family names as Streamlit 1.68 and Stlite 1.13 register their bundled variable fonts.
SERIF = '"Source Serif", Georgia, serif'
SANS = '"Source Sans", system-ui, sans-serif'

PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}

STYLES = f"""
<style>
  :root {{
    --ink: {INK}; --slate: {SLATE}; --faint: {FAINT};
    --rule: {RULE}; --rule-strong: {RULE_STRONG};
    --canvas: {CANVAS}; --surface: {SURFACE}; --navy: {NAVY};
    --series-a: {SERIES_A}; --series-b: {SERIES_B};
    --serif: {SERIF}; --sans: {SANS};
    --radius: 6px;
  }}

  /* Page frame */
  [data-testid="stHeader"], [data-testid="stDecoration"] {{ display: none; }}
  [data-testid="stAppViewContainer"], .stApp {{ background: var(--canvas); }}
  [data-testid="stMainBlockContainer"], .block-container {{
    max-width: 90rem;
    padding: 0 clamp(1rem, 3vw, 2.5rem) 4rem;
  }}
  .stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp button {{ font-family: var(--sans); }}
  .stApp {{ color: var(--ink); font-variant-numeric: tabular-nums; }}
  .stApp p {{ line-height: 1.5; }}
  .stApp a {{ color: var(--navy); }}
  :focus-visible {{ outline: 2px solid var(--navy) !important; outline-offset: 2px; }}

  /* Top bar: product name, workspace switch, data notice */
  .st-key-topbar {{
    flex-direction: row; flex-wrap: wrap; align-items: center; gap: .5rem 2rem;
    margin: 0 calc(-1 * clamp(1rem, 3vw, 2.5rem)) 1.75rem;
    padding: .7rem clamp(1rem, 3vw, 2.5rem);
    background: var(--surface); border-bottom: 1px solid var(--rule);
    box-shadow: 0 0 0 100vmax var(--surface); clip-path: inset(0 -100vmax);
    border-image: linear-gradient(var(--rule), var(--rule)) 0 0 1 0 / 0 0 1px 0 / 0 100vmax; /* full-bleed bottom rule */
  }}
  .st-key-topbar > div {{ width: auto !important; flex: 0 0 auto; }}
  .st-key-topbar > div:last-child {{ margin-left: auto; }}
  .fpi-brand {{ display: flex; align-items: center; gap: .6rem; color: var(--ink); }}
  .fpi-brand img {{ flex: none; display: block; }}
  .fpi-brand b {{ font: 600 1.05rem/1.2 var(--serif); letter-spacing: -.01em; }}
  .fpi-notice {{ font-size: .875rem; color: var(--slate); display: flex; align-items: flex-start; gap: .45rem; }}
  .fpi-notice::before {{
    content: ""; flex: none; width: .55rem; height: .55rem; margin-top: .4em; border-radius: 50%;
    border: 2px solid var(--series-b); box-sizing: border-box;
  }}
  .st-key-topbar [role="radiogroup"] {{ gap: 0; flex-wrap: nowrap; }}
  .st-key-topbar [data-testid="stRadioOption"] {{
    margin: 0; padding: .55rem .9rem; min-height: 2.75rem; align-items: center; box-sizing: border-box;
    border-bottom: 3px solid transparent; cursor: pointer;
  }}
  .st-key-topbar [data-testid="stRadioOption"] p {{ color: var(--slate); font-weight: 600; }}
  .st-key-topbar [data-testid="stRadioOption"][data-selected="true"] {{ border-bottom-color: var(--navy); }}
  .st-key-topbar [data-testid="stRadioOption"][data-selected="true"] p,
  .st-key-topbar [data-testid="stRadioOption"]:hover p {{ color: var(--ink); }}
  .st-key-topbar [data-testid="stRadioOption"] > div > div:first-child {{ display: none; }}
  .st-key-topbar [data-testid="stRadioOption"][data-focus-visible="true"] {{ outline: 2px solid var(--navy); outline-offset: -2px; }}

  /* Page heading */
  .fpi-page {{ margin: 0 0 1.5rem; max-width: 46rem; }}
  .fpi-page h1 {{
    font: 600 clamp(1.75rem, 3vw, 2.25rem)/1.15 var(--serif); letter-spacing: -.02em;
    margin: 0 0 .4rem; padding: 0; color: var(--ink);
  }}
  .fpi-page p {{ margin: 0; color: var(--slate); font-size: 1.05rem; }}

  /* Two-column workspace: controls rail and analysis */
  .st-key-layout [data-testid="stHorizontalBlock"] {{ align-items: flex-start; }}
  .st-key-rail {{
    background: var(--surface); border: 1px solid var(--rule); border-radius: var(--radius);
    padding: 1.1rem 1.1rem 1.25rem; gap: 1rem;
  }}
  @media (max-width: 1100px) {{
    /* Tablets and phones: settings sit above the analysis at full width. */
    .st-key-layout > [data-testid="stHorizontalBlock"],
    .st-key-layout > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {{ flex-direction: column; gap: 1.25rem; }}
    .st-key-layout > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
    .st-key-layout > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{ width: 100% !important; flex: 1 1 auto !important; }}
  }}
  .fpi-rail-title {{ font: 600 1.05rem/1.3 var(--serif); margin: 0; color: var(--ink); }}
  .fpi-rail-note {{ font-size: .875rem; color: var(--slate); margin: .2rem 0 0; }}
  .st-key-rail [data-testid="stWidgetLabel"] p {{ font-weight: 600; color: var(--ink); font-size: .9rem; }}
  .st-key-rail [data-testid="stRadioOption"] {{ min-height: 2.25rem; align-items: center; margin: 0; }}
  .st-key-rail [data-testid="stRadioOption"][data-selected="true"] p {{ font-weight: 600; color: var(--ink); }}

  /* Allocation grid */
  .st-key-alloc {{ gap: .25rem; }}
  .st-key-alloc [data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; gap: .5rem; align-items: center; }}
  .st-key-alloc [data-testid="stColumn"] {{ min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }}
  .st-key-alloc [data-testid="stColumn"]:first-child {{ flex: 1.25 1 0 !important; }}
  .st-key-alloc [data-testid="stMarkdownContainer"] p {{ margin: 0; font-size: .9rem; line-height: 1.25; }}
  .st-key-alloc [data-testid="stMarkdownContainer"], .st-key-alloc .stMarkdown {{ margin: 0 !important; }}
  .st-key-alloc [data-testid="stNumberInput"] input {{ text-align: right; padding-right: .4rem; }}
  .st-key-alloc [data-testid="stNumberInputContainer"] button {{ display: none; }}
  .fpi-alloc-head, .fpi-alloc-total {{
    display: grid; grid-template-columns: 1.25fr 1fr 1fr; gap: .5rem; align-items: center;
    font-size: .8rem; color: var(--slate); font-weight: 600;
  }}
  .fpi-alloc-head span:not(:first-child), .fpi-alloc-total span:not(:first-child) {{ text-align: right; }}
  .fpi-alloc-total {{ border-top: 1px solid var(--rule); padding-top: .45rem; font-size: .875rem; color: var(--ink); }}
  .fpi-ok {{ color: #22613A; }}
  .fpi-bad {{ color: #8C2020; }}

  /* Context strip */
  .st-key-context {{
    flex-direction: row; flex-wrap: wrap; gap: .35rem 1.75rem; margin-bottom: .25rem;
  }}
  .st-key-context > div {{ width: auto !important; height: auto !important; flex: 0 0 auto; }}
  .st-key-context .stMarkdown > div, .st-key-context [data-testid="stCaptionContainer"] {{ margin: 0 !important; }}
  .st-key-context [data-testid="stCaptionContainer"] p {{ color: var(--slate); font-size: .9rem; margin: 0; }}
  .st-key-context [data-testid="stCaptionContainer"] strong {{ color: var(--ink); font-weight: 600; margin-right: .3rem; }}

  /* Key figures */
  .st-key-figures [data-testid="stHorizontalBlock"] {{
    background: var(--surface); border: 1px solid var(--rule); border-radius: var(--radius);
    gap: 0 !important; flex-wrap: nowrap !important;
  }}
  .st-key-figures [data-testid="stColumn"] {{
    padding: .9rem 1.1rem; border-left: 1px solid var(--rule); min-width: 0 !important; width: auto !important; flex: 1 1 0 !important;
  }}
  .st-key-figures [data-testid="stColumn"]:first-child {{ border-left: 0; }}
  .st-key-figures [data-testid="stMetric"] {{ padding: 0; border: 0; background: none; }}
  .st-key-figures [data-testid="stMetricLabel"] p {{ font-size: .85rem; color: var(--slate); white-space: normal; }}
  .st-key-figures [data-testid="stMetricValue"] {{ font: 600 2rem/1.15 var(--sans); color: var(--ink); }}
  .fpi-figure-note {{ font-size: .85rem; color: var(--slate); margin-top: .15rem; }}

  /* Section headings inside the analysis column */
  .fpi-section {{ margin: 1.75rem 0 .35rem; }}
  .fpi-section h2 {{ font: 600 1.3rem/1.25 var(--serif); margin: 0; padding: 0; color: var(--ink); letter-spacing: -.01em; }}
  .fpi-section p {{ margin: .25rem 0 0; color: var(--slate); font-size: .925rem; max-width: 46rem; }}
  .stApp h2, .stApp h3 {{ font-family: var(--serif); letter-spacing: -.01em; color: var(--ink); }}

  /* Panels */
  .st-key-panel, [class*="st-key-panel_"] {{
    background: var(--surface); border: 1px solid var(--rule); border-radius: var(--radius);
    padding: 1.1rem 1.25rem 1.2rem;
  }}

  /* Findings */
  .st-key-findings {{
    background: var(--surface); border: 1px solid var(--rule); border-left: 3px solid var(--navy);
    border-radius: var(--radius); padding: 1.1rem 1.35rem 1.25rem; gap: .6rem;
  }}
  .fpi-lead {{ font: 600 1.2rem/1.35 var(--serif); color: var(--ink); margin: 0; }}
  .fpi-lead-scope {{ display: block; font: 600 .8rem/1.4 var(--sans); color: var(--slate); margin-bottom: .15rem; }}
  .st-key-findings [data-testid="stMarkdownContainer"] p {{ font-size: .95rem; color: var(--ink); max-width: 44rem; }}
  .st-key-findings [data-testid="stCaptionContainer"] p {{ color: var(--slate); font-size: .85rem; }}
  .st-key-findings [data-testid="stHorizontalBlock"] {{ gap: 2rem; }}

  /* Correlation scale */
  .fpi-scale {{ margin: .25rem 0 .75rem; }}
  .fpi-track {{ position: relative; display: flex; height: .9rem; margin-top: 1.1rem; }}
  .fpi-track > span {{ height: 100%; }}
  .fpi-mark {{ position: absolute; top: -.85rem; bottom: -.2rem; width: 2px; background: var(--navy); transform: translateX(-1px); }}
  .fpi-mark::before {{
    content: ""; position: absolute; top: -.35rem; left: 50%; width: .8rem; height: .8rem; transform: translateX(-50%);
    border: 2px solid var(--navy); border-radius: 50%; box-sizing: border-box; background: var(--navy);
  }}
  .fpi-mark.open::before {{ background: var(--surface); }}
  .fpi-band-labels, .fpi-ticks {{ position: relative; height: 1.1rem; font-size: .75rem; color: var(--slate); }}
  .fpi-band-labels span, .fpi-ticks span {{ position: absolute; transform: translateX(-50%); white-space: nowrap; }}
  .fpi-ticks span {{ color: var(--faint); }}
  .fpi-ticks span:first-child {{ transform: none; }} .fpi-ticks span:last-child {{ transform: translateX(-100%); }}
  .fpi-dot {{ display: inline-block; width: .75rem; height: .75rem; border: 2px solid var(--navy); border-radius: 50%; box-sizing: border-box; }}
  .fpi-dot.filled {{ background: var(--navy); }}
  .fpi-key {{ display: flex; flex-wrap: wrap; gap: .25rem 1.25rem; font-size: .85rem; color: var(--slate); margin-top: .35rem; }}
  .fpi-band-note {{ font-size: .8rem; color: var(--slate); margin: .5rem 0 0 !important; line-height: 1.4; }}
  .fpi-key span {{ display: inline-flex; align-items: center; gap: .4rem; }}

  /* Portfolio swatches: color plus line style */
  .fpi-swatch {{ display: inline-block; width: 1.6rem; height: 0; border-top: 3px solid; vertical-align: middle; }}
  .fpi-swatch.a {{ border-color: var(--series-a); }}
  .fpi-swatch.b {{ border-color: var(--series-b); border-top-style: dashed; }}

  /* Allocation bars */
  .fpi-bars {{ display: grid; gap: .55rem; }}
  .fpi-bar-row {{ display: grid; grid-template-columns: 6.5rem 1fr; gap: .75rem; align-items: center; font-size: .875rem; }}
  .fpi-bar-row > span:first-child {{ display: flex; align-items: center; gap: .45rem; color: var(--ink); font-weight: 600; }}
  .fpi-bar {{ display: flex; gap: 2px; height: 1.4rem; }}
  .fpi-bar span {{
    display: flex; align-items: center; padding: 0 .35rem; color: #fff; font-size: .75rem; font-weight: 600;
    white-space: nowrap; overflow: hidden; border-radius: 2px;
  }}
  .fpi-bar-legend {{ display: flex; flex-wrap: wrap; gap: .25rem 1rem; font-size: .8rem; color: var(--slate); }}
  .fpi-bar-legend i {{ display: inline-block; width: .7rem; height: .7rem; border-radius: 2px; margin-right: .35rem; vertical-align: -1px; }}

  /* Tables */
  [data-testid="stTable"] table {{
    width: 100%; border-collapse: collapse; background: var(--surface); font-size: .925rem;
    border: 1px solid var(--rule); border-radius: var(--radius);
  }}
  [data-testid="stTable"] :is(th, td) {{ padding: .55rem .75rem; border-bottom: 1px solid var(--rule); border-left: 0; border-right: 0; }}
  [data-testid="stTable"] thead th {{ font-weight: 600; color: var(--ink); font-size: .85rem; background: #F7F9FA; }}
  [data-testid="stTable"] tbody th {{ font-weight: 500; color: var(--slate); text-align: left; }}
  [data-testid="stTable"] :is(td, thead th:not(:first-child)) {{ text-align: right !important; font-variant-numeric: tabular-nums; }}
  [data-testid="stTable"] tbody tr:last-child :is(th, td) {{ border-bottom: 0; }}
  .st-key-overview [data-testid="stTable"] thead th:nth-child(2)::before,
  .st-key-overview [data-testid="stTable"] thead th:nth-child(3)::before {{
    content: ""; display: inline-block; width: 1.3rem; border-top: 3px solid var(--series-a);
    vertical-align: middle; margin-right: .45rem;
  }}
  .st-key-overview [data-testid="stTable"] thead th:nth-child(3)::before {{ border-top: 3px dashed var(--series-b); }}
  .st-key-overview [data-testid="stTable"] td {{ font-size: 1.05rem; font-weight: 600; color: var(--ink); }}
  .st-key-overview [data-testid="stTable"] tbody th {{ width: 40%; }}

  /* Tabs */
  [data-baseweb="tab-list"] {{ gap: 1.5rem; border-bottom: 1px solid var(--rule); }}
  [data-baseweb="tab-list"] button[role="tab"] {{ padding: .55rem 0; min-height: 2.75rem; }}
  [data-baseweb="tab-list"] button[role="tab"] p {{ font-weight: 600; font-size: .95rem; }}
  [data-baseweb="tab-list"] button[role="tab"][aria-selected="false"] p {{ color: var(--slate); }}
  [data-baseweb="tab-highlight"] {{ background: var(--navy); }}
  [data-baseweb="tab-border"] {{ display: none; }}

  /* Expanders, alerts, captions */
  [data-testid="stExpander"] details {{ border: 1px solid var(--rule); border-radius: var(--radius); background: var(--surface); }}
  [data-testid="stExpander"] summary p {{ font-weight: 600; }}
  [data-testid="stAlert"] > div {{ border-radius: 4px; }}
  [data-testid="stCaptionContainer"] p {{ color: var(--slate); }}

  /* Inputs */
  [data-testid="stSlider"] [role="slider"] {{ box-shadow: 0 0 0 3px #fff; }}
  [data-testid="stNumberInput"] input {{ font-variant-numeric: tabular-nums; }}
  [data-testid="stNumberInputContainer"] {{ border-radius: 4px; }}

  /* Report download */
  .fpi-download, [data-testid="stDownloadButton"] button {{
    display: inline-flex; align-items: center; gap: .5rem; min-height: 2.75rem;
    background: var(--navy); color: #fff; border: 1px solid var(--navy); border-radius: 4px;
    padding: .5rem 1rem; font: 600 .925rem/1 var(--sans); cursor: pointer;
  }}
  [data-testid="stDownloadButton"] button p {{ color: #fff; font-weight: 600; }}
  .fpi-download:hover, [data-testid="stDownloadButton"] button:hover {{ background: #152B45; color: #fff; }}
  .fpi-download[data-state="done"]::after {{ content: "Downloaded"; font-weight: 500; opacity: .85; padding-left: .5rem; border-left: 1px solid #ffffff66; }}

  @media (max-width: 640px) {{
    .st-key-topbar {{ gap: .25rem 1rem; }}
    .st-key-topbar > div:last-child {{ margin-left: 0; width: 100% !important; }}
    .st-key-topbar [data-testid="stRadio"] label {{ padding: .4rem .6rem; font-size: .9rem; }}
    .st-key-figures [data-testid="stColumn"] {{ padding: .7rem .6rem; }}
    .st-key-figures [data-testid="stMetricValue"] {{ font-size: 1.45rem; }}
    .st-key-figures [data-testid="stMetricLabel"] p {{ font-size: .75rem; }}
    .fpi-figure-note {{ font-size: .75rem; }}
    [data-testid="stTable"] :is(th, td) {{ padding: .45rem .4rem; font-size: .85rem; }}
    .st-key-overview [data-testid="stTable"] td {{ font-size: .95rem; }}
    .st-key-overview [data-testid="stTable"] thead th::before {{ display: none; }}
    [data-testid="stTable"] table {{ table-layout: fixed; }}
    [data-testid="stTable"] thead th {{ white-space: normal; }}
    .fpi-bar-row {{ grid-template-columns: 5.5rem 1fr; }}
  }}
  @media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; animation: none !important; }} }}
</style>
"""

BRAND = (
    '<div class="fpi-brand"><img width="26" height="26" alt="" '
    "src=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 26 26'%3E%3Crect x='.5' y='.5' width='25' height='25' rx='4' fill='%231E3A5C'/%3E%3Cpolyline points='5,17 10,12 14,15 21,7' fill='none' stroke='white' stroke-width='2' stroke-linejoin='round'/%3E%3Cline x1='5' y1='21' x2='21' y2='21' stroke='%23ffffff88' stroke-width='1.5'/%3E%3C/svg%3E\">"
    "<b>Financial Pattern Intelligence</b></div>"
)


def page_header(title: str, description: str) -> str:
    return f'<header class="fpi-page"><h1>{escape(title)}</h1><p>{escape(description)}</p></header>'


def section(title: str, note: str | None = None) -> str:
    body = f"<p>{escape(note)}</p>" if note else ""
    return f'<div class="fpi-section"><h2>{escape(title)}</h2>{body}</div>'


def rail_title(title: str, note: str) -> str:
    return f'<div><p class="fpi-rail-title">{escape(title)}</p><p class="fpi-rail-note">{escape(note)}</p></div>'


def lead(scope: str, text: str) -> str:
    return f'<p class="fpi-lead"><span class="fpi-lead-scope">{escape(scope)}</span>{escape(text)}</p>'


STRENGTH_BANDS = ((0.5, 1.0, "Strong"), (0.3, 0.5, "Moderate"), (0.1, 0.3, "Weak"))


def strength_scale(markers: list[tuple[str, float, str]]) -> str:
    """A −1 to +1 track shaded by the descriptive strength bands, marking the displayed coefficients.

    markers: (label, displayed coefficient, "filled" or "open"). Built from HTML because st.html removes SVG.
    """
    def pct(value):
        return (max(-1.0, min(1.0, value)) + 1) * 50

    edges = (-1, -0.5, -0.3, -0.1, 0.1, 0.3, 0.5, 1)
    shades = ("#C3CFDB", "#D9E1E9", "#EAEEF2", "#F7F8FA", "#EAEEF2", "#D9E1E9", "#C3CFDB")
    track = "".join(f'<span style="flex:{b - a:.2f};background:{c}"></span>' for a, b, c in zip(edges, edges[1:], shades))
    marks = "".join(f'<i class="fpi-mark {style}" style="left:{pct(value):.2f}%"></i>' for _, value, style in markers)
    # Only the wide strong bands get a label; the narrower weak and moderate bands are explained in the note below.
    names = (("Strong", -0.75), ("Strong", 0.75))
    band_labels = "".join(f'<span style="left:{pct(v):.2f}%">{n}</span>' for n, v in names)
    ticks = "".join(f'<span style="left:{pct(v):.2f}%">{t}</span>' for v, t in ((-1, "−1"), (-0.5, "−0.5"), (0, "0"), (0.5, "+0.5"), (1, "+1")))
    description = "; ".join(f"{label} r = {value:+.2f}" for label, value, _ in markers)
    key = "".join(f'<span><i class="fpi-dot {style}"></i>{escape(label)} {value:+.2f}</span>' for label, value, style in markers)
    return (
        f'<div class="fpi-scale" role="img" aria-label="Correlation strength scale from −1 to +1. {escape(description)}">'
        f'<div class="fpi-track" aria-hidden="true">{track}{marks}</div>'
        f'<div class="fpi-band-labels" aria-hidden="true">{band_labels}</div>'
        f'<div class="fpi-ticks" aria-hidden="true">{ticks}</div>'
        f'<div class="fpi-key" aria-hidden="true">{key}</div>'
        '<p class="fpi-band-note">Darker shading marks a stronger relationship: weak from |r| 0.1, moderate from 0.3, strong from 0.5.</p></div>'
    )


ASSET_SHADES = ("#1E3A5C", "#4E7193", "#8AA6BF", "#B9CAD9", "#5C6B78", "#94A3B0")


def allocation_bars(portfolios, assets) -> str:
    """Stacked bars of target weights; segments are labeled when wide enough."""
    shade = {asset: ASSET_SHADES[i % len(ASSET_SHADES)] for i, asset in enumerate(assets)}
    rows = []
    for name, weights, swatch in zip(("Portfolio A", "Portfolio B"), portfolios, ("a", "b")):
        segments = "".join(
            f'<span style="flex:{weight:.6f};background:{shade[asset]}" title="{escape(asset)} {weight:.0%}">'
            f'{f"{weight:.0%}" if weight >= 0.12 else ""}</span>'
            for asset, weight in weights.items()
        )
        rows.append(
            f'<div class="fpi-bar-row"><span><i class="fpi-swatch {swatch}"></i>{name[-1]}</span>'
            f'<div class="fpi-bar" role="img" aria-label="{name}: '
            + escape(", ".join(f"{asset} {weight:.0%}" for asset, weight in weights.items()))
            + f'">{segments}</div></div>'
        )
    legend = "".join(f'<span><i style="background:{shade[a]}"></i>{escape(a)}</span>' for a in assets)
    return f'<div class="fpi-bars">{"".join(rows)}<div class="fpi-bar-legend">{legend}</div></div>'


def style_chart(figure, *, height=300, legend=False):
    figure.update_layout(
        template="plotly_white", height=height,
        paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(family=SANS, size=13, color=SLATE),
        margin=dict(l=8, r=16, t=36 if legend else 12, b=8),
        showlegend=legend,
        legend=dict(orientation="h", x=0, xanchor="left", y=1.02, yanchor="bottom", font=dict(color=INK, size=13)),
        hoverlabel=dict(bgcolor=SURFACE, bordercolor=RULE_STRONG, font=dict(family=SANS, color=INK, size=13)),
        dragmode=False,
    )
    figure.update_xaxes(automargin=True, nticks=7, showgrid=False, linecolor=RULE_STRONG, ticks="outside", tickcolor=RULE_STRONG)
    figure.update_yaxes(automargin=True, gridcolor="#E8EDF1", zerolinecolor=FAINT, zerolinewidth=1)
