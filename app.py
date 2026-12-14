import sys
import os
import streamlit as st

# Tell Python where to find your AI agents
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from vc_firm.crew import run_due_diligence

# --- 1. SET UP THE WEB PAGE ---
st.set_page_config(page_title="AI Venture Capitalist", page_icon="💼", layout="wide")
st.title("💼 Autonomous VC Firm")
st.markdown("Paste a startup pitch below. Our 7-agent AI team will conduct full due diligence and return a final verdict.")

# --- 2. THE INPUT BOX ---
pitch_text = st.text_area(
    "Startup Pitch:", 
    height=200, 
    placeholder="e.g., AeroDrive is raising $2M at a $10M valuation to build flying cars. We have zero revenue..."
)

# --- 3. THE MAGIC BUTTON ---
if st.button("Run Due Diligence 🚀"):
    if not pitch_text.strip():
        st.error("Please enter a startup pitch first!")
    else:
        # Show a loading spinner while the AI thinks
        with st.spinner("The AI team is analyzing the pitch... This will take a few minutes."):
            
            try:
                report, verdict = run_due_diligence(pitch_text)
            except Exception as e:
                st.error(f"The run failed. Is Ollama running? ({type(e).__name__}: {e})")
                st.stop()

        st.success("Analysis complete")
        col1, col2 = st.columns([2, 1])
        with col1:
            st.subheader("Due diligence report")
            st.markdown(report)
        with col2:
            st.subheader("Managing partner's verdict")
            st.info(verdict)
