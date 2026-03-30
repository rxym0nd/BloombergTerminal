# app.py — Bloomberg Terminal Clone | Ochugi Holdings
# Run: python app.py  →  http://localhost:8050

import dash
from dash import dcc, html, Input, Output, State, ALL, ctx
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from datetime import timedelta

from data_fetcher import (
    get_ohlcv, get_quote, get_category,
    FOREX_PAIRS, CRYPTO, COMMODITIES,
    ALL_TICKERS, TICKER_NAMES, TIMEFRAMES,
)
from indicators import add_indicators

# ─── Palette ──────────────────────────────────────────────────────────────────
C = {
    "bg":      "#050a0f",
    "panel":   "#080d14",
    "border":  "#162032",
    "accent":  "#ff6600",
    "text":    "#c8d6e5",
    "dim":     "#4a5a6a",
    "green":   "#00c87a",
    "red":     "#ff3b47",
    "blue":    "#4da6ff",
    "yellow":  "#ffd700",
    "purple":  "#c084fc",
    "grid":    "#0d1520",
}

DEFAULT_TICKER = "EURUSD=X"
DEFAULT_TF     = "3M"

# ─── App ──────────────────────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    title="Market Terminal | Ochugi Holdings",
    update_title=None,
)
server = app.server  # for deployment


# ─── Helpers ──────────────────────────────────────────────────────────────────
def fmt_price(value: float, cat: str) -> str:
    if value is None:
        return "—"
    return f"{value:,.5f}" if cat == "FOREX" else f"{value:,.2f}"


def wl_entry(name: str, ticker: str) -> html.Div:
    return html.Div(
        [
            html.Span(name, className="wl-name"),
            html.Div(
                [
                    html.Span("—", id={"type": "wl-price", "ticker": ticker}, className="wl-price"),
                    html.Span("",  id={"type": "wl-chg",   "ticker": ticker}, className="wl-chg-neu"),
                ],
                className="wl-right",
            ),
        ],
        id={"type": "wl-row", "ticker": ticker},
        className="wl-row",
        n_clicks=0,
        title=ticker,
    )


def build_watchlist() -> list:
    out = []
    for section, pairs in [("FOREX", FOREX_PAIRS), ("CRYPTO", CRYPTO), ("COMMODITIES", COMMODITIES)]:
        out.append(html.Div(section, className="wl-section"))
        for name, ticker in pairs.items():
            out.append(wl_entry(name, ticker))
    return out


# ─── Indicator config: (label, id_key, default_on) ───────────────────────────
IND_CONFIG = [
    ("SMA 20/50", "sma",  True),
    ("EMA 20",    "ema",  False),
    ("BB",        "bb",   False),
    ("RSI",       "rsi",  True),
    ("MACD",      "macd", True),
]


