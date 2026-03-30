#!/usr/bin/env python3
# tui.py — Bloomberg Terminal TUI (quick quotes + watchlist)
# Run: python tui.py
# For full charts, run: python app.py → http://localhost:8050

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, DataTable, Input, Label, Static
from textual.containers import Vertical
from textual.binding import Binding
from rich.text import Text
import sys

try:
    from data_fetcher import (
        get_quote, get_category, fmt_price,
        FOREX_PAIRS, CRYPTO, COMMODITIES,
        TICKER_NAMES, ALL_TICKERS,
    )
except ImportError:
    print("Error: run from the bloomberg/ directory.")
    sys.exit(1)


CATEGORIES = [
    ("FOREX",       FOREX_PAIRS),
    ("CRYPTO",      CRYPTO),
    ("COMMODITIES", COMMODITIES),
]


class QuoteTable(Static):
    """Live watchlist table."""

    DEFAULT_CSS = """
    QuoteTable {
        height: 1fr;
        border: solid #162032;
    }
    DataTable {
        height: 1fr;
        background: #080d14;
    }
    DataTable > .datatable--header {
        background: #030608;
        color: #ff6600;
        text-style: bold;
    }
    DataTable > .datatable--cursor {
        background: #162032;
        color: #c8d6e5;
    }
    DataTable > .datatable--header-cursor {
        background: #162032;
    }
    """

    def compose(self) -> ComposeResult:
        yield DataTable(id="main-table", zebra_stripes=True, cursor_type="row")

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("CATEGORY", "NAME", "TICKER", "PRICE", "CHANGE", "CHG %")
        self.populate()

    def populate(self) -> None:
        table = self.query_one(DataTable)
        table.clear()
        for cat_name, pairs in CATEGORIES:
            for name, ticker in pairs.items():
                q = get_quote(ticker)
                if q:
                    price = q.get("price", 0)
                    chg   = q.get("change", 0)
                    chgp  = q.get("change_pct", 0)
                    cat   = get_category(ticker)
                    color = "green" if chg >= 0 else "red"
                    arrow = "▲" if chg >= 0 else "▼"

                    p_fmt  = f"{price:,.5f}" if cat == "FOREX" else f"{price:,.2f}"
                    c_fmt  = f"{chg:+,.5f}"  if cat == "FOREX" else f"{chg:+,.2f}"
                    cp_fmt = f"{chgp:+.2f}%"

                    table.add_row(
                        Text(cat_name,          style="dim"),
                        Text(name,              style="bold white"),
                        Text(ticker,            style="cyan"),
                        Text(p_fmt,             style="white"),
                        Text(f"{arrow} {c_fmt}",style=color),
                        Text(cp_fmt,            style=color),
                        key=ticker,
                    )
                else:
                    table.add_row(
                        Text(cat_name, style="dim"),
                        Text(name,     style="bold white"),
                        Text(ticker,   style="cyan"),
                        Text("—",      style="dim"),
                        Text("—",      style="dim"),
                        Text("—",      style="dim"),
                        key=ticker,
                    )

    def refresh_data(self) -> None:
        self.populate()


class BloombergTUI(App):

    CSS = """
    Screen {
        background: #050a0f;
        color: #c8d6e5;
    }
    Header {
        background: #030608;
        color: #ff6600;
        border-bottom: solid #ff6600;
    }
    Footer {
        background: #030608;
        color: #4a5a6a;
    }
    #banner {
        color: #ff6600;
        text-align: center;
        padding: 1 2;
        text-style: bold;
        background: #030608;
        border-bottom: solid #162032;
    }
    #subtitle {
        color: #4a5a6a;
        text-align: center;
        padding: 0 2 1 2;
        background: #030608;
        border-bottom: solid #162032;
    }
    #search-wrap {
        padding: 1 2;
        background: #080d14;
        border-bottom: solid #162032;
    }
    #search-label {
        color: #4a5a6a;
        margin-bottom: 1;
    }
    #ticker-input {
        background: #0a1520;
        border: tall #162032;
        color: #c8d6e5;
    }
    #ticker-input:focus {
        border: tall #ff6600;
    }
    #result-box {
        padding: 0 2;
        height: 3;
        background: #080d14;
        border-bottom: solid #162032;
    }
    """

    TITLE    = "Ochugi Holdings  —  Market Terminal"
    BINDINGS = [
        Binding("r", "refresh",  "Refresh"),
        Binding("q", "quit",     "Quit"),
        Binding("?", "help",     "Help"),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Label("▌ OCHUGI HOLDINGS  MARKET TERMINAL", id="banner")
        yield Label(
            "Live quotes for Forex · Crypto · Commodities  |  For charts: python app.py → localhost:8050",
            id="subtitle",
        )
        yield Vertical(
            Label("⌕ Lookup any ticker (EURUSD=X · BTC-USD · GC=F · USDKES=X):", id="search-label"),
            Input(placeholder="Type ticker and press Enter...", id="ticker-input"),
            id="search-wrap",
        )
        yield Label("", id="result-box")
        yield QuoteTable()
        yield Footer()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        ticker = event.value.strip().upper()
        if not ticker:
            return
        result_box = self.query_one("#result-box", Label)
        q = get_quote(ticker)
        if q:
            price = q.get("price", 0)
            chg   = q.get("change", 0)
            chgp  = q.get("change_pct", 0)
            cat   = get_category(ticker)
            name  = TICKER_NAMES.get(ticker, ticker)
            arrow = "▲" if chg >= 0 else "▼"
            color = "green" if chg >= 0 else "red"

            p_str = f"{price:,.5f}" if cat == "FOREX" else f"{price:,.2f}"
            c_str = f"{chg:+,.5f}"  if cat == "FOREX" else f"{chg:+,.2f}"

            result_box.update(
                Text.from_markup(
                    f"[bold]{name}[/bold]  [{color}]{p_str}[/{color}]  "
                    f"[{color}]{arrow} {c_str}  ({chgp:+.2f}%)[/{color}]"
                )
            )
            self.notify(
                f"{name}: {p_str}  {arrow} {chgp:+.2f}%",
                title="Quote",
                severity="information",
            )
        else:
            result_box.update(Text.from_markup(f"[red]No data found for '{ticker}'[/red]"))
            self.notify(f"No data for '{ticker}'", title="Not Found", severity="warning")

        self.query_one("#ticker-input", Input).clear()

    def action_refresh(self) -> None:
        self.query_one(QuoteTable).refresh_data()
        self.notify("Watchlist refreshed", title="↻ Refresh", severity="information")

    def action_help(self) -> None:
        self.notify(
            "R: Refresh  |  Q: Quit  |  Type ticker + Enter for quote\n"
            "For full charts: python app.py → http://localhost:8050",
            title="Help",
            severity="information",
            timeout=8,
        )


if __name__ == "__main__":
    BloombergTUI().run()
