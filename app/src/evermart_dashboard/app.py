"""Entry point de la app Plotly Dash · EverMart Online · Global Insights Analytics."""

from __future__ import annotations

import os

from pathlib import Path

import dash
from dash import Dash, dcc, html

from evermart_dashboard import theme

# Resolver carpeta de páginas absoluta (el paquete vive en site-packages, no en cwd)
_PAGES_FOLDER = str(Path(__file__).parent / "pages")

app = Dash(
    __name__,
    use_pages=True,
    pages_folder=_PAGES_FOLDER,
    title="EverMart Online · Global Insights Analytics",
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
    ],
)
server = app.server  # para gunicorn en deploy


def _nav():
    ordered = sorted(dash.page_registry.values(), key=lambda p: p.get("order", 99))
    links = []
    for page in ordered:
        links.append(
            dcc.Link(
                page["name"],
                href=page["relative_path"],
                style={
                    "padding": "10px 18px",
                    "color": "white",
                    "textDecoration": "none",
                    "fontSize": "14px",
                    "fontWeight": 500,
                    "borderRadius": "6px",
                },
                className="nav-link",
            )
        )
    return html.Nav(
        style={
            "background": theme.PRIMARY,
            "padding": "12px 32px",
            "display": "flex",
            "gap": "6px",
            "alignItems": "center",
            "boxShadow": "0 2px 6px rgba(0,0,0,0.08)",
        },
        children=[
            html.Div(
                "📊 EverMart",
                style={
                    "color": "white",
                    "fontWeight": 700,
                    "fontSize": "18px",
                    "marginRight": "24px",
                },
            ),
            *links,
        ],
    )


app.layout = html.Div(
    style={"background": theme.BG, "minHeight": "100vh", "fontFamily": "Inter, system-ui, sans-serif"},
    children=[
        _nav(),
        dash.page_container,
        html.Footer(
            style={
                "textAlign": "center",
                "padding": "24px",
                "color": theme.MUTED,
                "fontSize": "12px",
                "marginTop": "40px",
            },
            children=[
                "Trabajo Final · Visualización Avanzada de Datos C2 · U de Cataluña · 2026",
                html.Br(),
                "Jhon Alexander Mosquera Vanegas · Jhon Alexis Santa Barrero · Jorge Andres Gualdron Garcia · Maria Alejandra Salazar Henao",
            ],
        ),
    ],
)


def main() -> None:
    port = int(os.environ.get("PORT", 8050))
    debug = os.environ.get("DASH_DEBUG", "true").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)


if __name__ == "__main__":
    main()
