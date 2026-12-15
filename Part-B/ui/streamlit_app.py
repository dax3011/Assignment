"""Streamlit web interface for Brew Buddy — Premium Coffee AI Assistant."""

from __future__ import annotations

import html
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import optimized
from app.config import (
    _PLACEHOLDER_KEYS,
    DEFAULT_MODELS,
    PROJECT_ROOT as CONFIG_ROOT,
    ConfigurationError,
    MissingAPIKeyError,
    Settings,
    load_settings,
)
from app.history import ChatHistoryStore, DEFAULT_DB_PATH
from app.kb_loader import KnowledgeBaseError, get_kb_entries
from app.llm import LLMAPIError

WELCOME_SUGGESTIONS: tuple[tuple[str, str], ...] = (
    ("☕", "How do I make cold brew at home?"),
    ("🫘", "How should I store coffee beans?"),
    ("⚡", "How much caffeine is in cold brew?"),
    ("📦", "Help me with my coffee order."),
)

_DAILY_BREW_LOGO_SVG = (
    '<svg width="38" height="38" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<rect x="4" y="4" width="56" height="56" rx="16" fill="#1F5E4B" stroke="#D6AD60" stroke-width="2.2"/>'
    '<path d="M24 21C24 17 28 15 28 11" stroke="#D6AD60" stroke-width="2.5" stroke-linecap="round"/>'
    '<path d="M32 20C32 16 36 14 36 10" stroke="#D6AD60" stroke-width="2.5" stroke-linecap="round"/>'
    '<path d="M40 21C40 17 43 15 43 12" stroke="#D6AD60" stroke-width="2.5" stroke-linecap="round"/>'
    '<path d="M18 27H44V36C44 43.18 38.18 49 31 49C23.82 49 18 43.18 18 36V27Z" fill="#F7F6F0"/>'
    '<ellipse cx="31" cy="27" rx="13" ry="3.8" fill="#FFFFFF"/>'
    '<ellipse cx="31" cy="27.2" rx="10" ry="2.4" fill="#174C3C"/>'
    '<path d="M44 30H47C49.76 30 52 32.24 52 35C52 37.76 49.76 40 47 40H43.5" stroke="#F7F6F0" stroke-width="3.2" stroke-linecap="round"/>'
    "</svg>"
)

_BREW_BUDDY_AVATAR_SVG = (
    '<svg width="42" height="42" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<circle cx="24" cy="24" r="21.5" fill="#174C3C" stroke="#D6AD60" stroke-width="2.2"/>'
    '<circle cx="24" cy="24" r="14.5" fill="#F7F6F0"/>'
    '<path d="M17.5 21.5H30.5V26.2C30.5 29.79 27.59 32.7 24 32.7C20.41 32.7 17.5 29.79 17.5 26.2V21.5Z" fill="#174C3C"/>'
    '<path d="M30.5 23H32.2C33.58 23 34.7 24.12 34.7 25.5C34.7 26.88 33.58 28 32.2 28H30.2" stroke="#174C3C" stroke-width="2" stroke-linecap="round"/>'
    '<path d="M21 18.2C21 16.5 22.4 15.6 22.4 14" stroke="#D6AD60" stroke-width="1.9" stroke-linecap="round"/>'
    '<path d="M25.5 18.2C25.5 16.5 26.9 15.6 26.9 14" stroke="#D6AD60" stroke-width="1.9" stroke-linecap="round"/>'
    '<circle cx="38" cy="38" r="5.2" fill="#22C55E" stroke="#F7F6F0" stroke-width="2"/>'
    "</svg>"
)

_WELCOME_CUP_SVG = (
    '<svg width="78" height="78" viewBox="0 0 76 76" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<circle cx="38" cy="38" r="35" fill="#174C3C" stroke="#D6AD60" stroke-width="2.4"/>'
    '<circle cx="38" cy="38" r="29" fill="#1F5E4B" stroke="rgba(214, 173, 96, 0.35)" stroke-width="1.2"/>'
    '<path d="M28 24C28 20.5 31.5 18.5 31.5 15" stroke="#D6AD60" stroke-width="2.5" stroke-linecap="round"/>'
    '<path d="M37 23C37 19.5 40.5 17.5 40.5 13.5" stroke="#D6AD60" stroke-width="2.5" stroke-linecap="round"/>'
    '<path d="M46 24C46 20.5 48.5 18.5 48.5 15.5" stroke="#D6AD60" stroke-width="2.5" stroke-linecap="round"/>'
    '<path d="M22 31H50V40C50 47.18 44.18 53 37 53H35C27.82 53 22 47.18 22 40V31Z" fill="#F7F6F0"/>'
    '<ellipse cx="36" cy="31.2" rx="10.8" ry="2.5" fill="#D6AD60"/>'
    '<path d="M50 34H53.5C55.99 34 58 36.01 58 38.5C58 40.99 55.99 43 53.5 43H50" stroke="#F7F6F0" stroke-width="3.2" stroke-linecap="round"/>'
    "</svg>"
)

