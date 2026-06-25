# pyrefly: ignore [missing-import]
import streamlit as st
import requests
import json
from pathlib import Path

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Hotel Call Conversation Analyzer", layout="wide")

st.markdown(
    """
    <style>
    .glass-card {
        background: rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        margin-bottom: 1rem;
        color: #fff;
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
        color: #fff;
    }
    body {font-family: 'Inter', sans-serif; background-color: #111111; color: #fff;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("AI Hotel Call Conversation Analyzer")

st.subheader("Upload Call Recording")
uploaded_file = st.file_uploader(
    "Choose an audio file (MP3, WAV, M4A)",
    type=["mp3", "wav", "m4a"],
    help="Maximum file size 20 MB.")

if uploaded_file:
    if st.button("Process Call"):
        files = {"file": (uploaded_file.name, uploaded_file.read(), uploaded_file.type)}
        try:
            upload_resp = requests.post(f"{API_URL}/upload-audio", files=files)
            upload_resp.raise_for_status()
            wav_b64 = upload_resp.json()["wav_base64"]
        except Exception as e:
            st.error(f"Failed to upload audio: {e}")
            st.stop()

        try:
            trans_resp = requests.post(f"{API_URL}/transcribe", json={"wav_base64": wav_b64})
            trans_resp.raise_for_status()
            transcript = trans_resp.json()["transcript"]
        except Exception as e:
            st.error(f"Transcription error: {e}")
            st.stop()

        st.success("Transcription completed")
        st.subheader("Transcript")
        st.text_area("Transcript", value=transcript, height=200)

        try:
            analysis_resp = requests.post(f"{API_URL}/analyze", json={"transcript": transcript})
            analysis_resp.raise_for_status()
            analysis = analysis_resp.json()
        except Exception as e:
            st.error(f"Analysis error: {e}")
            st.stop()

        st.success("Analysis complete")
        st.subheader("Analysis Dashboard")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("<div class='metric-card'>Sentiment</div>", unsafe_allow_html=True)
            st.metric(label="Sentiment", value=analysis.get("sentiment", "N/A"))
            st.metric(label="Confidence", value=f"{analysis.get('confidence',0):.2f}")
        with col2:
            st.markdown("<div class='metric-card'>Booking Interest</div>", unsafe_allow_html=True)
            st.metric(label="Interest", value=analysis.get("interest_level", "N/A"))
            st.metric(label="Likely?", value=str(analysis.get("booking_interest", False)))
        with col3:
            st.markdown("<div class='metric-card'>Conversion</div>", unsafe_allow_html=True)
            st.metric(label="Probability %", value=f"{analysis.get('conversion_probability',0)}%")

        # pyrefly: ignore [missing-import]
        import plotly.graph_objects as go
        bar = go.Figure(data=[go.Bar(
            x=["Positive", "Negative", "Neutral"],
            y=[analysis.get('positive_responses',0),
               analysis.get('negative_responses',0),
               analysis.get('neutral_responses',0)],
            marker_color=["#2ecc71", "#e74c3c", "#95a5a6"]
        )])
        bar.update_layout(title="Response Sentiment Counts", plot_bgcolor="#111111", paper_bgcolor="#111111", font_color="#ffffff")
        st.plotly_chart(bar, use_container_width=True)

        st.markdown("### Booking Signals")
        signals = analysis.get("booking_signals", [])
        if signals:
            for s in signals:
                st.write(f"- {s}")
        else:
            st.write("*None detected*")

        st.markdown("### Objections")
        objections = analysis.get("objections", [])
        if objections:
            for o in objections:
                st.write(f"- {o}")
        else:
            st.write("*None detected*")

        st.subheader("Summary")
        st.write(analysis.get("summary", ""))

        st.subheader("Full JSON Result")
        st.json(analysis, expanded=False)
