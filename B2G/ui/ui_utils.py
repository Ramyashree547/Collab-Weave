"""
UI Utilities for the Collaboration Orchestration Platform.

This module provides reusable UI components and styling utilities:
- Status badges with consistent color coding
- Formatted display helpers
- Common UI patterns

Requirements: 10.5, 10.6
"""

import streamlit as st


def render_status_badge(status: str, size: str = "medium") -> None:
    """
    Render a color-coded status badge.
    
    Args:
        status: Status string (Reported, Coordinating, Fund Requested, Funded, Resolved)
        size: Badge size (small, medium, large)
        
    Requirements: 10.5
    """
    # Define status colors and icons
    status_config = {
        "Reported": {"color": "#3498db", "icon": "🔵", "bg": "#e3f2fd"},
        "Coordinating": {"color": "#f39c12", "icon": "🟡", "bg": "#fff3e0"},
        "Fund Requested": {"color": "#e67e22", "icon": "🟠", "bg": "#ffe0b2"},
        "Funded": {"color": "#27ae60", "icon": "🟢", "bg": "#e8f5e9"},
        "Resolved": {"color": "#2ecc71", "icon": "✅", "bg": "#c8e6c9"},
        "Pending": {"color": "#f39c12", "icon": "🟡", "bg": "#fff3e0"},
        "Approved": {"color": "#27ae60", "icon": "🟢", "bg": "#e8f5e9"},
        "Rejected": {"color": "#e74c3c", "icon": "🔴", "bg": "#ffebee"}
    }
    
    config = status_config.get(status, {"color": "#95a5a6", "icon": "⚪", "bg": "#f5f5f5"})
    
    # Size configurations
    size_config = {
        "small": {"font": "0.85rem", "padding": "0.2rem 0.5rem"},
        "medium": {"font": "0.95rem", "padding": "0.3rem 0.7rem"},
        "large": {"font": "1.1rem", "padding": "0.4rem 0.9rem"}
    }
    
    size_style = size_config.get(size, size_config["medium"])
    
    # Render badge with custom styling
    st.markdown(
        f"""
        <div style="
            display: inline-block;
            background-color: {config['bg']};
            color: {config['color']};
            padding: {size_style['padding']};
            border-radius: 12px;
            font-size: {size_style['font']};
            font-weight: 600;
            border: 1px solid {config['color']};
            margin: 0.2rem 0;
        ">
            {config['icon']} {status}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_urgency_badge(urgency: str) -> None:
    """
    Render a color-coded urgency badge.
    
    Args:
        urgency: Urgency level (Low, Medium, High, Critical)
        
    Requirements: 10.5
    """
    urgency_config = {
        "Low": {"color": "#27ae60", "bg": "#e8f5e9"},
        "Medium": {"color": "#f39c12", "bg": "#fff3e0"},
        "High": {"color": "#e67e22", "bg": "#ffe0b2"},
        "Critical": {"color": "#e74c3c", "bg": "#ffebee"}
    }
    
    config = urgency_config.get(urgency, {"color": "#95a5a6", "bg": "#f5f5f5"})
    
    st.markdown(
        f"""
        <div style="
            display: inline-block;
            background-color: {config['bg']};
            color: {config['color']};
            padding: 0.3rem 0.7rem;
            border-radius: 12px;
            font-size: 0.95rem;
            font-weight: 600;
            border: 1px solid {config['color']};
        ">
            {urgency}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_info_card(title: str, value: str, icon: str = "📊") -> None:
    """
    Render an information card with consistent styling.
    
    Args:
        title: Card title
        value: Card value/content
        icon: Icon to display
        
    Requirements: 10.6
    """
    st.markdown(
        f"""
        <div style="
            background-color: #f8f9fa;
            padding: 1rem;
            border-radius: 8px;
            border-left: 4px solid #3498db;
            margin: 0.5rem 0;
        ">
            <div style="color: #7f8c8d; font-size: 0.85rem; margin-bottom: 0.3rem;">
                {icon} {title}
            </div>
            <div style="color: #2c3e50; font-size: 1.1rem; font-weight: 600;">
                {value}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_section_header(title: str, icon: str = "") -> None:
    """
    Render a consistent section header.
    
    Args:
        title: Section title
        icon: Optional icon
        
    Requirements: 10.6
    """
    icon_text = f"{icon} " if icon else ""
    st.markdown(
        f"""
        <div style="
            margin: 1.5rem 0 1rem 0;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid #e0e0e0;
        ">
            <h3 style="margin: 0; color: #2c3e50;">
                {icon_text}{title}
            </h3>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_card_container(content_func, border_color: str = "#e0e0e0"):
    """
    Render a card container with consistent styling.
    
    Args:
        content_func: Function to render card content
        border_color: Border color for the card
        
    Requirements: 10.6
    """
    st.markdown(
        f"""
        <div style="
            background-color: white;
            padding: 1.5rem;
            border-radius: 8px;
            border: 1px solid {border_color};
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            margin: 1rem 0;
        ">
        """,
        unsafe_allow_html=True
    )
    content_func()
    st.markdown("</div>", unsafe_allow_html=True)


def add_spacing(size: str = "medium") -> None:
    """
    Add consistent vertical spacing.
    
    Args:
        size: Spacing size (small, medium, large)
        
    Requirements: 10.6
    """
    spacing = {
        "small": "0.5rem",
        "medium": "1rem",
        "large": "2rem"
    }
    
    height = spacing.get(size, spacing["medium"])
    st.markdown(f'<div style="height: {height};"></div>', unsafe_allow_html=True)
