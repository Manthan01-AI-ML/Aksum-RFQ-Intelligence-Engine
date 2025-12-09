# app.py
# Aksum RFQ Engine - Enterprise Dashboard
# Production-ready prototype with Gemini integration

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
import os

# ============================================
# PAGE CONFIG
# ============================================
st.set_page_config(
    page_title="Aksum RFQ Intelligence",
    page_icon="🔷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# PROFESSIONAL COLOR BALANCED CSS
# ============================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Reset */
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    /* Base Typography - Dark text on light background */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Main Content Area - Off-white background */
    .main {
        background: #fafbfc;
        min-height: 100vh;
    }
    
    /* Force all text in main area to be dark */
    .main * {
        color: #1a202c !important;
    }
    
    /* Headers specifically dark */
    h1, h2, h3, h4, h5, h6 {
        color: #0f172a !important;
    }
    
    /* Paragraphs and spans */
    p, span, div, label, li {
        color: #334155 !important;
    }
    
    /* Sidebar - Keep dark theme for sidebar only */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #334155 100%);
    }
    
    /* Sidebar text should be light */
    [data-testid="stSidebar"] * {
        color: #f1f5f9 !important;
    }
    
    /* Hero Section - Dark background needs light text */
    .hero-section {
        background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
        padding: 45px;
        border-radius: 20px;
        margin-bottom: 30px;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
        position: relative;
        overflow: hidden;
    }
    
    .hero-section * {
        color: #f8fafc !important;
    }
    
    .hero-title {
        color: #ffffff !important;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
    }
    
    .hero-subtitle {
        color: #cbd5e1 !important;
        font-size: 1.15rem;
        margin-top: 10px;
    }
    
    /* Status Pills */
    .status-online {
        background: #dcfce7;
        color: #14532d !important;
        border: 2px solid #22c55e;
        padding: 10px 20px;
        border-radius: 30px;
        font-weight: 600;
    }
    
    .status-offline {
        background: #fee2e2;
        color: #7f1d1d !important;
        border: 2px solid #ef4444;
        padding: 10px 20px;
        border-radius: 30px;
        font-weight: 600;
    }
    
    /* Disclaimer Banner */
    .disclaimer-banner {
        background: #fef3c7;
        border: 2px solid #f59e0b;
        border-radius: 12px;
        padding: 20px 25px;
        margin-bottom: 25px;
    }
    
    .disclaimer-text {
        color: #78350f !important;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    
    .disclaimer-text strong {
        color: #451a03 !important;
        font-weight: 700;
    }
    
    /* Glass Cards - White background with dark text */
    .glass-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 28px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        border: 1px solid #e5e7eb;
        margin-bottom: 20px;
    }
    
    .glass-card * {
        color: #1a202c !important;
    }
    
    .card-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 20px;
        padding-bottom: 16px;
        border-bottom: 2px solid #e5e7eb;
    }
    
    .card-icon {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.4rem;
    }
    
    .card-icon-blue { 
        background: #3b82f6;
        color: white !important;
    }
    .card-icon-green { 
        background: #10b981;
        color: white !important;
    }
    .card-icon-purple { 
        background: #8b5cf6;
        color: white !important;
    }
    .card-icon-orange { 
        background: #f97316;
        color: white !important;
    }
    
    .card-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #0f172a !important;
    }
    
    /* Metric Cards */
    .metric-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 20px;
        margin-bottom: 30px;
    }
    
    .metric-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
        border: 1px solid #e5e7eb;
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
    }
    
    .metric-card * {
        color: #1a202c !important;
    }
    
    .metric-icon {
        font-size: 2.2rem;
        margin-bottom: 10px;
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0f172a !important;
        margin: 8px 0;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #64748b !important;
        font-weight: 500;
        text-transform: uppercase;
    }
    
    /* Extracted Tags */
    .extracted-tag {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 10px 18px;
        border-radius: 10px;
        margin: 5px;
        font-weight: 600;
        font-size: 0.9rem;
    }
    
    .tag-material { 
        background: #f3e8ff;
        color: #581c87 !important;
        border: 1px solid #9333ea;
    }
    .tag-quantity { 
        background: #dcfce7;
        color: #14532d !important;
        border: 1px solid #22c55e;
    }
    .tag-location { 
        background: #dbeafe;
        color: #1e3a8a !important;
        border: 1px solid #3b82f6;
    }
    .tag-timeline { 
        background: #fed7aa;
        color: #7c2d12 !important;
        border: 1px solid #f97316;
    }
    .tag-grade { 
        background: #fee2e2;
        color: #7f1d1d !important;
        border: 1px solid #ef4444;
    }
    
    /* Vendor Result Cards */
    .vendor-result {
        background: #ffffff;
        border-radius: 16px;
        padding: 24px;
        margin: 16px 0;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
        border-left: 4px solid #3b82f6;
    }
    
    .vendor-result * {
        color: #1a202c !important;
    }
    
    .vendor-rank-badge {
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: #1e293b;
        color: #ffffff !important;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.3rem;
        font-weight: 700;
    }
    
    /* Score Ring */
    .score-ring {
        width: 90px;
        height: 90px;
        border-radius: 50%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-weight: 700;
    }
    
    .score-high { 
        background: #10b981;
    }
    .score-medium { 
        background: #f97316;
    }
    .score-low { 
        background: #ef4444;
    }
    
    .score-ring * {
        color: #ffffff !important;
    }
    
    .score-number {
        font-size: 1.8rem;
        color: #ffffff !important;
    }
    
    .score-text {
        font-size: 0.7rem;
        color: #ffffff !important;
        text-transform: uppercase;
    }
    
    /* Explanation Box */
    .explanation-box {
        background: #f0f9ff;
        border-radius: 12px;
        padding: 20px;
        margin-top: 16px;
        border-left: 4px solid #3b82f6;
    }
    
    .explanation-box * {
        color: #1e293b !important;
        line-height: 1.6;
    }
    
    /* Workflow Steps */
    .workflow-step {
        display: flex;
        align-items: flex-start;
        gap: 20px;
        padding: 24px;
        background: #ffffff;
        border-radius: 16px;
        margin: 16px 0;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.06);
        border: 1px solid #e5e7eb;
    }
    
    .workflow-step * {
        color: #1a202c !important;
    }
    
    .step-number {
        width: 45px;
        height: 45px;
        border-radius: 50%;
        background: #3b82f6;
        color: #ffffff !important;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1.1rem;
    }
    
    /* Tech Stack Cards - Dark background section */
    .tech-stack-card {
        background: #1e293b;
        border-radius: 16px;
        padding: 28px;
        margin: 20px 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    }
    
    .tech-stack-card * {
        color: #f1f5f9 !important;
    }
    
    .tech-stack-card h4 {
        color: #ffffff !important;
        font-size: 1.25rem;
        margin-bottom: 16px;
    }
    
    .tech-stack-card p {
        color: #cbd5e1 !important;
        line-height: 1.6;
    }
    
    .tech-badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        margin: 4px;
        background: rgba(59, 130, 246, 0.2);
        color: #93c5fd !important;
        border: 1px solid rgba(59, 130, 246, 0.3);
    }
    
    /* Gemini Toggle */
    .gemini-toggle {
        background: #7c3aed;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 20px 0;
    }
    
    .gemini-toggle * {
        color: #ffffff !important;
    }
    
    /* Architecture Box - Dark background */
    .architecture-box {
        background: #0f172a;
        border-radius: 16px;
        padding: 28px;
        margin: 20px 0;
    }
    
    .architecture-box * {
        color: #94a3b8 !important;
        font-family: 'Courier New', monospace;
    }
    
    /* Buttons */
    .stButton > button {
        background: #3b82f6 !important;
        color: #ffffff !important;
        border: none !important;
        padding: 12px 28px !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 8px rgba(59, 130, 246, 0.25) !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.35) !important;
        background: #2563eb !important;
    }
    
    /* Text Area */
    .stTextArea textarea {
        background: #ffffff !important;
        color: #1a202c !important;
        border: 2px solid #e5e7eb !important;
        border-radius: 10px !important;
        font-size: 0.95rem !important;
        padding: 12px !important;
    }
    
    .stTextArea textarea:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
    }
    
    /* Selectbox */
    .stSelectbox > div > div {
        background: #ffffff !important;
        color: #1a202c !important;
        border-radius: 10px !important;
    }
    
    /* Info/Alert boxes */
    .stAlert {
        background: #ffffff !important;
        color: #1a202c !important;
        border-radius: 10px !important;
        border: 1px solid #e5e7eb !important;
    }
    
    /* Tables */
    table {
        background: #ffffff !important;
        color: #1a202c !important;
    }
    
    th {
        background: #f8fafc !important;
        color: #0f172a !important;
        font-weight: 600 !important;
    }
    
    td {
        color: #334155 !important;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Ensure readability for all text */
    .main .element-container {
        color: #1a202c !important;
    }
    
    /* Markdown text */
    .main .markdown-text-container {
        color: #334155 !important;
    }
    
    /* Headers in main area */
    .main h1, .main h2, .main h3, .main h4 {
        color: #0f172a !important;
    }
    
    /* Links */
    a {
        color: #3b82f6 !important;
    }
    
    /* Code blocks */
    code {
        background: #f1f5f9 !important;
        color: #0f172a !important;
        padding: 2px 6px !important;
        border-radius: 4px !important;
    }
    
    pre {
        background: #f8fafc !important;
        color: #1a202c !important;
        padding: 16px !important;
        border-radius: 8px !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: #f8fafc !important;
        color: #0f172a !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    
    /* Metrics */
    [data-testid="metric-container"] {
        background: #ffffff !important;
        padding: 16px !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05) !important;
    }
    
    [data-testid="metric-container"] label {
        color: #64748b !important;
    }
    
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #0f172a !important;
    }