# ─── Layout ───────────────────────────────────────────────────────────────────
app.layout = html.Div(
    [
        dcc.Store(id="active-ticker", data=DEFAULT_TICKER),
        dcc.Store(id="active-tf",     data=DEFAULT_TF),
        dcc.Interval(id="live-timer", interval=60_000, n_intervals=0),

        # ── Top Bar ──────────────────────────────────────────────────────────
        html.Div(
            [
                html.Div(
                    [
                        html.Span("▌", className="logo-bar"),
                        html.Span("OCHUGI HOLDINGS", className="logo-name"),
                        html.Span("  MARKET TERMINAL", className="logo-sub"),
                    ],
                    className="logo",
                ),
                html.Div(
                    [
                        html.Span("⌕", className="search-icon"),
                        dcc.Input(
                            id="ticker-search",
                            placeholder="Ticker  (e.g.  EURUSD=X · BTC-USD · GC=F)",
                            debounce=True,
                            className="search-input",
                            value="",
                        ),
                    ],
                    className="search-wrap",
                ),
                html.Div(
                    [html.Span("●", className="dot-live"), html.Span(" LIVE", className="status-text")],
                    className="status-bar",
                ),
            ],
            className="topbar",
        ),

        # ── Body ─────────────────────────────────────────────────────────────
        html.Div(
            [
                # Left: watchlist
                html.Div(
                    [
                        html.Div("WATCHLIST", className="panel-label"),
                        html.Div(build_watchlist(), id="watchlist", className="watchlist"),
                    ],
                    className="left-panel",
                ),

                # Center: chart
                html.Div(
                    [
                        # Header
                        html.Div(
                            [
                                html.Div(
                                    [
                                        html.Span(id="chart-symbol",   children="EUR/USD", className="chart-symbol"),
                                        html.Span(" — ",               className="chart-sep"),
                                        html.Span(id="chart-category", children="FOREX",   className="chart-category"),
                                    ],
                                    className="chart-title-row",
                                ),
                                html.Div(
                                    [
                                        html.Span(id="chart-price",  children="—",  className="chart-price"),
                                        html.Span(id="chart-change", children="",   className="chart-change-neu"),
                                    ],
                                    className="chart-price-row",
                                ),
                            ],
                            className="chart-header",
                        ),

                        # Timeframe row
                        html.Div(
                            [
                                html.Button(
                                    tf,
                                    id=f"tf-{tf}",
                                    n_clicks=0,
                                    className="tf-btn tf-active" if tf == DEFAULT_TF else "tf-btn",
                                )
                                for tf in TIMEFRAMES
                            ],
                            className="tf-row",
                        ),

                        # Indicator row
                        html.Div(
                            [
                                html.Div("INDICATORS:", className="ind-label"),
                                *[
                                    html.Button(
                                        label,
                                        id=f"ind-{key}",
                                        n_clicks=1 if on else 0,
                                        className="ind-btn ind-on" if on else "ind-btn",
                                    )
                                    for label, key, on in IND_CONFIG
                                ],
                            ],
                            className="ind-row",
                        ),

                        # Chart
                        dcc.Graph(
                            id="price-chart",
                            className="price-chart",
                            config={
                                "displayModeBar": True,
                                "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
                                "displaylogo": False,
                                "toImageButtonOptions": {"format": "png", "width": 1600, "height": 900},
                            },
                        ),
                    ],
                    className="center-panel",
                ),

                # Right: stats
                html.Div(
                    [
                        html.Div("MARKET DATA",  className="panel-label"),
                        html.Div(id="stats-panel",  className="stats-panel"),
                        html.Div("PERFORMANCE", className="panel-label panel-label-mid"),
                        html.Div(id="perf-panel",   className="perf-panel"),
                        html.Div("SIGNALS",     className="panel-label panel-label-mid"),
                        html.Div(id="signals-panel", className="signals-panel"),
                    ],
                    className="right-panel",
                ),
            ],
            className="body-row",
        ),

        # Footer
        html.Div(
            [
                html.Span("OCHUGI HOLDINGS LTD  ·  MARKET TERMINAL  ·  DATA: YAHOO FINANCE", className="footer-text"),
                html.Span("FOREX  ·  CRYPTO  ·  COMMODITIES", className="footer-right"),
            ],
            className="footer",
        ),
    ],
    className="root",
)


# ─── Callbacks ────────────────────────────────────────────────────────────────

# 1. Active ticker: from search bar or watchlist click
@app.callback(
    Output("active-ticker", "data"),
    Input("ticker-search", "value"),
    Input({"type": "wl-row", "ticker": ALL}, "n_clicks"),
    State({"type": "wl-row", "ticker": ALL}, "id"),
    State("active-ticker", "data"),
    prevent_initial_call=True,
)
def update_active_ticker(search_val, _wl_clicks, wl_ids, current):
    triggered = ctx.triggered_id
    if triggered == "ticker-search" and search_val and search_val.strip():
        return search_val.strip().upper()
    if isinstance(triggered, dict) and triggered.get("type") == "wl-row":
        return triggered["ticker"]
    return current


# 2. Active timeframe + button styles
@app.callback(
    Output("active-tf", "data"),
    *[Output(f"tf-{tf}", "className") for tf in TIMEFRAMES],
    [Input(f"tf-{tf}", "n_clicks") for tf in TIMEFRAMES],
    State("active-tf", "data"),
    prevent_initial_call=True,
)
def update_timeframe(*args):
    current_tf = args[-1]
    triggered  = ctx.triggered_id
    new_tf     = triggered.replace("tf-", "") if triggered else current_tf
    classes    = ["tf-btn tf-active" if tf == new_tf else "tf-btn" for tf in TIMEFRAMES]
    return new_tf, *classes


