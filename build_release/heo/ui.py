
from __future__ import annotations

from typing import Any, Dict, List

import streamlit as st
from pathlib import Path


def apply_page_config() -> None:
    st.set_page_config(
        page_title="HEO System",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def render_header(settings: Dict[str, Any]) -> None:
    logo_path = settings.get("logo_path") or "assets/logo.png"

    col_logo, col_title = st.columns([1, 4])
    with col_logo:
        if Path(logo_path).exists():
            st.image(logo_path, width=80)
    with col_title:
        st.title(settings.get("company_name", "HEO System"))
        st.caption("Invoice & Quotation Management")
    st.divider()


def sidebar_menu() -> str:
    with st.sidebar:
        st.header("HEO System")
        page = st.radio(
            "Navigation",
            ["Dashboard", "Products", "Clients", "Create Invoice", "Invoices", "Settings"],
        )
        st.markdown("---")
        st.caption("Streamlit Edition")
    return page


def metric_cards(metrics: List[Dict[str, Any]]) -> None:
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            st.metric(label=m["label"], value=m["value"], help=m.get("help"))