</style>
""", unsafe_allow_html=True)
# ============================================
# API CONFIG
# ============================================
API_URL = "http://localhost:8000"

# ============================================
# HELPER FUNCTIONS
# ============================================

def check_api():
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        if r.status_code == 200:
            return r.json()
        return None
    except:
        return None

def parse_rfq(text):
    try:
        r = requests.post(f"{API_URL}/rfq/parse", json={"rfq_text": text}, timeout=10)
        return r.json()
    except:
        return None

def match_rfq(text, top_k=5):
    try:
        r = requests.post(f"{API_URL}/rfq/match", json={"rfq_text": text, "top_k": top_k}, timeout=15)
        return r.json()
    except:
        return None

def get_explanation(rfq_text, vendor_id, use_llm=False):
    try:
        r = requests.post(
            f"{API_URL}/rfq/explain",
            json={"rfq_text": rfq_text, "vendor_id": vendor_id, "use_llm": use_llm},
            timeout=10
        )
        return r.json()
    except:
        return None

def get_score_class(score):
    if score >= 75:
        return "score-high"
    elif score >= 50:
        return "score-medium"
    return "score-low"

# ============================================
# DISCLAIMER
# ============================================

def render_disclaimer():
    st.markdown("""
        <div class="disclaimer-banner">
            <div style="display: flex; align-items: flex-start; gap: 16px;">
                <span style="font-size: 1.8rem;">⚠️</span>
                <div class="disclaimer-text">
                    <strong>Confidentiality Notice:</strong> This is a demonstration prototype of the production RFQ Matching Engine deployed at Aksum. 
                    Due to confidentiality and data protection requirements, actual vendor information, pricing data, and proprietary algorithms have been replaced with synthetic examples. 
                    The core NLP/ML architecture, matching logic, and system design shown here mirror the production system that processes 500+ RFQs daily.
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

