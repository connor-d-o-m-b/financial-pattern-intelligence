"""Shared presentation for the two research workspaces."""

MUTED = "#465D72"
BORDER = "#D8E3EC"
TEAL = "#146D61"
INDIGO = "#4B55A4"

STYLES = """
<style>
  .block-container {
    max-width: 76rem;
    padding-top: 2.6rem;
    padding-bottom: 3rem;
  }
  .block-container h1 { font-size: clamp(1.65rem, 3.4vw, 2.45rem); letter-spacing: -.045em; }
  .block-container h2, .block-container h3 { letter-spacing: -.022em; }
  .st-key-workspace_nav {
    border-bottom: 1px solid #D8E3EC;
    padding-bottom: .55rem;
  }
  .st-key-workspace_nav { gap: .35rem; }
  .st-key-workspace_nav [role="radiogroup"] { gap: .35rem .7rem; }
  .st-key-workspace_nav [data-testid="stRadioOption"] {
    border: 1px solid #D8E3EC;
    border-radius: .45rem;
    background: #fff;
    padding: .36rem .55rem;
    margin: 0;
  }
  .st-key-workspace_nav [data-testid="stRadioOption"][data-selected="true"] {
    background: #E4F1EF;
    border-color: #90B8B1;
  }
  .st-key-workspace_nav [data-testid="stRadioOption"]:focus-within {
    outline: 2px solid #146D61;
    outline-offset: 2px;
  }
  .st-key-portfolio_overview, .st-key-portfolio_finding, .st-key-market_overview { gap: .45rem; }
  :is(.st-key-portfolio_overview, .st-key-portfolio_finding, .st-key-market_overview)
    [data-testid="stCaptionContainer"] p { color: #465D72; }
  .st-key-portfolio_finding h2, .st-key-portfolio_finding h3 { padding-top: .18rem; }
  .st-key-portfolio_overview [data-testid="stTable"], .st-key-portfolio_overview table { width: 100%; }
  .fpi-source {
    display: inline-block;
    background: #E3F1EE;
    color: #14564E;
    border-radius: .35rem;
    padding: .22rem .5rem;
    margin-bottom: .35rem;
    font-size: .84rem;
    font-weight: 650;
  }
  .fpi-download {
    background: #fff;
    color: #172A3D;
    border: 1px solid #A7B9C8;
    border-radius: .45rem;
    padding: .48rem .75rem;
    font: inherit;
    cursor: pointer;
    min-height: 44px;
  }
  .fpi-download:hover { background: #E4F1EF; }
  .fpi-download:focus-visible { outline: 2px solid #146D61; outline-offset: 2px; }
  .st-key-portfolio_finding { border-left: 3px solid #146D61; padding-left: .9rem; }
  .st-key-portfolio_overview table {
    width: 100%;
    table-layout: fixed;
    background: #fff;
    font-variant-numeric: tabular-nums;
  }
  .st-key-portfolio_overview table th:first-child { width: 47%; }
  .st-key-portfolio_overview table :is(th, td) { padding: .42rem .62rem; overflow-wrap: anywhere; }
  .st-key-portfolio_overview tbody :is(td, th) { font-weight: 500; }
  .st-key-portfolio_overview table :is(th, td):not(:first-child) { text-align: right !important; }
  .st-key-market_metrics [data-testid="stMetric"] { background: #fff; }
  .st-key-market_metrics [data-testid="stMetricValue"] { font-variant-numeric: tabular-nums; }
  .st-key-market_metrics [data-testid="stMetricLabel"] p { white-space: normal; }
  @media (max-width: 640px) {
    .block-container { padding-top: 2rem; }
    .st-key-portfolio_overview table :is(th, td) { padding: .36rem .32rem; font-size: .82rem; }
    .st-key-market_metrics [data-testid="stHorizontalBlock"] {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: .35rem;
    }
    .st-key-market_metrics [data-testid="stColumn"] { width: 100%; min-width: 0; }
    .st-key-market_metrics [data-testid="stMetric"] { padding: .43rem; }
    .st-key-market_metrics [data-testid="stMetricValue"] { font-size: 1.22rem; }
    .st-key-market_metrics [data-testid="stMetricLabel"] p { font-size: .75rem; }
  }
</style>
"""


def style_chart(figure, *, height=300, legend=False):
    figure.update_layout(
        template="plotly_white", height=height,
        paper_bgcolor="#F5F8FA", plot_bgcolor="#FFFFFF",
        font=dict(family="system-ui, sans-serif", size=12, color=MUTED),
        margin=dict(l=12, r=12, t=12, b=16),
        showlegend=legend,
        legend=dict(orientation="h", x=0, y=1.03, yanchor="bottom"),
    )
    figure.update_xaxes(automargin=True, nticks=5, showgrid=False)
    figure.update_yaxes(automargin=True, gridcolor=BORDER, zerolinecolor="#8295A7")