# 3. Indicator button toggle classes
@app.callback(
    *[Output(f"ind-{key}", "className") for _, key, _ in IND_CONFIG],
    [Input(f"ind-{key}", "n_clicks") for _, key, _ in IND_CONFIG],
)
def toggle_indicator_classes(*n_clicks_list):
    return tuple(
        "ind-btn ind-on" if (n or 0) % 2 == 1 else "ind-btn"
        for n in n_clicks_list
    )


# 4. Main chart + stats
@app.callback(
    Output("price-chart",    "figure"),
    Output("chart-symbol",   "children"),
    Output("chart-category", "children"),
    Output("chart-price",    "children"),
    Output("chart-change",   "children"),
    Output("chart-change",   "className"),
    Output("stats-panel",    "children"),
    Output("perf-panel",     "children"),
    Output("signals-panel",  "children"),
    Input("active-ticker",   "data"),
    Input("active-tf",       "data"),
    Input("ind-sma",  "n_clicks"),
    Input("ind-ema",  "n_clicks"),
    Input("ind-bb",   "n_clicks"),
    Input("ind-rsi",  "n_clicks"),
    Input("ind-macd", "n_clicks"),
    Input("live-timer", "n_intervals"),
)
def update_chart(ticker, tf, sma_n, ema_n, bb_n, rsi_n, macd_n, _):
    show_sma  = (sma_n  or 0) % 2 == 1
    show_ema  = (ema_n  or 0) % 2 == 1
    show_bb   = (bb_n   or 0) % 2 == 1
    show_rsi  = (rsi_n  or 0) % 2 == 1
    show_macd = (macd_n or 0) % 2 == 1

    # ── Fetch & process data ────────────────────────────────────────────────
    df  = get_ohlcv(ticker, tf)
    cat = get_category(ticker)

    if df.empty:
        fig = go.Figure()
        fig.update_layout(
            paper_bgcolor=C["bg"], plot_bgcolor=C["bg"],
            annotations=[dict(
                text=f"No data available for  {ticker}",
                x=0.5, y=0.5, xref="paper", yref="paper",
                showarrow=False, font=dict(color=C["dim"], size=14),
            )],
            margin=dict(l=0, r=0, t=0, b=0),
        )
        return fig, ticker, cat, "—", "", "chart-change-neu", [], [], []

    df    = add_indicators(df)
    quote = get_quote(ticker)

    symbol_name = TICKER_NAMES.get(ticker, ticker)

    # Price display values
    price  = quote.get("price", float(df["Close"].iloc[-1]))
    chg    = quote.get("change", 0.0)
    chgp   = quote.get("change_pct", 0.0)
    is_up  = chg >= 0
    arrow  = "▲" if is_up else "▼"

    price_str  = fmt_price(price, cat)
    chg_abs    = fmt_price(abs(chg), cat)
    chg_str    = f"{arrow} {chg_abs}  ({chgp:+.2f}%)"
    chg_class  = "chart-change-pos" if is_up else "chart-change-neg"

    # ── Build subplots ──────────────────────────────────────────────────────
    n_bottom   = int(show_rsi) + int(show_macd)
    total_rows = 2 + n_bottom

    row_heights = [0.60, 0.12]
    if show_rsi:  row_heights.append(0.14)
    if show_macd: row_heights.append(0.14)
    total = sum(row_heights)
    row_heights = [h / total for h in row_heights]

    fig = make_subplots(
        rows=total_rows, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.012,
        row_heights=row_heights,
    )

    close_s = df["Close"].squeeze()
    open_s  = df["Open"].squeeze()

    # Candlestick
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=open_s,
            high=df["High"].squeeze(),
            low=df["Low"].squeeze(),
            close=close_s,
            increasing_line_color=C["green"],
            decreasing_line_color=C["red"],
            increasing_fillcolor=C["green"],
            decreasing_fillcolor=C["red"],
            line_width=1,
            name="Price",
            showlegend=False,
        ),
        row=1, col=1,
    )

    # SMA 20 / 50
    if show_sma:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["SMA_20"].squeeze(),
            line=dict(color=C["blue"], width=1.3),
            name="SMA 20",
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["SMA_50"].squeeze(),
            line=dict(color=C["yellow"], width=1.3),
            name="SMA 50",
        ), row=1, col=1)

    # EMA 20
    if show_ema:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["EMA_20"].squeeze(),
            line=dict(color=C["purple"], width=1.2, dash="dot"),
            name="EMA 20",
        ), row=1, col=1)

    # Bollinger Bands
    if show_bb:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_Upper"].squeeze(),
            line=dict(color="rgba(77,166,255,0.4)", width=1),
            name="BB Upper", showlegend=False,
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_Lower"].squeeze(),
            line=dict(color="rgba(77,166,255,0.4)", width=1),
            fill="tonexty", fillcolor="rgba(77,166,255,0.05)",
            name="BB Lower", showlegend=False,
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_Mid"].squeeze(),
            line=dict(color="rgba(77,166,255,0.25)", width=1, dash="dash"),
            name="BB Mid", showlegend=False,
        ), row=1, col=1)

    # Volume
    vol_colors = [
        C["green"] if float(c) >= float(o) else C["red"]
        for c, o in zip(close_s, open_s)
    ]
    fig.add_trace(
        go.Bar(
            x=df.index, y=df["Volume"].squeeze(),
            marker_color=vol_colors,
            marker_opacity=0.55,
            name="Volume", showlegend=False,
        ),
        row=2, col=1,
    )

    # RSI
    cur_row = 3
    if show_rsi:
        rsi_vals = df["RSI"].squeeze()
        fig.add_trace(go.Scatter(
            x=df.index, y=rsi_vals,
            line=dict(color=C["purple"], width=1.5),
            name="RSI", showlegend=False,
        ), row=cur_row, col=1)
        # Overbought / oversold zones
        for level, color in [(70, "rgba(255,59,71,0.25)"), (30, "rgba(0,200,122,0.25)")]:
            fig.add_hline(y=level, line_color=color, line_width=1,
                          line_dash="dash", row=cur_row, col=1)
        fig.update_yaxes(
            range=[0, 100], tickvals=[20, 30, 50, 70, 80],
            title_text="RSI", title_font=dict(size=9, color=C["dim"]),
            row=cur_row, col=1,
        )
        cur_row += 1

    # MACD
    if show_macd:
        hist   = df["MACD_Hist"].squeeze()
        h_cols = [C["green"] if v >= 0 else C["red"] for v in hist]
        fig.add_trace(go.Bar(
            x=df.index, y=hist,
            marker_color=h_cols, marker_opacity=0.65,
            name="MACD Hist", showlegend=False,
        ), row=cur_row, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["MACD"].squeeze(),
            line=dict(color=C["blue"], width=1.3),
            name="MACD", showlegend=False,
        ), row=cur_row, col=1)
        fig.add_trace(go.Scatter(
            x=df.index, y=df["MACD_Signal"].squeeze(),
            line=dict(color=C["accent"], width=1.3),
            name="Signal", showlegend=False,
        ), row=cur_row, col=1)
        fig.update_yaxes(
            title_text="MACD", title_font=dict(size=9, color=C["dim"]),
            row=cur_row, col=1,
        )

    # ── Layout styling ──────────────────────────────────────────────────────
    fig.update_layout(
        autosize=True,
        paper_bgcolor=C["bg"],
        plot_bgcolor=C["bg"],
        font=dict(family="JetBrains Mono, Consolas, monospace", color=C["text"], size=11),
        margin=dict(l=5, r=5, t=5, b=5),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=10, color=C["dim"]),
            itemclick="toggle",
        ),
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="#0d1a2a", bordercolor=C["border"],
            font=dict(family="monospace", color=C["text"], size=11),
        ),
    )

    price_fmt = ",.5f" if cat == "FOREX" else ",.2f"
    for i in range(1, total_rows + 1):
        fig.update_xaxes(
            showgrid=True, gridcolor=C["grid"], zeroline=False,
            tickfont=dict(size=10, color=C["dim"]),
            showspikes=True, spikecolor=C["dim"], spikethickness=1, spikemode="across",
            row=i, col=1,
        )
        fig.update_yaxes(
            showgrid=True, gridcolor=C["grid"], zeroline=False,
            tickfont=dict(size=10, color=C["dim"]),
            side="right",
            showspikes=True, spikecolor=C["dim"], spikethickness=1,
            row=i, col=1,
        )

    # Price axis: proper decimal places
    fig.update_yaxes(tickformat=price_fmt, row=1, col=1)
    # Volume: compact
    fig.update_yaxes(tickformat=".2s", row=2, col=1)

    # ── Stats Panel ─────────────────────────────────────────────────────────
    def stat_row(label, value, color=None):
        return html.Div(
            [
                html.Span(label, className="stat-label"),
                html.Span(str(value), className="stat-value",
                          style={"color": color} if color else {}),
            ],
            className="stat-row",
        )

    stats = []
    if quote:
        stats = [
            stat_row("Last",    fmt_price(quote.get("price"), cat)),
            stat_row("Change",  fmt_price(quote.get("change"), cat),
                     C["green"] if chg >= 0 else C["red"]),
            stat_row("Chg %",   f"{chgp:+.3f}%",
                     C["green"] if chgp >= 0 else C["red"]),
            stat_row("High D",  fmt_price(quote.get("day_high"), cat)),
            stat_row("Low D",   fmt_price(quote.get("day_low"),  cat)),
            stat_row("High Y",  fmt_price(quote.get("year_high"),cat)),
            stat_row("Low Y",   fmt_price(quote.get("year_low"), cat)),
        ]

    # ── Performance Panel ───────────────────────────────────────────────────
    perf_data = []
    now = df.index[-1]
    for label, days in [("1W", 7), ("1M", 30), ("3M", 90), ("6M", 180), ("1Y", 365)]:
        target = now - timedelta(days=days)
        mask   = df.index <= target
        if mask.any():
            old  = float(close_s[mask].iloc[-1])
            curr = float(close_s.iloc[-1])
            r    = (curr - old) / old * 100 if old else 0
            perf_data.append(
                stat_row(label, f"{r:+.2f}%", C["green"] if r >= 0 else C["red"])
            )

    # ── Signals Panel (simple rule-based) ───────────────────────────────────
    signals = []
    try:
        last_rsi  = float(df["RSI"].iloc[-1]) if "RSI" in df else None
        last_macd = float(df["MACD"].iloc[-1])
        last_sig  = float(df["MACD_Signal"].iloc[-1])
        last_cl   = float(close_s.iloc[-1])
        sma20     = float(df["SMA_20"].iloc[-1])
        sma50     = float(df["SMA_50"].iloc[-1])

        def signal_row(label, value, col):
            return stat_row(label, value, col)

        if last_rsi:
            if last_rsi > 70:
                signals.append(signal_row("RSI", "Overbought", C["red"]))
            elif last_rsi < 30:
                signals.append(signal_row("RSI", "Oversold",   C["green"]))
            else:
                signals.append(signal_row("RSI", f"Neutral ({last_rsi:.1f})", C["dim"]))

        macd_cross = "Bullish ✓" if last_macd > last_sig else "Bearish ✗"
        signals.append(signal_row("MACD", macd_cross,
                                  C["green"] if last_macd > last_sig else C["red"]))

        trend = "Uptrend ✓" if sma20 > sma50 else "Downtrend ✗"
        signals.append(signal_row("Trend", trend,
                                  C["green"] if sma20 > sma50 else C["red"]))

        above_sma = "Above ✓" if last_cl > sma20 else "Below ✗"
        signals.append(signal_row("vs SMA20", above_sma,
                                  C["green"] if last_cl > sma20 else C["red"]))
    except Exception:
        pass

    return (
        fig, symbol_name, cat,
        price_str, chg_str, chg_class,
        stats, perf_data, signals,
    )