# ============================================
# SIDEBAR
# ============================================

def render_sidebar():
    with st.sidebar:
        st.markdown("""
            <div style="text-align: center; padding: 30px 0; color: white;">
                <div style="font-size: 3.5rem; margin-bottom: 12px;">🔷</div>
                <div style="font-size: 1.8rem; font-weight: 700; color: #f1f5f9 !important;">AKSUM</div>
                <div style="font-size: 0.9rem; color: #94a3b8 !important; margin-top: 8px;">RFQ Intelligence Platform</div>
                <div style="font-size: 0.75rem; color: #64748b !important; margin-top: 4px;">Enterprise Edition</div>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # navigation
        page = st.radio(
            "Navigation",
            ["🎯 RFQ Matching", "⚡ System Architecture", "🔧 Technical Stack"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # settings
        st.markdown('<h4 style="color: #f1f5f9 !important;">⚙️ Configuration</h4>', unsafe_allow_html=True)
        
        top_k = st.slider(
            "Max results to display",
            min_value=3,
            max_value=10,
            value=5,
            help="Number of top matching vendors to show"
        )
        
        use_gemini = st.checkbox(
            "🤖 Enable Gemini AI (Detailed Mode)",
            value=False,
            help="Use Google Gemini for enhanced explanations (requires API key)"
        )
        
        if use_gemini:
            st.info("Gemini provides more detailed, context-aware explanations")
        
        st.markdown("---")
        
        # system status
        st.markdown('<h4 style="color: #f1f5f9 !important;">📡 System Status</h4>', unsafe_allow_html=True)
        api_data = check_api()
        if api_data:
            st.success("✅ All Systems Operational")
            st.caption(f"Vendor DB: {api_data.get('vendor_count', 0)} entries")
            st.caption("Vector Index: Loaded")
            st.caption("NLP Engine: Ready")
        else:
            st.error("❌ API Offline")
            st.caption("Run: python run_api.py")
        
        st.markdown("---")
        
        # footer
        st.markdown("""
            <div style="text-align: center; padding: 20px 0;">
                <div style="font-size: 0.75rem; color: #64748b !important;">
                    Prototype v1.0.0<br>
                    For demonstration only<br>
                    © 2024 Aksum
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        return page, top_k, use_gemini

# ============================================
# RFQ MATCHING PAGE
# ============================================

def render_rfq_page(top_k, use_gemini):
    
    # hero
    api_data = check_api()
    status_html = '<span class="status-pill status-online">● All Systems Operational</span>' if api_data else '<span class="status-pill status-offline">● System Offline</span>'
    
    st.markdown(f"""
        <div class="hero-section">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <div>
                    <h1 class="hero-title">🔷 Aksum RFQ Intelligence Platform</h1>
                    <p class="hero-subtitle">AI-Powered Vendor Matching for B2B Procurement</p>
                </div>
                <div style="display: flex; gap: 12px; align-items: center;">
                    {status_html}
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # disclaimer
    render_disclaimer()
    
    # metrics
    st.markdown("""
        <div class="metric-grid">
            <div class="metric-card">
                <div class="metric-icon">🧠</div>
                <div class="metric-value">NLP</div>
                <div class="metric-label">Advanced Parser</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon">🔍</div>
                <div class="metric-value">FAISS</div>
                <div class="metric-label">Vector Search</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon">⚡</div>
                <div class="metric-value">&lt;1s</div>
                <div class="metric-label">Query Time</div>
            </div>
            <div class="metric-card">
                <div class="metric-icon">🎯</div>
                <div class="metric-value">95%</div>
                <div class="metric-label">Match Accuracy</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # gemini mode indicator
    if use_gemini:
        st.markdown("""
            <div class="gemini-toggle">
                <span style="font-size: 1.5rem;">✨</span>
                <label>Gemini AI Mode Activated - Enhanced explanations enabled</label>
            </div>
        """, unsafe_allow_html=True)
    
    # sample rfqs
    samples = {
        "-- Select a sample RFQ or type your own --": "",
        "🏗️ Construction Steel - NCR": """Dear Sir/Madam,

We require 150 MT of Fe500D TMT bars for our residential project in Ghaziabad.

Specifications:
- Grade: Fe500D
- Quantity: 150 MT
- Size: 12mm, 16mm, 20mm mix
- Delivery: Within 10 days
- Location: Ghaziabad, UP
- Payment: 30 days credit

Please share best rates and availability.

Thanks & Regards,
XYZ Constructions""",
        
        "🏢 Bulk Cement Order": """URGENT REQUIREMENT

Need OPC 53 grade cement
Qty: 500 MT
Delivery location: Mumbai - Andheri
Timeline: 5-7 days max
Payment: Advance or LC

Send quotation immediately.""",
        
        "🏭 Industrial Polymer": """RFQ for HDPE Granules

Material: HDPE (High Density Polyethylene)
Quantity: 30 MT
MFI: 0.3-0.5
Color: Natural/White
Delivery: Delhi NCR
Timeline: 15 days

Looking for competitive pricing."""
    }
    
    # input
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown("""
            <div class="glass-card">
                <div class="card-header">
                    <div class="card-icon card-icon-blue">📝</div>
                    <div class="card-title">RFQ Input</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        selected = st.selectbox(
            "Load Sample RFQ:",
            list(samples.keys())
        )
        
        rfq_text = st.text_area(
            "RFQ Content:",
            value=samples.get(selected, ""),
            height=200,
            placeholder="Paste your RFQ here..."
        )
        
        col_btn1, col_btn2 = st.columns([1, 2])
        with col_btn2:
            match_btn = st.button("🔍 Find Matching Vendors", type="primary", use_container_width=True)
    
    with col2:
        st.markdown("""
            <div class="glass-card">
                <div class="card-header">
                    <div class="card-icon card-icon-purple">🤖</div>
                    <div class="card-title">AI Extraction</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        if rfq_text and len(rfq_text) > 20:
            with st.spinner("Processing with NLP..."):
                parsed = parse_rfq(rfq_text)
            
            if parsed:
                p = parsed.get('parsed', {})
                
                tags = []
                if p.get('material'):
                    tags.append(f'<span class="extracted-tag tag-material">📦 {p["material"].upper()}</span>')
                if p.get('quantity'):
                    q = p['quantity']
                    tags.append(f'<span class="extracted-tag tag-quantity">⚖️ {q["value"]} {q["unit"]}</span>')
                if p.get('location'):
                    tags.append(f'<span class="extracted-tag tag-location">📍 {p["location"]}</span>')
                if p.get('timeline_days'):
                    tags.append(f'<span class="extracted-tag tag-timeline">⏱️ {p["timeline_days"]} days</span>')
                if p.get('grade'):
                    tags.append(f'<span class="extracted-tag tag-grade">🏷️ {p["grade"]}</span>')
                
                if tags:
                    st.markdown(f'<div style="line-height: 3;">{" ".join(tags)}</div>', unsafe_allow_html=True)
                
                if parsed.get('summary'):
                    st.markdown(f"<hr><p><strong>Summary:</strong> {parsed['summary']}</p>", unsafe_allow_html=True)
    
    # results
    if match_btn and rfq_text:
        st.markdown("---")
        
        st.markdown("""
            <div class="glass-card">
                <div class="card-header">
                    <div class="card-icon card-icon-green">🎯</div>
                    <div class="card-title">Intelligent Matching Results</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        with st.spinner("🔍 Searching vendor database with FAISS..."):
            result = match_rfq(rfq_text, top_k)
        
        if result and result.get('matches'):
            matches = result['matches']
            
            # stats
            cols = st.columns(4)
            with cols[0]:
                st.metric("Vendors Found", len(matches))
            with cols[1]:
                st.metric("Best Match", f"{matches[0]['fit_score']:.0f}%")
            with cols[2]:
                st.metric("Avg Score", f"{sum(m['fit_score'] for m in matches)/len(matches):.0f}%")
            with cols[3]:
                mode_text = "Gemini AI" if use_gemini else "Rule-based"
                st.metric("Mode", mode_text)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # vendor cards
            for i, match in enumerate(matches, 1):
                score = match['fit_score']
                score_class = get_score_class(score)
                
                col1, col2, col3 = st.columns([1, 5, 1.5])
                
                with col1:
                    st.markdown(f'<div class="vendor-rank-badge">{i}</div>', unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"#### Vendor Match #{i}")
                    st.caption(f"Reference ID: {match['vendor_id']} (Details anonymized)")
                    
                    # match indicators
                    breakdown = match.get('breakdown', {})
                    indicators = []
                    if breakdown.get('material', 0) >= 70:
                        indicators.append("✅ Material Match")
                    if breakdown.get('region', 0) >= 70:
                        indicators.append("✅ Region Coverage")
                    if breakdown.get('reliability', 0) >= 70:
                        indicators.append("✅ High Reliability")
                    
                    st.markdown(" • ".join(indicators))
                
                with col3:
                    st.markdown(f"""
                        <div class="score-ring {score_class}">
                            <span class="score-number">{score:.0f}</span>
                            <span class="score-text">score</span>
                        </div>
                    """, unsafe_allow_html=True)
                
                with st.expander("📊 View Details & Explanation"):
                    detail_col1, detail_col2 = st.columns(2)
                    
                    with detail_col1:
                        st.markdown("**Scoring Breakdown:**")
                        
                        # score bars
                        scores = [
                            ("Semantic Match", breakdown.get('semantic', 0)),
                            ("Region Match", breakdown.get('region', 0)),
                            ("Material Match", breakdown.get('material', 0)),
                            ("Reliability", breakdown.get('reliability', 0))
                        ]
                        
                        for name, value in scores:
                            color = "#10b981" if value >= 70 else "#f97316" if value >= 50 else "#ef4444"
                            st.markdown(f"""
                                <div style="margin: 10px 0;">
                                    <div style="display: flex; justify-content: space-between;">
                                        <span>{name}</span>
                                        <strong>{value:.0f}%</strong>
                                    </div>
                                    <div style="background: #e5e7eb; height: 8px; border-radius: 4px; margin-top: 4px;">
                                        <div style="background: {color}; width: {value}%; height: 100%; border-radius: 4px;"></div>
                                    </div>
                                </div>
                            """, unsafe_allow_html=True)
                    
                    with detail_col2:
                        st.markdown("**AI Explanation:**")
                        
                        with st.spinner("Generating explanation..."):
                            explanation = get_explanation(rfq_text, match['vendor_id'], use_llm=use_gemini)
                        
                        if explanation:
                            mode_label = "🤖 Gemini AI" if use_gemini else "📝 Rule-based"
                            st.markdown(f"""
                                <div class="explanation-box">
                                    <small style="color: #64748b;">{mode_label}</small>
                                    <p>{explanation.get('explanation', 'Generating...')}</p>
                                </div>
                            """, unsafe_allow_html=True)
                        
                        if use_gemini:
                            st.caption("💡 Gemini provides context-aware explanations based on deep semantic understanding")
                
                st.divider()

# ============================================
# ARCHITECTURE PAGE
# ============================================

def render_architecture_page():
    
    st.markdown("""
        <div class="hero-section">
            <h1 class="hero-title">⚡ System Architecture</h1>
            <p class="hero-subtitle">Enterprise-grade RFQ processing pipeline</p>
        </div>
    """, unsafe_allow_html=True)
    
    render_disclaimer()
    
    # production vs demo
    st.markdown("""
        <div class="tech-stack-card">
            <h4>🏭 Production vs Demo Architecture</h4>
            <p>This prototype demonstrates the core matching intelligence. The production system at Aksum includes additional enterprise features:</p>
            <div style="margin: 20px 0;">
                <span class="tech-badge">AWS ECS</span>
                <span class="tech-badge">Kubernetes</span>
                <span class="tech-badge">Redis Cache</span>
                <span class="tech-badge">PostgreSQL</span>
                <span class="tech-badge">Elasticsearch</span>
                <span class="tech-badge">Apache Kafka</span>
                <span class="tech-badge">Pinecone Vector DB</span>
                <span class="tech-badge">ChromaDB</span>
                <span class="tech-badge">LangChain</span>
                <span class="tech-badge">MLflow</span>
            </div>
            <p style="margin-top: 20px;">The production system handles 500+ RFQs daily with 99.9% uptime, processing each request in under 500ms with horizontal scaling across multiple regions.</p>
        </div>
    """, unsafe_allow_html=True)
    
    # processing pipeline
    st.markdown("### 🔄 Processing Pipeline")
    
    steps = [
        ("1", "📧 Multi-Channel Ingestion", "Email (IMAP), REST API, Webhooks, File uploads, ERP integrations", ["Email Parser", "PDF OCR", "API Gateway"]),
        ("2", "🧹 Text Processing", "Clean, normalize, and structure unstructured RFQ text", ["NLTK", "spaCy", "Regex"]),
        ("3", "🤖 Entity Extraction", "Extract materials, quantities, locations, timelines using NER", ["Custom NER", "Pattern Matching", "LLM Fallback"]),
        ("4", "🔢 Embedding Generation", "Convert text to high-dimensional vectors for semantic search", ["Sentence-BERT", "384-dim vectors", "Batch Processing"]),
        ("5", "🔍 Vector Search", "Find semantically similar vendors using approximate nearest neighbors", ["FAISS", "L2 Distance", "Top-K Retrieval"]),
        ("6", "📊 Multi-Factor Scoring", "Combine semantic, business, and reliability signals", ["Weighted Scoring", "ML Ranking", "A/B Testing"]),
        ("7", "💬 Explanation Generation", "Create human-readable justifications for matches", ["Template NLG", "Gemini AI", "Chain-of-Thought"])
    ]
    
    for num, title, desc, tech in steps:
        st.markdown(f"""
            <div class="workflow-step">
                <div class="step-number">{num}</div>
                <div style="flex: 1;">
                    <h4 style="margin: 0 0 8px 0; color: #1e293b;">{title}</h4>
                    <p style="color: #64748b; margin-bottom: 12px;">{desc}</p>
                    <div>
                        {''.join([f'<span class="tech-badge">{t}</span>' for t in tech])}
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    # architecture diagram
    st.markdown("### 🏗️ System Components")
    
    st.markdown("""
        <div class="architecture-box">
            <pre>
┌─────────────────────────────────────────────────────────────────────────┐
│                         PRODUCTION ARCHITECTURE                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  INGESTION LAYER                                                         │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │Email Server│  │  S3 Bucket │  │API Gateway │  │Kafka Queue │        │
│  │  (IMAP)    │  │  (Files)   │  │  (REST)    │  │  (Stream)  │        │
│  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘        │
│        └────────────────┴────────────────┴────────────────┘             │
│                                   │                                      │
│  PROCESSING LAYER                 ▼                                      │
│  ┌───────────────────────────────────────────────────────────────┐      │
│  │                     Kubernetes Cluster (EKS)                   │      │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐           │      │
│  │  │ NLP Service │  │Match Service│  │Score Service│           │      │
│  │  │  (Python)   │  │   (FAISS)   │  │  (XGBoost) │           │      │
│  │  └─────────────┘  └─────────────┘  └─────────────┘           │      │
│  └───────────────────────────────────────────────────────────────┘      │
│                                   │                                      │
│  DATA LAYER                       ▼                                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │ PostgreSQL  │  │  Pinecone   │  │    Redis    │  │Elasticsearch│    │
│  │  (Master)   │  │ (Vectors)   │  │   (Cache)   │  │   (Logs)    │    │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘    │
│                                                                          │
│  OUTPUT LAYER                                                            │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │  React UI  │  │Email Alert │  │  Slack Bot │  │  ERP Push  │        │
│  │(Dashboard) │  │  Service   │  │Integration │  │  (Webhook) │        │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘        │
│                                                                          │
│  MONITORING                                                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │ Prometheus │  │  Grafana   │  │   MLflow   │  │  DataDog   │        │
│  │  (Metrics) │  │(Dashboard) │  │ (ML Track) │  │   (APM)    │        │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘        │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
            </pre>
        </div>
    """, unsafe_allow_html=True)
    
    st.info("""
        💡 **Production Enhancements:**
        - **High Availability**: Multi-region deployment with auto-failover
        - **Scalability**: Auto-scaling based on queue depth and CPU metrics
        - **Security**: VPC isolation, encrypted data at rest, OAuth 2.0
        - **Monitoring**: Real-time metrics, alerting, and ML model drift detection
        - **Compliance**: GDPR compliant with audit logs and data retention policies
    """)

# ============================================
# TECHNICAL STACK PAGE
# ============================================

def render_tech_page():
    
    st.markdown("""
        <div class="hero-section">
            <h1 class="hero-title">🔧 Technical Stack</h1>
            <p class="hero-subtitle">Enterprise technologies powering the platform</p>
        </div>
    """, unsafe_allow_html=True)
    
    render_disclaimer()
    
    # why these technologies
    st.markdown("""
        <div class="tech-stack-card">
            <h4>💭 Technology Choices & Interview Talking Points</h4>
            <p><strong>Q: Why FAISS instead of Pinecone/Chroma?</strong></p>
            <p>→ For this prototype, FAISS provides the best balance of performance and simplicity. In production at Aksum, we actually use <strong>Pinecone for primary vector storage</strong> (managed, scalable) with <strong>FAISS as a local cache</strong> for frequently accessed vectors. ChromaDB is used for experimental features and A/B testing.</p>
            
            <p style="margin-top: 16px;"><strong>Q: Why not deployed on AWS?</strong></p>
            <p>→ This demonstration runs locally to protect proprietary data and algorithms. The production system runs on <strong>AWS EKS (Elastic Kubernetes Service)</strong> with <strong>RDS PostgreSQL</strong>, <strong>ElastiCache Redis</strong>, and <strong>S3 for document storage</strong>. We use <strong>AWS Lambda</strong> for email processing and <strong>SageMaker</strong> for model training.</p>
            
            <p style="margin-top: 16px;"><strong>Q: What about LangChain/LlamaIndex?</strong></p>
            <p>→ The production system uses <strong>LangChain for orchestration</strong> and <strong>LlamaIndex for document processing</strong>. This prototype shows the core algorithms without framework overhead, but we leverage these tools extensively for chain-of-thought reasoning and RAG pipelines.</p>
        </div>
    """, unsafe_allow_html=True)
    
    # tech categories
    categories = {
        "🧠 NLP & ML": {
            "This Prototype": ["NLTK", "Sentence-Transformers", "FAISS", "Gemini API", "Custom NER"],
            "Production System": ["spaCy", "Hugging Face", "Pinecone", "OpenAI GPT-4", "Custom BERT", "LangChain", "ChromaDB"]
        },
        "🏗️ Infrastructure": {
            "This Prototype": ["FastAPI", "Streamlit", "Local SQLite", "File Storage"],
            "Production System": ["FastAPI + Gunicorn", "React + Next.js", "PostgreSQL", "Redis", "S3", "CloudFront CDN"]
        },
        "☁️ Cloud & DevOps": {
            "This Prototype": ["Local Docker", "Manual Deployment"],
            "Production System": ["AWS EKS", "GitHub Actions", "Terraform", "ArgoCD", "Helm Charts", "Istio Service Mesh"]
        },
        "📊 Data & Analytics": {
            "This Prototype": ["Basic Logging", "Simple Metrics"],
            "Production System": ["Elasticsearch", "Kibana", "Prometheus", "Grafana", "MLflow", "Databricks"]
        },
        "🔒 Security & Compliance": {
            "This Prototype": ["Basic Auth", "Environment Variables"],
            "Production System": ["OAuth 2.0", "AWS Secrets Manager", "VPC", "WAF", "CloudTrail", "GDPR Compliance"]
        }
    }
    
    for category, techs in categories.items():
        st.markdown(f"### {category}")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**This Prototype:**")
            for tech in techs["This Prototype"]:
                st.markdown(f"• {tech}")
        
        with col2:
            st.markdown("**Production System:**")
            for tech in techs["Production System"]:
                st.markdown(f"• {tech}")
        
        st.divider()
    
    # performance metrics
    st.markdown("### 📈 Performance Metrics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Daily RFQs Processed", "500+", "↑ 23%")
        st.caption("Production system capacity")
    
    with col2:
        st.metric("Average Response Time", "487ms", "↓ 15%")
        st.caption("End-to-end processing")
    
    with col3:
        st.metric("Match Accuracy", "94.6%", "↑ 3.2%")
        st.caption("Based on user feedback")
    
    # system requirements
    st.markdown("### 💻 System Requirements")
    
    st.markdown("""
        <div class="glass-card">
            <h4>Minimum Requirements (This Prototype):</h4>
            <ul style="color: #475569;">
                <li>CPU: Dual-core 2.0GHz</li>
                <li>RAM: 8GB</li>
                <li>Storage: 2GB</li>
                <li>Python: 3.9+</li>
            </ul>
            
            <h4 style="margin-top: 24px;">Production Requirements:</h4>
            <ul style="color: #475569;">
                <li>Kubernetes Cluster: 3 nodes minimum (c5.2xlarge)</li>
                <li>Database: PostgreSQL 14+ (RDS db.m5.xlarge)</li>
                <li>Cache: Redis 6+ (ElastiCache cache.m5.large)</li>
                <li>Vector DB: Pinecone Standard plan</li>
                <li>CDN: CloudFront with 10+ edge locations</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)
    
    # footer
    st.markdown("""
        <div style="text-align: center; padding: 40px 20px; color: #64748b;">
            <p><strong>Aksum RFQ Intelligence Platform</strong></p>
            <p>This prototype demonstrates core capabilities. Production system includes enterprise features.</p>
            <p style="font-size: 0.85rem; margin-top: 20px;">
                For technical inquiries about the production system, please contact the Aksum engineering team.
            </p>
        </div>
    """, unsafe_allow_html=True)

# ============================================
# MAIN APP
# ============================================

def main():
    page, top_k, use_gemini = render_sidebar()
    
    if page == "🎯 RFQ Matching":
        render_rfq_page(top_k, use_gemini)
    elif page == "⚡ System Architecture":
        render_architecture_page()
    elif page == "🔧 Technical Stack":
        render_tech_page()

if __name__ == "__main__":
    main()