CUSTOM_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root {
--forest-primary: #174C3C;
--forest-deep: #113A2E;
--forest-surface: #1F5E4B;
--sage-secondary: #8FAF9A;
--sage-light: #E7F0E9;
--ivory-bg: #F7F6F0;
--surface-white: #FFFFFF;
--gold-accent: #D6AD60;
--gold-hover: #C89B49;
--text-primary: #252B28;
--text-muted: #777F79;
--border-subtle: #E2E7E2;
--border-sage: #C6D6CB;
--success: #22C55E;
--shadow-xs: 0 2px 6px rgba(23, 76, 60, 0.04);
--shadow-soft: 0 8px 24px rgba(23, 76, 60, 0.06);
--shadow-card: 0 14px 36px rgba(23, 76, 60, 0.08);
--radius-sm: 10px;
--radius-md: 14px;
--radius-lg: 18px;
--radius-xl: 24px;
}
html, body, .stApp {
background-color: var(--ivory-bg);
background-image:
  radial-gradient(circle at 88% 6%, rgba(143, 175, 154, 0.16) 0%, transparent 40%),
  radial-gradient(circle at 8% 92%, rgba(214, 173, 96, 0.11) 0%, transparent 38%);
color: var(--text-primary);
font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
overflow-x: hidden;
scroll-behavior: smooth;
-webkit-font-smoothing: antialiased;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp p, .stApp li, .stApp label,
.stApp input, .stApp textarea, .stApp button {
font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}
[data-testid="stIconMaterial"],
.material-symbols-rounded {
font-family: 'Material Symbols Rounded' !important;
}
header[data-testid="stHeader"],
div[data-testid="stToolbar"] {
background-color: transparent !important;
border: none !important;
box-shadow: none !important;
}
div[data-testid="stToolbarActions"],
div[data-testid="stAppDeployButton"],
div[data-testid="stMainMenu"],
#MainMenu {
display: none !important;
}
button[data-testid="stExpandSidebarButton"] {
display: inline-flex !important;
visibility: visible !important;
opacity: 1 !important;
color: var(--forest-primary) !important;
background-color: var(--surface-white) !important;
border: 1px solid var(--border-sage) !important;
border-radius: 11px !important;
padding: 0.28rem 0.5rem !important;
box-shadow: var(--shadow-xs) !important;
transition: all 0.2s ease !important;
}
button[data-testid="stExpandSidebarButton"] span,
button[data-testid="stExpandSidebarButton"] svg {
color: var(--forest-primary) !important;
fill: var(--forest-primary) !important;
}
button[data-testid="stExpandSidebarButton"]:hover {
background-color: var(--forest-primary) !important;
border-color: var(--forest-primary) !important;
color: var(--ivory-bg) !important;
transform: translateY(-1px);
box-shadow: var(--shadow-soft) !important;
}
button[data-testid="stExpandSidebarButton"]:hover span,
button[data-testid="stExpandSidebarButton"]:hover svg {
color: var(--ivory-bg) !important;
fill: var(--ivory-bg) !important;
}
.block-container {
padding-top: 0.85rem;
padding-bottom: 6.5rem;
max-width: 920px;
}
section[data-testid="stSidebar"] {
background: linear-gradient(180deg, #174C3C 0%, #113A2E 100%) !important;
color: #F7F6F0 !important;
border-right: 1px solid rgba(143, 175, 154, 0.22) !important;
transition: width 0.25s cubic-bezier(0.22, 1, 0.36, 1), transform 0.25s ease;
}
section[data-testid="stSidebar"] > div:first-child {
padding: 0.9rem 0.8rem 0.8rem 0.8rem;
display: flex;
flex-direction: column;
}
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
gap: 0.55rem !important;
}
section[data-testid="stSidebar"] button[data-testid="stBaseButton-headerNoPadding"],
section[data-testid="stSidebar"] button[kind="headerNoPadding"] {
color: #F7F6F0 !important;
border-radius: 10px !important;
}
section[data-testid="stSidebar"] button[data-testid="stBaseButton-headerNoPadding"]:hover {
background-color: rgba(255, 255, 255, 0.1) !important;
}
section[data-testid="stSidebar"] button[data-testid="stBaseButton-headerNoPadding"] svg {
fill: #F7F6F0 !important;
color: #F7F6F0 !important;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] li,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] summary {
color: #F7F6F0 !important;
}
section[data-testid="stSidebar"] div[data-testid="stCaptionContainer"] p {
color: #B9CFC1 !important;
font-size: 0.81rem !important;
}
.sidebar-top-brand {
display: flex;
align-items: center;
gap: 0.72rem;
padding: 0.15rem 0.2rem 0.85rem 0.2rem;
border-bottom: 1px solid rgba(143, 175, 154, 0.22);
margin-bottom: 0.25rem;
}
.sidebar-brand-name {
font-size: 1.15rem;
font-weight: 700;
letter-spacing: -0.02em;
color: #F7F6F0;
line-height: 1.15;
}
.sidebar-brand-sub {
font-size: 0.72rem;
color: #D6AD60;
font-weight: 600;
letter-spacing: 0.03em;
margin-top: 0.12rem;
}
.sidebar-nav-section-title {
font-size: 0.68rem;
font-weight: 700;
text-transform: uppercase;
letter-spacing: 0.08em;
color: #8FAF9A !important;
margin: 0.35rem 0 0.05rem 0.2rem;
}
.history-group-label {
font-size: 0.68rem;
font-weight: 700;
text-transform: uppercase;
letter-spacing: 0.08em;
color: #8FAF9A !important;
margin: 0.45rem 0 0.12rem 0.25rem;
}
.st-key-sidebar_history_scroll {
max-height: calc(100vh - 385px);
min-height: 120px;
overflow-y: auto !important;
overflow-x: hidden !important;
padding: 2px 4px 2px 0;
margin: 0;
}
.st-key-sidebar_history_scroll::-webkit-scrollbar {
width: 5px;
}
.st-key-sidebar_history_scroll::-webkit-scrollbar-track {
background: rgba(247, 246, 240, 0.06);
border-radius: 999px;
}
.st-key-sidebar_history_scroll::-webkit-scrollbar-thumb {
background: rgba(214, 173, 96, 0.48);
border-radius: 999px;
}
.st-key-sidebar_history_scroll [data-testid="stVerticalBlock"] {
gap: 6px !important;
}
.st-key-sidebar_history_scroll div[data-testid="stHorizontalBlock"] {
flex-wrap: nowrap !important;
align-items: center !important;
gap: 4px !important;
margin: 0 !important;
padding: 0 !important;
min-height: 42px !important;
}
.sidebar-kb-summary {
display: flex;
align-items: center;
justify-content: space-between;
gap: 0.5rem;
padding: 0.52rem 0.7rem;
border-radius: 11px;
background-color: rgba(17, 58, 46, 0.75);
border: 1px solid rgba(143, 175, 154, 0.22);
margin-top: 0.25rem;
}
.sidebar-kb-label {
font-size: 0.73rem;
font-weight: 500;
color: #C7DBCE !important;
}
.sidebar-kb-pill {
font-size: 0.69rem;
font-weight: 700;
color: #174C3C !important;
background-color: #D6AD60;
padding: 0.14rem 0.5rem;
border-radius: 999px;
white-space: nowrap;
}
.sidebar-profile-card {
display: flex;
align-items: center;
gap: 0.68rem;
padding: 0.62rem 0.7rem;
margin-top: 0.25rem;
margin-bottom: 0.15rem;
border-radius: 13px;
background-color: #113A2E;
border: 1px solid rgba(143, 175, 154, 0.26);
box-shadow: 0 4px 12px rgba(0, 0, 0, 0.14);
transition: border-color 0.18s ease, background-color 0.18s ease;
}
.sidebar-profile-card:hover {
border-color: rgba(214, 173, 96, 0.55);
background-color: #144335;
}
.sidebar-profile-avatar {
position: relative;
width: 34px;
height: 34px;
border-radius: 10px;
background: linear-gradient(135deg, #D6AD60 0%, #C09341 100%);
color: #174C3C;
font-weight: 800;
font-size: 0.78rem;
letter-spacing: -0.02em;
display: flex;
align-items: center;
justify-content: center;
flex-shrink: 0;
}
.sidebar-profile-dot {
position: absolute;
bottom: -2px;
right: -2px;
width: 9px;
height: 9px;
border-radius: 50%;
background-color: #22C55E;
border: 2px solid #113A2E;
}
.sidebar-profile-name {
font-size: 0.82rem;
font-weight: 600;
color: #F7F6F0 !important;
line-height: 1.2;
}
.sidebar-profile-role {
font-size: 0.71rem;
color: #8FAF9A !important;
margin-top: 0.08rem;
}
section[data-testid="stSidebar"] div[data-testid="stTextInput"] input {
background-color: #113A2E !important;
color: #F7F6F0 !important;
border: 1px solid rgba(143, 175, 154, 0.28) !important;
border-radius: 11px !important;
font-size: 0.84rem !important;
min-height: 38px !important;
padding-left: 0.8rem !important;
transition: border-color 0.18s ease, box-shadow 0.18s ease, background-color 0.18s ease;
}
section[data-testid="stSidebar"] div[data-testid="stTextInput"] input:focus {
background-color: #0E3126 !important;
border-color: #D6AD60 !important;
box-shadow: 0 0 0 2.5px rgba(214, 173, 96, 0.26) !important;
}
section[data-testid="stSidebar"] div[data-testid="stTextInput"] input::placeholder {
color: #9BB8A6 !important;
opacity: 0.88 !important;
}
.st-key-new_chat_btn button,
.st-key-new_chat_btn button[data-testid="stBaseButton-primary"],
.st-key-new_chat_btn button[kind="primary"] {
background: linear-gradient(135deg, #D6AD60 0%, #C69A48 100%) !important;
color: #174C3C !important;
border: none !important;
border-radius: 12px !important;
font-weight: 700 !important;
font-size: 0.89rem !important;
min-height: 44px !important;
height: 44px !important;
padding: 0 0.9rem !important;
display: flex !important;
align-items: center !important;
justify-content: center !important;
box-shadow: 0 4px 14px rgba(0, 0, 0, 0.18) !important;
transition: transform 0.16s ease, filter 0.16s ease, box-shadow 0.16s ease !important;
}
.st-key-new_chat_btn button:hover {
transform: translateY(-1px);
filter: brightness(1.05);
box-shadow: 0 6px 18px rgba(0, 0, 0, 0.24) !important;
}
.st-key-new_chat_btn button p,
.st-key-new_chat_btn button span,
.st-key-new_chat_btn button div[data-testid="stMarkdownContainer"] {
color: #174C3C !important;
font-size: 0.89rem !important;
font-weight: 700 !important;
opacity: 1 !important;
margin: 0 !important;
}
.st-key-sidebar_history_scroll button[data-testid="stBaseButton-secondary"],
.st-key-sidebar_history_scroll button[kind="secondary"] {
background-color: rgba(255, 255, 255, 0.03) !important;
background-image: none !important;
color: #F7F6F0 !important;
border: 1px solid rgba(143, 175, 154, 0.12) !important;
border-radius: 10px !important;
min-height: 42px !important;
height: 42px !important;
padding: 0 0.72rem !important;
display: flex !important;
align-items: center !important;
justify-content: flex-start !important;
text-align: left !important;
opacity: 1 !important;
transition: background-color 0.16s ease, border-color 0.16s ease, transform 0.14s ease !important;
}
.st-key-sidebar_history_scroll button[data-testid="stBaseButton-secondary"]:hover,
.st-key-sidebar_history_scroll button[kind="secondary"]:hover {
background-color: #1F5E4B !important;
border-color: rgba(143, 175, 154, 0.35) !important;
color: #FFFFFF !important;
transform: translateX(2px);
}
.st-key-sidebar_history_scroll button[data-testid="stBaseButton-primary"],
.st-key-sidebar_history_scroll button[kind="primary"] {
background-color: #1F5E4B !important;
background-image: none !important;
color: #FFFFFF !important;
border: 1px solid rgba(214, 173, 96, 0.48) !important;
border-left: 3.5px solid #D6AD60 !important;
border-radius: 10px !important;
min-height: 42px !important;
height: 42px !important;
padding: 0 0.72rem !important;
display: flex !important;
align-items: center !important;
justify-content: flex-start !important;
text-align: left !important;
opacity: 1 !important;
box-shadow: 0 2px 10px rgba(0, 0, 0, 0.14) !important;
}
.st-key-sidebar_history_scroll button p,
.st-key-sidebar_history_scroll button span,
.st-key-sidebar_history_scroll button div[data-testid="stMarkdownContainer"] {
color: #F7F6F0 !important;
opacity: 1 !important;
font-size: 0.85rem !important;
font-weight: 500 !important;
line-height: 1.35 !important;
margin: 0 !important;
width: 100% !important;
text-align: left !important;
overflow: hidden !important;
text-overflow: ellipsis !important;
white-space: nowrap !important;
display: block !important;
}
.st-key-sidebar_history_scroll button[kind="primary"] p,
.st-key-sidebar_history_scroll button[data-testid="stBaseButton-primary"] p {
font-weight: 600 !important;
color: #FFFFFF !important;
}
.st-key-clear_all_ask_btn button,
.st-key-confirm_clear_all_btn button,
.st-key-cancel_clear_all_btn button {
background-color: #113A2E !important;
background-image: none !important;
color: #F7F6F0 !important;
border: 1px solid rgba(143, 175, 154, 0.25) !important;
border-radius: 10px !important;
min-height: 39px !important;
padding: 0.36rem 0.7rem !important;
font-size: 0.82rem !important;
display: flex !important;
align-items: center !important;
justify-content: center !important;
opacity: 1 !important;
transition: background-color 0.16s ease, border-color 0.16s ease !important;
}
.st-key-clear_all_ask_btn button p,
.st-key-confirm_clear_all_btn button p,
.st-key-cancel_clear_all_btn button p,
.st-key-clear_all_ask_btn button span,
.st-key-confirm_clear_all_btn button span,
.st-key-cancel_clear_all_btn button span {
color: #F7F6F0 !important;
opacity: 1 !important;
font-size: 0.82rem !important;
font-weight: 600 !important;
margin: 0 !important;
}
.st-key-clear_all_ask_btn button:hover,
.st-key-confirm_clear_all_btn button:hover,
.st-key-cancel_clear_all_btn button:hover {
background-color: #1F5E4B !important;
border-color: #D6AD60 !important;
}
.st-key-sidebar_history_scroll div[data-testid="stPopover"] {
opacity: 0;
transition: opacity 0.16s ease;
}
.st-key-sidebar_history_scroll div[data-testid="stHorizontalBlock"]:hover div[data-testid="stPopover"],
.st-key-sidebar_history_scroll div[data-testid="stHorizontalBlock"]:focus-within div[data-testid="stPopover"],
.st-key-sidebar_history_scroll div[data-testid="stHorizontalBlock"]:has(button[kind="primary"]) div[data-testid="stPopover"],
.st-key-sidebar_history_scroll div[data-testid="stHorizontalBlock"]:has(button[data-testid="stBaseButton-primary"]) div[data-testid="stPopover"] {
opacity: 1 !important;
}
@media (hover: none) {
.st-key-sidebar_history_scroll div[data-testid="stPopover"] {
opacity: 0.9 !important;
}
}
section[data-testid="stSidebar"] div[data-testid="stPopover"] > button {
background-color: transparent !important;
color: #B9CFC1 !important;
border: 1px solid transparent !important;
border-radius: 8px !important;
padding: 0 !important;
min-height: 34px !important;
height: 34px !important;
width: 100% !important;
display: flex !important;
align-items: center !important;
justify-content: center !important;
}
section[data-testid="stSidebar"] div[data-testid="stPopover"] > button p,
section[data-testid="stSidebar"] div[data-testid="stPopover"] > button span,
section[data-testid="stSidebar"] div[data-testid="stPopover"] > button svg {
color: #B9CFC1 !important;
fill: #B9CFC1 !important;
opacity: 1 !important;
}
section[data-testid="stSidebar"] div[data-testid="stPopover"] > button:hover {
background-color: #1F5E4B !important;
border-color: rgba(214, 173, 96, 0.5) !important;
color: #F7F6F0 !important;
}
section[data-testid="stSidebar"] div[data-testid="stPopover"] > button:hover p,
section[data-testid="stSidebar"] div[data-testid="stPopover"] > button:hover svg {
color: #F7F6F0 !important;
fill: #F7F6F0 !important;
}
div[data-testid="stPopoverBody"] {
background-color: #FFFFFF !important;
color: #252B28 !important;
border: 1px solid #C6D6CB !important;
border-radius: 13px !important;
box-shadow: 0 14px 32px rgba(23, 76, 60, 0.16) !important;
}
div[data-testid="stPopoverBody"] label,
div[data-testid="stPopoverBody"] p,
div[data-testid="stPopoverBody"] span {
color: #252B28 !important;
}
div[data-testid="stPopoverBody"] input {
background-color: #F7F6F0 !important;
color: #252B28 !important;
border: 1px solid #C6D6CB !important;
border-radius: 9px !important;
}
div[data-testid="stPopoverBody"] input:focus {
border-color: #174C3C !important;
box-shadow: 0 0 0 2px rgba(23, 76, 60, 0.15) !important;
}
div[data-testid="stPopoverBody"] button {
background-color: #FFFFFF !important;
color: #174C3C !important;
border: 1px solid #C6D6CB !important;
border-radius: 10px !important;
font-weight: 600 !important;
}
div[data-testid="stPopoverBody"] button:hover {
background-color: #E7F0E9 !important;
border-color: #174C3C !important;
}
.saas-header-bar {
display: flex;
align-items: center;
justify-content: space-between;
gap: 0.9rem;
padding: 0.78rem 1.05rem;
background-color: var(--surface-white);
border: 1px solid var(--border-subtle);
border-radius: 16px;
box-shadow: var(--shadow-xs);
margin-bottom: 0.85rem;
}
.saas-header-left {
display: flex;
align-items: center;
gap: 0.8rem;
min-width: 0;
}
.saas-header-title-row {
display: flex;
align-items: center;
gap: 0.45rem;
}
.saas-header-title {
font-size: 1.08rem;
font-weight: 700;
letter-spacing: -0.02em;
color: var(--forest-primary);
margin: 0;
line-height: 1.2;
}
.saas-header-badge {
font-size: 0.67rem;
font-weight: 700;
letter-spacing: 0.04em;
text-transform: uppercase;
padding: 0.14rem 0.5rem;
border-radius: 999px;
background-color: var(--sage-light);
color: var(--forest-primary);
border: 1px solid var(--border-sage);
}
.saas-header-sub {
font-size: 0.78rem;
color: var(--text-muted);
margin-top: 0.12rem;
white-space: nowrap;
overflow: hidden;
text-overflow: ellipsis;
}
.saas-header-right {
display: flex;
align-items: center;
gap: 0.5rem;
flex-shrink: 0;
}
.header-meta-pill {
display: inline-flex;
align-items: center;
gap: 0.35rem;
background-color: var(--ivory-bg);
color: var(--text-primary);
border: 1px solid var(--border-subtle);
border-radius: 999px;
padding: 0.24rem 0.65rem;
font-size: 0.72rem;
font-weight: 600;
white-space: nowrap;
}
.header-meta-dot {
width: 6px;
height: 6px;
border-radius: 50%;
background-color: var(--gold-accent);
display: inline-block;
}
.status-pill {
display: inline-flex;
align-items: center;
gap: 0.4rem;
background-color: var(--sage-light);
color: var(--forest-primary);
border: 1px solid var(--border-sage);
border-radius: 999px;
padding: 0.25rem 0.72rem;
font-size: 0.73rem;
font-weight: 600;
white-space: nowrap;
}
.status-dot {
width: 8px;
height: 8px;
border-radius: 50%;
background-color: var(--success);
box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.22);
display: inline-block;
animation: pulseDot 2.2s infinite ease-in-out;
}
@keyframes pulseDot {
0%, 100% { box-shadow: 0 0 0 2px rgba(34, 197, 94, 0.25); }
50% { box-shadow: 0 0 0 5px rgba(34, 197, 94, 0.08); }
}
.welcome-hero {
display: flex;
flex-direction: column;
align-items: center;
text-align: center;
padding: 2.15rem 1.65rem 1.75rem 1.65rem;
margin: 0.4rem auto 1.1rem auto;
border-radius: var(--radius-xl);
background: linear-gradient(180deg, #FFFFFF 0%, #FAF9F4 100%);
border: 1px solid var(--border-subtle);
box-shadow: var(--shadow-card);
position: relative;
overflow: hidden;
animation: brewFadeIn 0.32s ease-out;
}
.welcome-hero::before {
content: "";
position: absolute;
top: 0;
left: 0;
right: 0;
height: 4px;
background: linear-gradient(90deg, var(--forest-primary) 0%, var(--sage-secondary) 55%, var(--gold-accent) 100%);
}
.welcome-badge {
display: inline-flex;
align-items: center;
gap: 0.42rem;
margin-top: 0.9rem;
padding: 0.26rem 0.85rem;
border-radius: 999px;
background-color: var(--sage-light);
color: var(--forest-primary);
border: 1px solid var(--border-sage);
font-size: 0.73rem;
font-weight: 600;
letter-spacing: 0.01em;
}
.welcome-badge-dot {
width: 6px;
height: 6px;
border-radius: 50%;
background-color: var(--gold-accent);
display: inline-block;
}
.welcome-title {
font-size: 2.05rem;
font-weight: 800;
letter-spacing: -0.03em;
color: var(--forest-primary);
margin: 0.65rem 0 0.2rem 0;
line-height: 1.15;
}
.welcome-sub {
font-size: 0.92rem;
color: var(--text-muted);
font-weight: 600;
margin: 0;
}
.welcome-prompt {
font-size: 1.05rem;
color: var(--text-primary);
margin-top: 0.75rem;
margin-bottom: 0;
font-weight: 500;
}
.suggestions-heading {
font-size: 0.74rem;
font-weight: 700;
text-transform: uppercase;
letter-spacing: 0.08em;
color: var(--text-muted);
margin: 0.25rem 0 0.5rem 0.2rem;
display: flex;
align-items: center;
gap: 0.4rem;
}
@keyframes brewFadeIn {
from { opacity: 0; transform: translateY(7px); }
to { opacity: 1; transform: translateY(0); }
}
.role-flag-user,
.role-flag-ai {
display: none;
}
div[data-testid="stChatMessage"] {
animation: brewFadeIn 0.24s ease-out;
border-radius: 18px;
padding: 0.95rem 1.15rem;
margin-bottom: 0.65rem;
overflow: visible !important;
height: auto !important;
}
div[data-testid="stChatMessage"] div[data-testid="stChatMessageContent"] {
min-width: 0;
}
div[data-testid="stChatMessageAvatarAssistant"],
div[data-testid="stChatMessageAvatarUser"] {
width: 36px !important;
height: 36px !important;
min-width: 36px !important;
border-radius: 50% !important;
display: flex !important;
align-items: center !important;
justify-content: center !important;
box-shadow: var(--shadow-xs) !important;
}
div[data-testid="stChatMessageAvatarAssistant"] {
background: linear-gradient(135deg, #174C3C 0%, #1F5E4B 100%) !important;
color: #F7F6F0 !important;
border: 2px solid #D6AD60 !important;
}
div[data-testid="stChatMessageAvatarAssistant"] span,
div[data-testid="stChatMessageAvatarAssistant"] svg {
color: #F7F6F0 !important;
fill: #F7F6F0 !important;
font-size: 18px !important;
}
div[data-testid="stChatMessageAvatarUser"] {
background-color: #E7F0E9 !important;
color: #174C3C !important;
border: 1.5px solid #8FAF9A !important;
}
div[data-testid="stChatMessageAvatarUser"] span,
div[data-testid="stChatMessageAvatarUser"] svg {
color: #174C3C !important;
fill: #174C3C !important;
font-size: 18px !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-user) {
margin-left: auto !important;
margin-right: 0 !important;
width: fit-content !important;
min-width: 140px;
max-width: 72% !important;
flex-direction: row-reverse !important;
align-items: flex-end !important;
gap: 0.7rem !important;
background: linear-gradient(135deg, #174C3C 0%, #144335 100%) !important;
color: #FFFFFF !important;
border: 1px solid #1F5E4B !important;
border-radius: 18px 18px 4px 18px !important;
box-shadow: 0 6px 18px rgba(23, 76, 60, 0.16) !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-user):has(textarea) {
width: 100% !important;
max-width: 86% !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-user) div[data-testid="stChatMessageContent"] {
overflow-wrap: anywhere;
}
div[data-testid="stChatMessage"]:has(.role-flag-user) div[data-testid="stMarkdownContainer"],
div[data-testid="stChatMessage"]:has(.role-flag-user) div[data-testid="stMarkdownContainer"] p,
div[data-testid="stChatMessage"]:has(.role-flag-user) div[data-testid="stMarkdownContainer"] li,
div[data-testid="stChatMessage"]:has(.role-flag-user) div[data-testid="stMarkdownContainer"] strong,
div[data-testid="stChatMessage"]:has(.role-flag-user) div[data-testid="stMarkdownContainer"] span {
color: #FFFFFF !important;
line-height: 1.55 !important;
font-size: 0.94rem !important;
margin-bottom: 0.2rem !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-user) textarea {
background-color: #FFFFFF !important;
color: #252B28 !important;
border: 1px solid #C6D6CB !important;
border-radius: 12px !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-user) .msg-time {
color: rgba(247, 246, 240, 0.78) !important;
text-align: right;
margin-top: 0.25rem;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) {
margin-right: auto !important;
margin-left: 0 !important;
max-width: 88% !important;
align-items: flex-start !important;
gap: 0.78rem !important;
background-color: #E7F0E9 !important;
color: #252B28 !important;
border: 1px solid #C9DBCE !important;
border-radius: 18px 18px 18px 4px !important;
box-shadow: 0 4px 16px rgba(23, 76, 60, 0.05) !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) div[data-testid="stMarkdownContainer"] {
color: #252B28;
line-height: 1.65;
font-size: 0.945rem;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) h1,
div[data-testid="stChatMessage"]:has(.role-flag-ai) h2,
div[data-testid="stChatMessage"]:has(.role-flag-ai) h3,
div[data-testid="stChatMessage"]:has(.role-flag-ai) h4 {
color: #174C3C !important;
font-weight: 700 !important;
letter-spacing: -0.015em !important;
line-height: 1.3 !important;
margin: 0.85rem 0 0.4rem 0 !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) p {
margin-bottom: 0.58rem !important;
line-height: 1.65 !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) ul,
div[data-testid="stChatMessage"]:has(.role-flag-ai) ol {
margin: 0.35rem 0 0.65rem 0 !important;
padding-left: 1.35rem !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) li {
margin-bottom: 0.28rem !important;
line-height: 1.6 !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) strong {
color: #174C3C;
font-weight: 700;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) a {
color: #174C3C;
font-weight: 600;
text-decoration: underline;
text-decoration-color: #D6AD60;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) blockquote {
border-left: 3.5px solid #D6AD60 !important;
background-color: #FFFFFF !important;
color: #252B28 !important;
padding: 0.55rem 0.95rem !important;
margin: 0.6rem 0 !important;
border-radius: 0 11px 11px 0 !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) code {
background-color: #FFFFFF;
color: #174C3C;
border: 1px solid #C6D6CB;
padding: 0.1rem 0.38rem;
border-radius: 6px;
font-size: 0.85em;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) pre,
div[data-testid="stChatMessage"]:has(.role-flag-ai) div[data-testid="stCode"] pre {
background-color: #113A2E !important;
color: #F7F6F0 !important;
border-radius: 12px !important;
border: 1px solid #1F5E4B !important;
padding: 0.88rem 1rem !important;
overflow-x: auto !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) pre code {
background-color: transparent !important;
color: #F7F6F0 !important;
border: none !important;
padding: 0 !important;
font-size: 0.85rem !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) pre button,
div[data-testid="stChatMessage"]:has(.role-flag-ai) button[data-testid="stCodeCopyButton"] {
color: #F7F6F0 !important;
background-color: rgba(23, 76, 60, 0.9) !important;
border: 1px solid rgba(214, 173, 96, 0.5) !important;
border-radius: 8px !important;
opacity: 0.95 !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) pre button:hover,
div[data-testid="stChatMessage"]:has(.role-flag-ai) button[data-testid="stCodeCopyButton"]:hover {
background-color: #D6AD60 !important;
color: #174C3C !important;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) table {
width: 100%;
border-collapse: collapse;
margin: 0.6rem 0;
background-color: #FFFFFF;
border-radius: 11px;
overflow: hidden;
border: 1px solid #C6D6CB;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) th,
div[data-testid="stChatMessage"]:has(.role-flag-ai) td {
border: 1px solid #DCE6DF;
padding: 0.48rem 0.7rem;
text-align: left;
font-size: 0.87rem;
}
div[data-testid="stChatMessage"]:has(.role-flag-ai) th {
background-color: #D5E5DA;
color: #174C3C;
font-weight: 700;
}
.kb-badges-row {
display: flex;
flex-wrap: wrap;
align-items: center;
gap: 0.38rem;
margin-top: 0.45rem;
margin-bottom: 0.25rem;
}
.kb-badges-label {
font-size: 0.68rem;
font-weight: 700;
text-transform: uppercase;
letter-spacing: 0.06em;
color: #5D6A62;
margin-right: 0.15rem;
}
.kb-topic-badge {
display: inline-flex;
align-items: center;
gap: 0.34rem;
background-color: #FFFFFF;
color: #174C3C;
border: 1px solid #C6D6CB;
border-radius: 999px;
padding: 0.18rem 0.6rem;
font-size: 0.73rem;
font-weight: 600;
line-height: 1.3;
box-shadow: 0 1px 3px rgba(23, 76, 60, 0.05);
}
.kb-badge-dot {
width: 6px;
height: 6px;
border-radius: 50%;
background-color: #D6AD60;
flex-shrink: 0;
}
.msg-meta-row {
display: flex;
flex-wrap: wrap;
align-items: center;
justify-content: space-between;
gap: 0.5rem;
margin-top: 0.4rem;
padding-top: 0.35rem;
border-top: 1px solid rgba(143, 175, 154, 0.28);
}
.msg-time {
font-size: 0.72rem;
color: var(--text-muted);
font-weight: 500;
}
.msg-perf-pill {
font-size: 0.69rem;
font-weight: 600;
color: #5A665F;
background-color: rgba(255, 255, 255, 0.72);
border: 1px solid rgba(143, 175, 154, 0.32);
border-radius: 999px;
padding: 0.1rem 0.5rem;
}
[class*="st-key-ai_toolbar_"] {
margin-top: 0.28rem !important;
}
[class*="st-key-ai_toolbar_"] button,
[class*="st-key-ai_toolbar_"] button[data-testid="stBaseButton-secondary"],
[class*="st-key-ai_toolbar_"] button[kind="secondary"],
[class*="st-key-user_edit_bar_"] button {
background-color: rgba(255, 255, 255, 0.68) !important;
background-image: none !important;
color: #5D6761 !important;
border: 1px solid rgba(143, 175, 154, 0.3) !important;
border-radius: 9px !important;
min-height: 31px !important;
height: 31px !important;
padding: 0.14rem 0.54rem !important;
font-size: 0.79rem !important;
font-weight: 600 !important;
box-shadow: none !important;
transform: none !important;
transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease, transform 0.15s ease !important;
}
[class*="st-key-ai_toolbar_"] button p,
[class*="st-key-ai_toolbar_"] button span,
[class*="st-key-user_edit_bar_"] button p,
[class*="st-key-user_edit_bar_"] button span {
color: #5D6761 !important;
font-size: 0.79rem !important;
margin: 0 !important;
}
[class*="st-key-ai_toolbar_"] button:hover,
[class*="st-key-user_edit_bar_"] button:hover {
background-color: #FFFFFF !important;
border-color: #174C3C !important;
color: #174C3C !important;
transform: translateY(-1px) !important;
box-shadow: 0 2px 8px rgba(23, 76, 60, 0.08) !important;
}
[class*="st-key-ai_toolbar_"] button:hover p,
[class*="st-key-ai_toolbar_"] button:hover span,
[class*="st-key-user_edit_bar_"] button:hover p,
[class*="st-key-user_edit_bar_"] button:hover span {
color: #174C3C !important;
}
[class*="st-key-ai_toolbar_"] button[kind="primary"],
[class*="st-key-ai_toolbar_"] button[data-testid="stBaseButton-primary"] {
background-color: #174C3C !important;
border-color: #174C3C !important;
color: #FFFFFF !important;
}
[class*="st-key-ai_toolbar_"] button[kind="primary"] p,
[class*="st-key-ai_toolbar_"] button[data-testid="stBaseButton-primary"] p {
color: #FFFFFF !important;
font-weight: 700 !important;
}
[class*="st-key-user_edit_bar_"] {
display: flex !important;
justify-content: flex-end !important;
margin-top: -0.35rem !important;
margin-bottom: 0.5rem !important;
}
.chatgpt-dots-only {
display: inline-flex;
align-items: center;
gap: 0.65rem;
padding: 0.3rem 0.25rem;
min-height: 26px;
}
.typing-dots {
display: inline-flex;
gap: 6px;
align-items: center;
}
.typing-dots span {
width: 8px;
height: 8px;
border-radius: 50%;
background-color: var(--forest-primary);
display: inline-block;
animation: typingBounce 1.15s infinite ease-in-out;
}
.typing-dots span:nth-child(2) {
background-color: var(--sage-secondary);
animation-delay: 0.18s;
}
.typing-dots span:nth-child(3) {
background-color: var(--gold-accent);
animation-delay: 0.36s;
}
.typing-label {
font-size: 0.84rem;
font-weight: 500;
color: #49574F;
}
@keyframes typingBounce {
0%, 75%, 100% { transform: translateY(0) scale(0.85); opacity: 0.42; }
38% { transform: translateY(-5px) scale(1.08); opacity: 1; }
}
.st-key-stop_gen_wrap {
position: fixed !important;
z-index: 99999 !important;
margin: 0 !important;
padding: 0 !important;
width: 36px !important;
height: 36px !important;
opacity: 0;
pointer-events: none;
}
.st-key-stop_gen_wrap.stop-ready {
opacity: 1 !important;
pointer-events: auto !important;
}
section[data-testid="stMain"] .st-key-stop_gen_wrap button,
section[data-testid="stMain"] .st-key-stop_gen_wrap button[kind="secondary"] {
width: 36px !important;
height: 36px !important;
min-height: 36px !important;
padding: 0 !important;
border-radius: 12px !important;
background-color: var(--forest-primary) !important;
background-image: none !important;
color: var(--ivory-bg) !important;
border: 1px solid var(--gold-accent) !important;
display: flex !important;
align-items: center !important;
justify-content: center !important;
font-size: 13px !important;
line-height: 1 !important;
box-shadow: 0 3px 10px rgba(23, 76, 60, 0.22) !important;
}
section[data-testid="stMain"] .st-key-stop_gen_wrap button:hover {
background-color: var(--forest-deep) !important;
color: var(--gold-accent) !important;
transform: scale(1.04);
}
body:has(.chatgpt-dots-only) button[data-testid="stChatInputSubmitButton"] {
opacity: 0 !important;
pointer-events: none !important;
}
div[data-testid="stAlert"] {
border-radius: 14px !important;
border: 1px solid var(--border-subtle) !important;
box-shadow: var(--shadow-xs) !important;
}
section[data-testid="stMain"] div[data-testid="stButton"] > button,
section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"],
section[data-testid="stMain"] button[kind="secondary"],
div[data-testid="stDialog"] div[data-testid="stButton"] > button,
div[data-testid="stDialog"] button[data-testid="stBaseButton-secondary"] {
background-color: #FFFFFF !important;
background-image: none !important;
color: #174C3C !important;
border: 1px solid #C6D6CB !important;
border-radius: 12px !important;
font-weight: 600 !important;
font-size: 0.85rem !important;
padding: 0.52rem 0.95rem !important;
opacity: 1 !important;
box-shadow: var(--shadow-xs) !important;
transition: transform 0.16s ease, border-color 0.16s ease, background-color 0.16s ease, color 0.16s ease, box-shadow 0.16s ease !important;
}
section[data-testid="stMain"] div[data-testid="stButton"] > button p,
section[data-testid="stMain"] div[data-testid="stButton"] > button span,
section[data-testid="stMain"] div[data-testid="stButton"] > button div[data-testid="stMarkdownContainer"],
div[data-testid="stDialog"] div[data-testid="stButton"] > button p,
div[data-testid="stDialog"] div[data-testid="stButton"] > button span {
color: #174C3C !important;
opacity: 1 !important;
margin: 0 !important;
}
section[data-testid="stMain"] div[data-testid="stButton"] > button:hover,
section[data-testid="stMain"] div[data-testid="stButton"] > button:focus-visible,
section[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover,
section[data-testid="stMain"] button[kind="secondary"]:hover,
div[data-testid="stDialog"] div[data-testid="stButton"] > button:hover,
div[data-testid="stDialog"] button[data-testid="stBaseButton-secondary"]:hover {
background-color: #E7F0E9 !important;
color: #174C3C !important;
border-color: #174C3C !important;
transform: translateY(-1px);
box-shadow: var(--shadow-soft) !important;
}
section[data-testid="stMain"] div[data-testid="stButton"] > button:hover p,
section[data-testid="stMain"] div[data-testid="stButton"] > button:hover span,
section[data-testid="stMain"] div[data-testid="stButton"] > button:hover div[data-testid="stMarkdownContainer"],
div[data-testid="stDialog"] div[data-testid="stButton"] > button:hover p,
div[data-testid="stDialog"] div[data-testid="stButton"] > button:hover span {
color: #174C3C !important;
opacity: 1 !important;
}
section[data-testid="stMain"] button[data-testid="stBaseButton-primary"],
section[data-testid="stMain"] button[kind="primary"] {
background-color: #174C3C !important;
border: 1px solid #174C3C !important;
color: #FFFFFF !important;
border-radius: 12px !important;
font-weight: 600 !important;
}
section[data-testid="stMain"] button[data-testid="stBaseButton-primary"] p,
section[data-testid="stMain"] button[kind="primary"] p,
section[data-testid="stMain"] button[data-testid="stBaseButton-primary"] span,
section[data-testid="stMain"] button[kind="primary"] span {
color: #FFFFFF !important;
}
.st-key-welcome_suggestions_grid button,
[class*="st-key-welcome_sug_"] button,
[class*="st-key-welcome_sug_"] button[data-testid="stBaseButton-secondary"],
[class*="st-key-welcome_sug_"] button[kind="secondary"] {
background-color: #FFFFFF !important;
background-image: none !important;
color: #252B28 !important;
border: 1px solid #D3DFD6 !important;
border-radius: 999px !important;
min-height: 50px !important;
padding: 0.68rem 1.15rem !important;
margin-bottom: 0.32rem !important;
display: flex !important;
align-items: center !important;
justify-content: flex-start !important;
text-align: left !important;
opacity: 1 !important;
box-shadow: 0 3px 12px rgba(23, 76, 60, 0.045) !important;
transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease, transform 0.18s ease, box-shadow 0.18s ease !important;
}
.st-key-welcome_suggestions_grid button div[data-testid="stMarkdownContainer"],
[class*="st-key-welcome_sug_"] button div[data-testid="stMarkdownContainer"],
[class*="st-key-welcome_sug_"] button p,
[class*="st-key-welcome_sug_"] button span {
color: #252B28 !important;
opacity: 1 !important;
font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
font-size: 0.89rem !important;
font-weight: 600 !important;
line-height: 1.38 !important;
margin: 0 !important;
display: flex !important;
align-items: center !important;
justify-content: flex-start !important;
gap: 0.5rem !important;
text-align: left !important;
white-space: normal !important;
}
.st-key-welcome_suggestions_grid button:hover,
.st-key-welcome_suggestions_grid button:focus-visible,
[class*="st-key-welcome_sug_"] button:hover,
[class*="st-key-welcome_sug_"] button:focus-visible,
[class*="st-key-welcome_sug_"] button:active {
background-color: #E7F0E9 !important;
color: #174C3C !important;
border-color: #174C3C !important;
transform: translateY(-2px) !important;
box-shadow: 0 8px 22px rgba(23, 76, 60, 0.1) !important;
}
.st-key-welcome_suggestions_grid button:hover div[data-testid="stMarkdownContainer"],
.st-key-welcome_suggestions_grid button:hover p,
.st-key-welcome_suggestions_grid button:hover span,
[class*="st-key-welcome_sug_"] button:hover div[data-testid="stMarkdownContainer"],
[class*="st-key-welcome_sug_"] button:hover p,
[class*="st-key-welcome_sug_"] button:hover span {
color: #174C3C !important;
opacity: 1 !important;
}
div[data-testid="stBottom"] {
background: linear-gradient(180deg, rgba(247, 246, 240, 0.25) 0%, rgba(247, 246, 240, 0.96) 32%) !important;
border-top: 1px solid var(--border-subtle);
padding-top: 0.65rem;
padding-bottom: 0.8rem;
backdrop-filter: blur(8px);
}
div[data-testid="stBottom"] > div {
background-color: transparent !important;
}
div[data-testid="stChatInput"],
div[data-testid="stChatInput"] > div,
div[data-testid="stChatInputTextArea"],
div[data-testid="stChatInputTextArea"] > div,
div[data-testid="stChatInput"] [data-baseweb="textarea"],
div[data-testid="stChatInput"] [data-baseweb="base-input"] {
background-color: #FFFFFF !important;
}
div[data-testid="stChatInput"] {
background-color: #FFFFFF !important;
border: 1.5px solid #C6D6CB;
border-radius: 18px;
padding: 0.12rem 0.2rem;
box-shadow: 0 8px 26px rgba(23, 76, 60, 0.08);
transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
div[data-testid="stChatInput"]:focus-within {
border-color: var(--forest-primary);
box-shadow: 0 0 0 3px rgba(23, 76, 60, 0.16), 0 10px 28px rgba(23, 76, 60, 0.1);
}
div[data-testid="stChatInputTextArea"] textarea {
color: var(--text-primary) !important;
background-color: #FFFFFF !important;
caret-color: var(--forest-primary) !important;
font-size: 0.94rem !important;
}
div[data-testid="stChatInputTextArea"] textarea::placeholder {
color: var(--text-muted) !important;
opacity: 1 !important;
}
button[data-testid="stChatInputSubmitButton"] {
background: linear-gradient(135deg, #174C3C 0%, #1F5E4B 100%) !important;
color: #FFFFFF !important;
border: 1px solid rgba(214, 173, 96, 0.45) !important;
border-radius: 13px !important;
min-width: 38px !important;
height: 38px !important;
transition: background 0.16s ease, transform 0.15s ease, box-shadow 0.16s ease !important;
}
button[data-testid="stChatInputSubmitButton"]:hover:not(:disabled) {
background: linear-gradient(135deg, #113A2E 0%, #174C3C 100%) !important;
border-color: #D6AD60 !important;
transform: scale(1.04);
box-shadow: 0 4px 12px rgba(23, 76, 60, 0.25) !important;
}
button[data-testid="stChatInputSubmitButton"]:disabled {
opacity: 0.4 !important;
}
button[data-testid="stChatInputSubmitButton"] svg {
fill: #F7F6F0 !important;
color: #F7F6F0 !important;
}
@media (max-width: 1200px) {
.block-container {
max-width: 860px;
}
}
@media (max-width: 1024px) {
section[data-testid="stSidebar"] {
min-width: 255px !important;
max-width: 278px !important;
}
.header-meta-pill {
display: none;
}
div[data-testid="stChatMessage"]:has(.role-flag-user),
div[data-testid="stChatMessage"]:has(.role-flag-ai) {
max-width: 90% !important;
}
}
@media (max-width: 768px) {
.block-container {
padding-top: 0.6rem;
padding-left: 0.75rem;
padding-right: 0.75rem;
}
.saas-header-bar {
padding: 0.62rem 0.78rem;
border-radius: 14px;
}
.saas-header-sub,
.saas-header-badge {
display: none;
}
.welcome-hero {
padding: 1.45rem 1rem 1.2rem 1rem;
border-radius: 18px;
}
.welcome-title {
font-size: 1.65rem;
}
section[data-testid="stMain"] div[data-testid="stHorizontalBlock"] {
flex-wrap: wrap !important;
gap: 0.45rem !important;
}
div[data-testid="stChatMessage"] {
padding: 0.8rem 0.9rem;
}
div[data-testid="stChatMessage"]:has(.role-flag-user),
div[data-testid="stChatMessage"]:has(.role-flag-ai) {
max-width: 96% !important;
}
[class*="st-key-welcome_sug_"] button {
min-height: 48px !important;
padding: 0.65rem 0.95rem !important;
border-radius: 14px !important;
width: 100% !important;
}
}
@media (prefers-color-scheme: dark) {
[class*="st-key-welcome_sug_"] button {
background-color: #FFFFFF !important;
color: #252B28 !important;
border-color: #D3DFD6 !important;
opacity: 1 !important;
}
[class*="st-key-welcome_sug_"] button p,
[class*="st-key-welcome_sug_"] button span {
background-color: transparent !important;
color: #252B28 !important;
opacity: 1 !important;
}
[class*="st-key-welcome_sug_"] button:hover {
background-color: #E7F0E9 !important;
color: #174C3C !important;
border-color: #174C3C !important;
}
[class*="st-key-welcome_sug_"] button:hover p,
[class*="st-key-welcome_sug_"] button:hover span {
background-color: transparent !important;
color: #174C3C !important;
}
}
</style>"""


def _render_html(markup: str) -> None:
    """Render HTML cleanly without 4-space indented Markdown code blocks."""
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def get_history_store() -> ChatHistoryStore:
    """Return a ChatHistoryStore backed by configured SQLite path or default DB."""
    custom_path = (
        st.session_state.get("history_db_path")
        or os.getenv("BREW_BUDDY_DB_PATH")
        or DEFAULT_DB_PATH
    )
    return ChatHistoryStore(custom_path)


def _clean_session_key(raw: str | None) -> str:
    if not raw:
        return ""
    return raw.strip().strip('"').strip("'")


def _resolve_active_session_credentials() -> tuple[str, str]:
    applied_key = _clean_session_key(st.session_state.get("applied_api_key"))
    typed_key = _clean_session_key(st.session_state.get("session_api_key"))
    if typed_key and typed_key.lower() not in _PLACEHOLDER_KEYS:
        return st.session_state.get("session_provider", "gemini"), typed_key
    if applied_key and applied_key.lower() not in _PLACEHOLDER_KEYS:
        return st.session_state.get("applied_provider", "gemini"), applied_key
    return st.session_state.get("session_provider", "gemini"), ""


def _extract_prompt_and_attachment(raw_prompt: Any) -> tuple[str, str]:
    """Normalize plain-text and ChatInputValue (with optional attached file) inputs."""
    if isinstance(raw_prompt, str):
        return raw_prompt.strip(), ""

    text = str(getattr(raw_prompt, "text", "") or "").strip()
    files = list(getattr(raw_prompt, "files", None) or [])
    attachment_notes: list[str] = []
    display_tags: list[str] = []

    for uploaded in files[:2]:
        name = getattr(uploaded, "name", "attachment.txt")
        display_tags.append(name)
        try:
            raw_bytes = uploaded.getvalue()
            decoded = raw_bytes.decode("utf-8", errors="replace").strip()
            if decoded:
                attachment_notes.append(f"[Attached {name}]:\n{decoded[:1200]}")
        except Exception:
            continue

    combined_query = text
    if attachment_notes:
        joined = "\n\n".join(attachment_notes)
        combined_query = f"{text}\n\n{joined}".strip() if text else joined

    display_text = text
    if display_tags:
        tag_str = ", ".join(f"📎 {n}" for n in display_tags)
        display_text = f"{text}\n\n_{tag_str}_".strip() if text else tag_str

    return combined_query, display_text


def get_sidebar_context() -> dict[str, Any]:
    """Gather safe, non-secret model and knowledge base metadata."""
    dotenv_path = CONFIG_ROOT / ".env"
    if dotenv_path.exists():
        load_dotenv(dotenv_path=dotenv_path, override=True)

    try:
        entries = get_kb_entries()
        kb_error: str | None = None
    except KnowledgeBaseError as exc:
        entries = []
        kb_error = str(exc)

    id_to_topic = {entry["id"]: entry["topic"] for entry in entries}
    core_count = sum(1 for e in entries if e.get("policy_type") == "assignment_core")
    fictional_count = sum(
        1 for e in entries if e.get("policy_type") == "fictional_demo_policy"
    )

    session_provider, session_key = _resolve_active_session_credentials()
    if session_key:
        masked = f"{session_key[:4]}...{session_key[-4:]}" if len(session_key) > 8 else "***"
        model_info = {
            "provider": session_provider,
            "model": DEFAULT_MODELS[session_provider],
            "api_key_status": f"Configured (session {masked})",
            "config_error": None,
        }
    else:
        try:
            settings = load_settings(load_env=False)
            model_info = {
                "provider": settings.provider,
                "model": settings.model,
                "api_key_status": f"Configured (.env {settings.masked_api_key()})",
                "config_error": None,
            }
        except (MissingAPIKeyError, ConfigurationError) as exc:
            raw_provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
            provider = raw_provider if raw_provider in DEFAULT_MODELS else "gemini"
            model_env = "GEMINI_MODEL" if provider == "gemini" else "GROQ_MODEL"
            model_name = (
                os.getenv(model_env, DEFAULT_MODELS[provider]).strip()
                or DEFAULT_MODELS[provider]
            )
            model_info = {
                "provider": provider,
                "model": model_name,
                "api_key_status": "Not configured",
                "config_error": str(exc),
            }

    return {
        "kb_entries": entries,
        "kb_total": len(entries),
        "kb_core_count": core_count,
        "kb_fictional_count": fictional_count,
        "id_to_topic": id_to_topic,
        "kb_error": kb_error,
        "model_info": model_info,
    }


def format_friendly_error(exc: Exception) -> str:
    """Translate backend exceptions into clear user-facing errors without secrets."""
    if isinstance(exc, MissingAPIKeyError):
        return (
            "Brew Buddy cannot reach the AI model yet because the API key is missing or still a placeholder. "
            "Add a valid `GEMINI_API_KEY` or `GROQ_API_KEY` in `.env` and try again."
        )
    if isinstance(exc, ConfigurationError):
        return (
            f"Brew Buddy configuration needs attention: {exc} "
            "Please verify `.env` or Settings and retry."
        )
    if isinstance(exc, KnowledgeBaseError):
        return f"Daily Brew's knowledge base could not be loaded: {exc}"
    if isinstance(exc, LLMAPIError):
        return str(exc)
    if isinstance(exc, ValueError):
        return f"Please check your question: {exc}"
    if isinstance(exc, RuntimeError):
        return f"Model dependency issue: {exc}"
    return (
        "Sorry, Brew Buddy ran into an issue contacting the AI provider. "
        "Please check your network or API quota and try again."
    )


def query_brew_buddy(
    question: str, id_to_topic: dict[str, str]
) -> tuple[dict[str, Any] | None, str | None]:
    """Call optimized.py backend and return (assistant_payload, friendly_error)."""
    session_provider, session_key = _resolve_active_session_credentials()

    try:
        if session_key:
            session_settings = Settings(
                provider=session_provider,
                api_key=session_key,
                model=DEFAULT_MODELS[session_provider],
            )
            result = optimized.call_llm(question, settings=session_settings)
        else:
            result = optimized.call_llm(question)
    except Exception as exc:
        return None, format_friendly_error(exc)

    retrieved_ids = list(result.get("retrieved_ids") or [])
    topics = [
        f"{entry_id} · {id_to_topic.get(entry_id, 'KB')}"
        for entry_id in retrieved_ids
    ]

    return {
        "content": result["answer"],
        "timestamp": datetime.now().strftime("%I:%M %p"),
        "topics": topics,
        "safety_flags": list(result.get("safety_flags") or []),
        "input_tokens": result.get("input_tokens"),
        "output_tokens": result.get("output_tokens"),
        "latency": result.get("latency"),
    }, None


def _init_session_state() -> None:
    defaults: dict[str, Any] = {
        "active_conversation_id": None,
        "last_error": None,
        "search_query": "",
        "confirm_clear_all": False,
        "confirm_delete_id": None,
        "copy_open_msg_id": None,
        "copied_msg_id": None,
        "session_provider": "gemini",
        "session_api_key": "",
        "applied_provider": "gemini",
        "applied_api_key": "",
        "is_processing": False,
        "editing_msg_id": None,
        "failed_question": None,
        "scroll_nonce": 0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _render_typing_skeleton(
    slot: Any,
    label: str = "Brew Buddy is brewing your answer",
    *,
    user_preview: str | None = None,
) -> None:
    """Display animated 3-dot loader and turn the input Send button into Stop."""
    with slot.container():
        if user_preview:
            with st.chat_message("user", avatar=":material/person:"):
                _render_html('<div class="role-flag-user"></div>')
                st.markdown(user_preview)
        with st.chat_message("assistant", avatar=":material/local_cafe:"):
            _render_html('<div class="role-flag-ai"></div>')
            _render_html(
                f'<div class="chatgpt-dots-only" title="{html.escape(label)}" '
                'aria-label="Generating response">'
                '<span class="typing-dots"><span></span><span></span><span></span></span>'
                f'<span class="typing-label">{html.escape(label)}...</span>'
                "</div>"
            )
        with st.container(key="stop_gen_wrap"):
            st.button(
                "■",
                key=f"stop_gen_{st.session_state.get('scroll_nonce', 0)}",
                help="Stop generating",
            )
        components.html(
            """
            <script>
            (function() {
              const doc = window.parent.document;
              function placeStopBtn() {
                const sendBtn = doc.querySelector('button[data-testid="stChatInputSubmitButton"]');
                const stopWrap = doc.querySelector('.st-key-stop_gen_wrap');
                if (!sendBtn || !stopWrap) return;
                const rect = sendBtn.getBoundingClientRect();
                if (rect.width > 0 && rect.height > 0) {
                  stopWrap.style.left = rect.left + 'px';
                  stopWrap.style.top = rect.top + 'px';
                  stopWrap.style.width = rect.width + 'px';
                  stopWrap.style.height = rect.height + 'px';
                  stopWrap.classList.add('stop-ready');
                }
              }
              placeStopBtn();
              setTimeout(placeStopBtn, 60);
              setTimeout(placeStopBtn, 180);
              window.parent.addEventListener('resize', placeStopBtn);
            })();
            </script>
            """,
            height=0,
        )


def _submit_question(
    raw_prompt: Any,
    id_to_topic: dict[str, str],
    store: ChatHistoryStore,
) -> None:
    clean_query, display_text = _extract_prompt_and_attachment(raw_prompt)
    if not clean_query:
        st.session_state["last_error"] = "Please enter a question before sending."
        return
    if st.session_state.get("is_processing"):
        return

    st.session_state["is_processing"] = True
    st.session_state["last_error"] = None
    st.session_state["failed_question"] = None
    st.session_state["editing_msg_id"] = None

    typing_slot = st.empty()
    _render_typing_skeleton(typing_slot, user_preview=display_text or clean_query)
    try:
        assistant_payload, error_msg = query_brew_buddy(clean_query, id_to_topic)
    finally:
        typing_slot.empty()
        st.session_state["is_processing"] = False

    if error_msg or assistant_payload is None:
        st.session_state["last_error"] = error_msg or "Failed to generate a response."
        st.session_state["failed_question"] = clean_query
        return

    conv_id = st.session_state.get("active_conversation_id")
    if not conv_id or store.get_conversation(conv_id) is None:
        conv = store.create_conversation()
        conv_id = conv["id"]
        st.session_state["active_conversation_id"] = conv_id

    user_time = datetime.now().strftime("%I:%M %p")
    store.add_message(
        conv_id,
        role="user",
        content=display_text or clean_query,
        display_time=user_time,
    )
    store.add_message(
        conv_id,
        role="assistant",
        content=assistant_payload["content"],
        display_time=assistant_payload["timestamp"],
        topics=assistant_payload["topics"],
        safety_flags=assistant_payload["safety_flags"],
        input_tokens=assistant_payload["input_tokens"],
        output_tokens=assistant_payload["output_tokens"],
        latency=assistant_payload["latency"],
    )
    st.session_state["scroll_nonce"] = st.session_state.get("scroll_nonce", 0) + 1


def _edit_and_resend_message(
    conv_id: str,
    msg_id: int,
    new_content: str,
    id_to_topic: dict[str, str],
    store: ChatHistoryStore,
) -> None:
    clean = new_content.strip()
    if not clean:
        st.session_state["last_error"] = "Edited message cannot be empty."
        return
    if st.session_state.get("is_processing"):
        return

    st.session_state["is_processing"] = True
    st.session_state["last_error"] = None
    typing_slot = st.empty()
    _render_typing_skeleton(typing_slot, "Brew Buddy is updating your answer")
    try:
        assistant_payload, error_msg = query_brew_buddy(clean, id_to_topic)
    finally:
        typing_slot.empty()
        st.session_state["is_processing"] = False

    if error_msg or assistant_payload is None:
        st.session_state["last_error"] = error_msg or "Failed to generate updated response."
        return

    store.update_user_message_and_prune_after(conv_id, msg_id, clean)
    store.add_message(
        conv_id,
        role="assistant",
        content=assistant_payload["content"],
        display_time=assistant_payload["timestamp"],
        topics=assistant_payload["topics"],
        safety_flags=assistant_payload["safety_flags"],
        input_tokens=assistant_payload["input_tokens"],
        output_tokens=assistant_payload["output_tokens"],
        latency=assistant_payload["latency"],
    )
    st.session_state["editing_msg_id"] = None
    st.session_state["scroll_nonce"] = st.session_state.get("scroll_nonce", 0) + 1
    st.toast("Message updated", icon="📝")


def _regenerate_last_response(
    conv_id: str, id_to_topic: dict[str, str], store: ChatHistoryStore
) -> None:
    if st.session_state.get("is_processing"):
        return
    messages = store.get_messages(conv_id)
    user_msgs = [m for m in messages if m["role"] == "user"]
    if not user_msgs:
        return

    last_question = user_msgs[-1]["content"]
    st.session_state["is_processing"] = True
    st.session_state["last_error"] = None

    typing_slot = st.empty()
    _render_typing_skeleton(typing_slot, "Brew Buddy is regenerating your answer")
    try:
        assistant_payload, error_msg = query_brew_buddy(last_question, id_to_topic)
    finally:
        typing_slot.empty()
        st.session_state["is_processing"] = False

    if error_msg or assistant_payload is None:
        st.session_state["last_error"] = error_msg or "Failed to regenerate response."
        return

    store.delete_last_assistant_message(conv_id)
    store.add_message(
        conv_id,
        role="assistant",
        content=assistant_payload["content"],
        display_time=assistant_payload["timestamp"],
        topics=assistant_payload["topics"],
        safety_flags=assistant_payload["safety_flags"],
        input_tokens=assistant_payload["input_tokens"],
        output_tokens=assistant_payload["output_tokens"],
        latency=assistant_payload["latency"],
    )
    st.session_state["scroll_nonce"] = st.session_state.get("scroll_nonce", 0) + 1
    st.toast("Response regenerated", icon="🔄")


def _on_delete_conversation(store: ChatHistoryStore, cid: str) -> None:
    store.delete_conversation(cid)
    if st.session_state.get("active_conversation_id") == cid:
        st.session_state["active_conversation_id"] = None
    st.session_state["confirm_delete_id"] = None
    st.toast("Conversation deleted", icon="✅")


def _on_cancel_delete() -> None:
    st.session_state["confirm_delete_id"] = None


def _on_clear_all_conversations(store: ChatHistoryStore) -> None:
    store.clear_all_conversations()
    st.session_state["active_conversation_id"] = None
    st.session_state["confirm_clear_all"] = False
    st.toast("All chat history cleared", icon="🧹")


def _on_cancel_clear_all() -> None:
    st.session_state["confirm_clear_all"] = False


def _render_sidebar(store: ChatHistoryStore, ctx: dict[str, Any] | None = None) -> None:
    with st.sidebar:
        _render_html(
            f"""
            <div class="sidebar-top-brand">
            {_DAILY_BREW_LOGO_SVG}
            <div>
            <div class="sidebar-brand-name">Daily Brew</div>
            <div class="sidebar-brand-sub">Brew Buddy · Support Desk</div>
            </div>
            </div>
            """
        )

        if st.button("+ New Chat", key="new_chat_btn", type="primary", use_container_width=True):
            st.session_state["active_conversation_id"] = None
            st.session_state["last_error"] = None
            st.session_state["confirm_delete_id"] = None
            st.rerun()

        _render_html('<div class="sidebar-nav-section-title">Conversations</div>')

        search_val = st.text_input(
            "Search history",
            key="search_query",
            placeholder="Search conversations...",
            label_visibility="collapsed",
        )

        conversations = store.list_conversations(search=search_val)
        grouped = store.group_conversations_by_date(conversations)
        active_id = st.session_state.get("active_conversation_id")

        with st.container(key="sidebar_history_scroll", border=False):
            if not conversations:
                st.caption("No conversations yet. Start chatting below!")
            else:
                for group_label, items in grouped.items():
                    _render_html(f'<div class="history-group-label">{html.escape(group_label)}</div>')
                    for conv in items:
                        cid = conv["id"]
                        is_active = cid == active_id
                        row_col, menu_col = st.columns([5.3, 1.0], vertical_alignment="center", gap="small")

                        with row_col:
                            btn_type = "primary" if is_active else "secondary"
                            if st.button(
                                conv["title"],
                                key=f"conv_{cid}",
                                type=btn_type,
                                use_container_width=True,
                            ):
                                st.session_state["active_conversation_id"] = cid
                                st.session_state["last_error"] = None
                                st.session_state["confirm_delete_id"] = None
                                st.rerun()

                        with menu_col:
                            with st.popover("⋯", use_container_width=True):
                                new_title = st.text_input(
                                    "Rename chat",
                                    value=conv["title"],
                                    key=f"rename_input_{cid}",
                                )
                                if st.button("Save Name", key=f"rename_save_{cid}", use_container_width=True):
                                    if new_title.strip():
                                        store.rename_conversation(cid, new_title)
                                        st.toast("Conversation renamed", icon="📝")
                                        st.rerun()

                                if st.session_state.get("confirm_delete_id") == cid:
                                    st.warning("Delete this conversation?")
                                    c1, c2 = st.columns(2)
                                    with c1:
                                        st.button(
                                            "Confirm",
                                            key=f"del_confirm_{cid}",
                                            use_container_width=True,
                                            on_click=_on_delete_conversation,
                                            args=(store, cid),
                                        )
                                    with c2:
                                        st.button(
                                            "Cancel",
                                            key=f"del_cancel_{cid}",
                                            use_container_width=True,
                                            on_click=_on_cancel_delete,
                                        )
                                else:
                                    if st.button("Delete", key=f"del_ask_{cid}", use_container_width=True):
                                        st.session_state["confirm_delete_id"] = cid
                                        st.rerun()

        if conversations:
            if st.session_state.get("confirm_clear_all"):
                st.warning("Clear all saved conversations?")
                ca, cb = st.columns(2)
                with ca:
                    st.button(
                        "Confirm Clear",
                        key="confirm_clear_all_btn",
                        use_container_width=True,
                        on_click=_on_clear_all_conversations,
                        args=(store,),
                    )
                with cb:
                    st.button(
                        "Cancel",
                        key="cancel_clear_all_btn",
                        use_container_width=True,
                        on_click=_on_cancel_clear_all,
                    )
            else:
                if st.button("🗑 Clear All History", key="clear_all_ask_btn", use_container_width=True):
                    st.session_state["confirm_clear_all"] = True
                    st.rerun()

        kb_total = ctx.get("kb_total", 0) if ctx else 0
        provider_label = (ctx.get("model_info", {}).get("provider", "gemini") or "gemini").upper() if ctx else "AI"
        _render_html(
            f"""
            <div class="sidebar-kb-summary">
            <span class="sidebar-kb-label">Knowledge Base · {kb_total} Topics</span>
            <span class="sidebar-kb-pill">{html.escape(provider_label)}</span>
            </div>
            <div class="sidebar-profile-card">
            <div class="sidebar-profile-avatar">DB<span class="sidebar-profile-dot"></span></div>
            <div>
            <div class="sidebar-profile-name">Daily Brew Workspace</div>
            <div class="sidebar-profile-role">Customer Support · Live AI</div>
            </div>
            </div>
            """
        )


def _render_compact_header(ctx: dict[str, Any] | None = None) -> None:
    kb_total = ctx.get("kb_total", 0) if ctx else 0
    kb_pill = (
        f'<span class="header-meta-pill"><span class="header-meta-dot"></span>{kb_total} KB Articles</span>'
        if kb_total
        else ""
    )
    _render_html(
        f"""
        <div class="saas-header-bar">
        <div class="saas-header-left">
        {_BREW_BUDDY_AVATAR_SVG}
        <div style="min-width:0;">
        <div class="saas-header-title-row">
        <div class="saas-header-title">Brew Buddy</div>
        <span class="saas-header-badge">Official Support</span>
        </div>
        <div class="saas-header-sub">Daily Brew AI Concierge · Brewing, Storage &amp; Order Support</div>
        </div>
        </div>
        <div class="saas-header-right">
        {kb_pill}
        <span class="status-pill"><span class="status-dot"></span> Online</span>
        </div>
        </div>
        """
    )


def _render_welcome_screen(id_to_topic: dict[str, str], store: ChatHistoryStore) -> None:
    _render_html(
        f"""
        <div class="welcome-hero">
        {_WELCOME_CUP_SVG}
        <span class="welcome-badge"><span class="welcome-badge-dot"></span>Daily Brew · Always Fresh &amp; Grounded</span>
        <h1 class="welcome-title">Brew Buddy ☕</h1>
        <p class="welcome-sub">Your Daily Brew Assistant</p>
        <p class="welcome-prompt">Hello! How can I help you today?</p>
        </div>
        """
    )

    _render_html('<div class="suggestions-heading">Suggested Questions</div>')
    with st.container(key="welcome_suggestions_grid"):
        c1, c2 = st.columns(2, gap="medium")
        for idx, (icon, question) in enumerate(WELCOME_SUGGESTIONS):
            col = c1 if idx % 2 == 0 else c2
            with col:
                if st.button(
                    f"{icon}  {question}",
                    key=f"welcome_sug_{idx}",
                    use_container_width=True,
                ):
                    _submit_question(question, id_to_topic, store)
                    st.rerun()


def _render_conversation_messages(
    conv_id: str,
    messages: list[dict[str, Any]],
    id_to_topic: dict[str, str],
    store: ChatHistoryStore,
) -> None:
    last_assistant_idx = max(
        (i for i, m in enumerate(messages) if m["role"] == "assistant"),
        default=-1,
    )

    for idx, msg in enumerate(messages):
        msg_id = msg["id"]
        role = msg["role"]
        ts = html.escape(msg.get("timestamp") or "")

        if role == "user":
            with st.chat_message("user", avatar=":material/person:"):
                _render_html('<div class="role-flag-user"></div>')
                if st.session_state.get("editing_msg_id") == msg_id:
                    edited_text = st.text_area(
                        "Edit message",
                        value=msg["content"],
                        key=f"edit_input_{msg_id}",
                        label_visibility="collapsed",
                        height=90,
                    )
                    with st.container(key=f"edit_actions_{msg_id}", horizontal=True, gap="small"):
                        if st.button("Save & Resend", key=f"edit_save_{msg_id}", type="primary"):
                            _edit_and_resend_message(conv_id, msg_id, edited_text, id_to_topic, store)
                            st.rerun()
                        if st.button("Cancel", key=f"edit_cancel_{msg_id}"):
                            st.session_state["editing_msg_id"] = None
                            st.rerun()
                else:
                    st.markdown(msg["content"])
                _render_html(f'<div class="msg-time">You · {ts}</div>')

            if st.session_state.get("editing_msg_id") != msg_id:
                with st.container(key=f"user_edit_bar_{msg_id}", horizontal=True, gap="small"):
                    if st.button("✏️", key=f"edit_{msg_id}", help="Edit message"):
                        st.session_state["editing_msg_id"] = msg_id
                        st.rerun()
            continue

        with st.chat_message("assistant", avatar=":material/local_cafe:"):
            _render_html('<div class="role-flag-ai"></div>')
            st.markdown(msg["content"])

            topics = [str(t).strip() for t in (msg.get("topics") or []) if str(t).strip()]
            if topics:
                badges_html = "".join(
                    f'<span class="kb-topic-badge"><span class="kb-badge-dot"></span>{html.escape(topic)}</span>'
                    for topic in topics
                )
                _render_html(
                    f'<div class="kb-badges-row"><span class="kb-badges-label">Sources</span>{badges_html}</div>'
                )

            perf_parts: list[str] = []
            latency_val = msg.get("latency")
            if isinstance(latency_val, (int, float)):
                perf_parts.append(f"{latency_val:.2f}s")
            in_tok = msg.get("input_tokens")
            out_tok = msg.get("output_tokens")
            if isinstance(in_tok, int) and isinstance(out_tok, int):
                perf_parts.append(f"{in_tok + out_tok} tok")
            perf_pill = (
                f'<span class="msg-perf-pill">{" · ".join(perf_parts)}</span>'
                if perf_parts
                else ""
            )
            _render_html(
                f'<div class="msg-meta-row"><span class="msg-time">Brew Buddy · {ts}</span>{perf_pill}</div>'
            )

            feedback = msg.get("feedback")
            is_copied = st.session_state.get("copy_open_msg_id") == msg_id

            with st.container(key=f"ai_toolbar_{msg_id}", horizontal=True, gap="small"):
                copy_label = "📋 ✓" if is_copied else "📋"
                if st.button(
                    copy_label,
                    key=f"copy_{msg_id}",
                    help="Copied!" if is_copied else "Copy response",
                    type="primary" if is_copied else "secondary",
                ):
                    st.session_state["copy_open_msg_id"] = None if is_copied else msg_id
                    st.session_state["copied_msg_id"] = None if is_copied else msg_id
                    if not is_copied:
                        st.toast("Response copied to clipboard", icon="📋")
                    st.rerun()

                if st.button(
                    "👍 ✓" if feedback == "helpful" else "👍",
                    key=f"up_{msg_id}",
                    help="Helpful response",
                    type="primary" if feedback == "helpful" else "secondary",
                ):
                    new_fb = None if feedback == "helpful" else "helpful"
                    store.set_message_feedback(msg_id, new_fb)
                    st.toast("Marked helpful" if new_fb else "Feedback cleared", icon="👍")
                    st.rerun()

                if st.button(
                    "👎 ✓" if feedback == "not_helpful" else "👎",
                    key=f"down_{msg_id}",
                    help="Not helpful",
                    type="primary" if feedback == "not_helpful" else "secondary",
                ):
                    new_fb = None if feedback == "not_helpful" else "not_helpful"
                    store.set_message_feedback(msg_id, new_fb)
                    st.toast("Feedback noted" if new_fb else "Feedback cleared", icon="👎")
                    st.rerun()

                if idx == last_assistant_idx:
                    if st.button("↻", key=f"regen_{msg_id}", help="Regenerate response"):
                        _regenerate_last_response(conv_id, id_to_topic, store)
                        st.rerun()

            if is_copied:
                st.code(msg["content"], language=None)
                if st.session_state.get("copied_msg_id") == msg_id:
                    st.session_state["copied_msg_id"] = None
                    encoded = json.dumps(msg["content"])
                    components.html(
                        f"<script>navigator.clipboard && navigator.clipboard.writeText({encoded}).catch(()=>{{}});</script>",
                        height=0,
                    )


def _scroll_to_latest() -> None:
    nonce = st.session_state.get("scroll_nonce", 0)
    if nonce <= 0:
        return
    components.html(
        f"""
        <script data-nonce="{nonce}">
        const doc = window.parent.document;
        const container = doc.querySelector('[data-testid="stAppViewContainer"]');
        if (container) {{
            container.scrollTo({{ top: container.scrollHeight, behavior: 'smooth' }});
        }}
        </script>
        """,
        height=0,
    )


def main() -> None:
    """Render the Daily Brew - Brew Buddy SaaS Streamlit app."""
    st.set_page_config(
        page_title="Brew Buddy | Daily Brew",
        page_icon="☕",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _render_html(CUSTOM_CSS)

    _init_session_state()
    store = get_history_store()
    ctx = get_sidebar_context()
    _render_sidebar(store, ctx)

    active_conv_id = st.session_state.get("active_conversation_id")
    active_conv = store.get_conversation(active_conv_id) if active_conv_id else None
    if active_conv_id and active_conv is None:
        st.session_state["active_conversation_id"] = None
        active_conv_id = None

    _render_compact_header(ctx)

    if ctx["model_info"]["config_error"]:
        st.warning(
            "API key not configured yet. Add `GEMINI_API_KEY` or `GROQ_API_KEY` to `.env` to enable live AI responses."
        )

    messages = store.get_messages(active_conv_id) if active_conv_id else []
    if not messages:
        _render_welcome_screen(ctx["id_to_topic"], store)
    else:
        _render_conversation_messages(active_conv_id, messages, ctx["id_to_topic"], store)

    if st.session_state.get("last_error"):
        st.error(st.session_state["last_error"])
        if st.session_state.get("failed_question"):
            with st.container(key="retry_failed_bar", horizontal=True, gap="small"):
                if st.button("↻ Retry message", key="retry_failed_btn"):
                    failed_q = st.session_state.get("failed_question") or ""
                    _submit_question(failed_q, ctx["id_to_topic"], store)
                    st.rerun()
                if st.button("Dismiss", key="dismiss_error_btn"):
                    st.session_state["last_error"] = None
                    st.session_state["failed_question"] = None
                    st.rerun()

    _scroll_to_latest()

    prompt = st.chat_input(
        "Message Brew Buddy...",
        key="chat_question_input",
        disabled=bool(st.session_state.get("is_processing")),
    )
    if prompt is not None:
        _submit_question(prompt, ctx["id_to_topic"], store)
        st.rerun()


if __name__ == "__main__":
    main()