# 5. Watchlist live prices
@app.callback(
    Output({"type": "wl-price", "ticker": ALL}, "children"),
    Output({"type": "wl-chg",   "ticker": ALL}, "children"),
    Output({"type": "wl-chg",   "ticker": ALL}, "className"),
    Input("live-timer",    "n_intervals"),
    Input("active-ticker", "data"),
    State({"type": "wl-row", "ticker": ALL}, "id"),
)
def refresh_watchlist(_, _ticker, ids):
    prices, changes, classes = [], [], []
    for item in ids:
        t = item["ticker"]
        q = get_quote(t)
        cat = get_category(t)
        if q:
            p    = q.get("price", 0)
            chgp = q.get("change_pct", 0)
            prices.append(fmt_price(p, cat))
            changes.append(f"{chgp:+.2f}%")
            classes.append("wl-chg-pos" if chgp >= 0 else "wl-chg-neg")
        else:
            prices.append("—")
            changes.append("")
            classes.append("wl-chg-neu")
    return prices, changes, classes


# ─── Entry Point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*60)
    print("  OCHUGI HOLDINGS — MARKET TERMINAL")
    print("  Starting web server at  http://localhost:8050")
    print("="*60 + "\n")
    app.run(debug=False, host="0.0.0.0", port=8050)
