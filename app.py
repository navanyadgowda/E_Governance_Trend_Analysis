"""
Main Streamlit Application Entrypoint.
Apache Kafka-Based Trend Analysis System for E-Governance.
"""

from pathlib import Path
import streamlit as st

# Page configuration - must be the first Streamlit command
st.set_page_config(
    page_title="E-Governance Grievance Intelligence",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

from src.config import KAFKA_BOOTSTRAP_SERVERS, DB_PATH, MODEL_PATH
from src.storage.db import init_db, get_kpis
from src.kafka_io.client import is_kafka_available

# Page Render Functions
from dashboard.pages.page_1_overview import render_executive_overview
from dashboard.pages.page_2_realtime import render_realtime_monitor
from dashboard.pages.page_3_trends import render_trend_analysis
from dashboard.pages.page_4_grievances import render_grievance_analysis
from dashboard.pages.page_5_sentiment import render_sentiment_urgency
from dashboard.pages.page_6_submit import render_submit_complaint
from dashboard.pages.page_7_historical import render_historical_analysis
from dashboard.pages.page_8_evaluation import render_model_evaluation


def load_custom_css():
    """Load and inject custom government administration CSS."""
    css_path = Path(__file__).resolve().parent / "dashboard" / "styles" / "custom.css"
    if css_path.is_file():
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def main():
    # 1. Inject styling
    load_custom_css()

    # 2. Ensure database is initialized
    init_db()

    # 3. Sidebar Navigation
    with st.sidebar:
        st.markdown("""
            <div style="padding: 0.5rem 0 1rem 0; text-align: center;">
                <div style="font-size: 2.2rem; line-height: 1;">🏛️</div>
                <div style="font-size: 1.15rem; font-weight: 800; color: #0A2540; margin-top: 4px; letter-spacing: -0.02em;">
                    E-GOVERNANCE
                </div>
                <div style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; color: #64748B; letter-spacing: 0.08em;">
                    Grievance Trend Intelligence
                </div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("<hr style='margin: 0.5rem 0 1rem 0; border-color: #E2E8F0;'>", unsafe_allow_html=True)

        page_selection = st.radio(
            "Navigation Menu",
            [
                "1. Executive Overview",
                "2. Real-Time Monitor",
                "3. Trend Analysis",
                "4. Citizen Grievance Analysis",
                "5. Sentiment & Urgency",
                "6. Submit a Complaint",
                "7. Historical Dataset Analysis",
                "8. Model Evaluation"
            ],
            index=0
        )

        st.markdown("<hr style='margin: 1.5rem 0 1rem 0; border-color: #E2E8F0;'>", unsafe_allow_html=True)

        # System Health Telemetry Widget
        st.markdown("### 🖥️ System Telemetry")
        kafka_live = is_kafka_available(KAFKA_BOOTSTRAP_SERVERS, timeout_sec=0.5)
        model_exists = MODEL_PATH.is_file()
        kpis = get_kpis()

        kafka_badge = "🟢 KRaft Online" if kafka_live else "🟡 Standalone Mode"
        model_badge = "🟢 Ready" if model_exists else "🔴 Not Found"

        st.markdown(f"""
            <div style="font-size: 0.8rem; background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; padding: 0.8rem;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                    <span style="color: #64748B;">Kafka Stream:</span>
                    <strong>{kafka_badge}</strong>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                    <span style="color: #64748B;">ML Model:</span>
                    <strong>{model_badge}</strong>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                    <span style="color: #64748B;">Database:</span>
                    <strong>SQLite (WAL)</strong>
                </div>
                <div style="display: flex; justify-content: space-between; border-top: 1px solid #E2E8F0; padding-top: 4px; margin-top: 4px;">
                    <span style="color: #64748B;">Ingested Records:</span>
                    <strong>{kpis['total_complaints']:,}</strong>
                </div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.caption("Big Data & NLP E-Governance Project © 2026")

    # 4. Route to page
    if page_selection == "1. Executive Overview":
        render_executive_overview()
    elif page_selection == "2. Real-Time Monitor":
        render_realtime_monitor()
    elif page_selection == "3. Trend Analysis":
        render_trend_analysis()
    elif page_selection == "4. Citizen Grievance Analysis":
        render_grievance_analysis()
    elif page_selection == "5. Sentiment & Urgency":
        render_sentiment_urgency()
    elif page_selection == "6. Submit a Complaint":
        render_submit_complaint()
    elif page_selection == "7. Historical Dataset Analysis":
        render_historical_analysis()
    elif page_selection == "8. Model Evaluation":
        render_model_evaluation()


if __name__ == "__main__":
    main()
