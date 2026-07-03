import streamlit as st
import base64

def get_animated_bg_css() -> str:
    """
    Generate custom CSS containing CSS animations and subtle floating educational icons.
    Provides premium design aesthetics: sleek dark mode with soft HSL tailored colors.
    """
    css_content = """
    <style>
    /* Premium CSS Base Styles & Font Imports */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Inter:wght@300;400;500;700&display=swap');

    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', sans-serif;
        background-color: #0b0f19;
        color: #e2e8f0;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        letter-spacing: -0.02em;
    }

    /* Custom Floating Education Background Icons */
    .bg-animation {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: -1;
        overflow: hidden;
        pointer-events: none;
    }

    .floating-icon {
        position: absolute;
        font-size: 24px;
        opacity: 0.12;
        animation: float 25s infinite linear;
        color: #6366f1; /* Premium soft indigo */
    }

    @keyframes float {
        0% {
            transform: translateY(110vh) rotate(0deg) translateX(0);
        }
        50% {
            transform: translateY(50vh) rotate(180deg) translateX(50px);
        }
        100% {
            transform: translateY(-10vh) rotate(360deg) translateX(0);
        }
    }

    /* Background Icon Positions & Animation Delays */
    .icon-1 { left: 10%; animation-duration: 22s; animation-delay: 0s; }
    .icon-2 { left: 25%; animation-duration: 28s; animation-delay: -5s; }
    .icon-3 { left: 40%; animation-duration: 20s; animation-delay: -10s; }
    .icon-4 { left: 55%; animation-duration: 32s; animation-delay: -2s; }
    .icon-5 { left: 70%; animation-duration: 26s; animation-delay: -15s; }
    .icon-6 { left: 85%; animation-duration: 30s; animation-delay: -8s; }
    .icon-7 { left: 93%; animation-duration: 24s; animation-delay: -12s; }

    /* Custom Glassmorphism Cards & Buttons styling */
    .study-card {
        background: rgba(17, 24, 39, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(12px);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        margin-bottom: 20px;
    }

    .study-card:hover {
        transform: translateY(-5px);
        border-color: rgba(99, 102, 241, 0.5);
        box-shadow: 0 15px 35px rgba(99, 102, 241, 0.15);
    }

    /* Style options for tabs/buttons */
    .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
        color: white !important;
        border: none !important;
        padding: 12px 28px !important;
        border-radius: 10px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3) !important;
        transition: all 0.2s ease-in-out !important;
    }

    .stButton>button:hover {
        transform: scale(1.03) !important;
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.5) !important;
    }
    
    /* Input adjustments */
    div[data-baseweb="select"] {
        background-color: rgba(17, 24, 39, 0.8) !important;
        border-radius: 10px !important;
    }
    </style>
    """
    return css_content

def inject_ui_elements():
    """
    Inject CSS styles and HTML floating educational elements.
    """
    st.markdown(get_animated_bg_css(), unsafe_allow_html=True)
    
    # Floating elements containing requested educational icons
    floating_icons_html = """
    <div class="bg-animation">
        <div class="floating-icon icon-1">📚</div>
        <div class="floating-icon icon-2">🎓</div>
        <div class="floating-icon icon-3">📓</div>
        <div class="floating-icon icon-4">✏️</div>
        <div class="floating-icon icon-5">🧠</div>
        <div class="floating-icon icon-6">⚛️</div>
        <div class="floating-icon icon-7">💡</div>
    </div>
    """
    st.markdown(floating_icons_html, unsafe_allow_html=True)

def render_header():
    """
    Render premium modern headers for the Study Companion app.
    """
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0 1rem 0;">
            <h1 style="font-size: 3.5rem; background: linear-gradient(to right, #6366f1, #a855f7); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">
                Study Companion 🎓
            </h1>
            <p style="font-size: 1.3rem; color: #94a3b8; font-weight: 300;">
                Learn Smarter with AI-Powered Notes
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
