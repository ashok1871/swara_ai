import os
import time
from datetime import datetime
from collections import Counter
import cv2
import pandas as pd
#import pygame
import streamlit as st
from deepface import DeepFace

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Swara-AI: Raga Chikitsa Kiosk",
    page_icon="🎵",
    layout="wide"
)

# Initialize audio mixer
if "mixer_init" not in st.session_state:
    pygame.mixer.init()
    st.session_state.mixer_init = True

LOG_FILE = "kiosk_session_logs.csv"

# --- RAGA CHIKITSA KNOWLEDGE BASE ---
RAGA_DATABASE = {
    "angry": {
        "raga": "Raga Darbari Kanada",
        "file": "ragas/darbari.mp3",
        "goal": "Cool down nervous system & lower elevated stress/cortisol",
        "science": "Slow, deep lower-octave movements (Mandra Saptak) reduce sympathetic nervous arousal.",
        "breathing": "Inhale 4s  →  Hold 4s  →  Exhale 6s"
    },
    "sad": {
        "raga": "Raga Hamsadhwani",
        "file": "ragas/hamsadhwani.mp3",
        "goal": "Uplift mood, stimulate alertness & positive energy",
        "science": "Pentatonic major-scale (Shuddha) notes evoke brightness and mild dopaminergic stimulation.",
        "breathing": "Inhale 4s  →  Hold 2s  →  Exhale 4s"
    },
    "fear": {
        "raga": "Raga Bageshri",
        "file": "ragas/bageshri.mp3",
        "goal": "Reduce exam anxiety & ground racing thoughts",
        "science": "Steady rhythmic cadence helps synchronize Heart Rate Variability (HRV) and alpha brainwaves.",
        "breathing": "Inhale 4s  →  Hold 4s  →  Exhale 6s"
    },
    "disgust": {
        "raga": "Raga Darbari Kanada",
        "file": "ragas/darbari.mp3",
        "goal": "Release mental tension & emotional frustration",
        "science": "Deep resonant frequencies promote parasympathetic relaxation.",
        "breathing": "Inhale 4s  →  Hold 4s  →  Exhale 6s"
    },
    "neutral": {
        "raga": "Raga Bhairavi",
        "file": "ragas/bhairavi.mp3",
        "goal": "Relieve mental fatigue & restore calm focus",
        "science": "Balanced Komal (flat) notes create emotional warmth without overstimulation.",
        "breathing": "Inhale 4s  →  Hold 2s  →  Exhale 4s"
    },
    "surprise": {
        "raga": "Raga Bhairavi",
        "file": "ragas/bhairavi.mp3",
        "goal": "Stabilize sudden sensory overload",
        "science": "Grounding tonal center restores cognitive equilibrium.",
        "breathing": "Inhale 4s  →  Hold 2s  →  Exhale 4s"
    },
    "happy": {
        "raga": "Raga Hamsadhwani",
        "file": "ragas/hamsadhwani.mp3",
        "goal": "Sustain positive mood & creative concentration",
        "science": "Harmonic consonance reinforces relaxed alertness.",
        "breathing": "Natural relaxed breathing"
    }
}

# --- HELPER FUNCTIONS ---
def get_prahar():
    hour = datetime.now().hour
    if 6 <= hour < 12:
        return "Morning Prahar (Pratahkal)"
    elif 12 <= hour < 18:
        return "Afternoon Prahar (Madhyahna)"
    elif 18 <= hour < 22:
        return "Evening Prahar (Sayankal)"
    else:
        return "Night Prahar (Ratri)"

def log_session(pre_mood, self_stress_before, raga_name, self_stress_after):
    new_row = pd.DataFrame([{
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Prahar": get_prahar(),
        "AI_Detected_Mood": pre_mood,
        "Stress_Before_1_to_5": self_stress_before,
        "Prescribed_Raga": raga_name,
        "Stress_After_1_to_5": self_stress_after,
        "Stress_Reduction": self_stress_before - self_stress_after
    }])
    if os.path.exists(LOG_FILE):
        new_row.to_csv(LOG_FILE, mode="a", header=False, index=False)
    else:
        new_row.to_csv(LOG_FILE, mode="w", header=True, index=False)

# --- SESSION STATE VARIABLES ---
if "detected_emotion" not in st.session_state:
    st.session_state.detected_emotion = None
if "confidence" not in st.session_state:
    st.session_state.confidence = 0.0

# --- UI HEADER ---
st.title("🎵 Swara-AI: Intelligent Raga-Chikitsa Mental Health Kiosk")
st.markdown(f"**RSBVP Exhibit** | *AI for Better Life & Indigenous Health Tech* | **Current Time Cycle:** `{get_prahar()}`")
st.info("🔒 **Privacy Guarantee:** Facial frames are processed strictly in temporary RAM and are never saved to disk.")

tab1, tab2 = st.tabs(["🩺 Interactive Therapy Kiosk", "📊 Live Research Data (For Judges)"])

# ==========================================
# TAB 1: MAIN KIOSK INTERFACE
# ==========================================
with tab1:
    col1, col2 = st.columns([1.1, 1])

    with col1:
        st.subheader("Step 1: AI Facial Stress & Mood Scan")
        stress_before = st.slider("Self-Check: How stressed/tired do you feel right now? (1 = Calm, 5 = Very Stressed)", 1, 5, 3)

        if st.button("📷 Scan My Mood (3 Seconds)", type="primary", use_container_width=True):
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                st.error("Webcam not detected! Please check camera permissions or USB connection.")
            else:
                frame_placeholder = st.empty()
                emotions_list = []
                confidences = []

                with st.spinner("Analyzing facial micro-expressions across 12 frames..."):
                    for _ in range(12):
                        ret, frame = cap.read()
                        if not ret:
                            continue
                        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        frame_placeholder.image(rgb_frame, channels="RGB", caption="Live Camera Feed (Not Recorded)")

                        try:
                            result = DeepFace.analyze(
                                frame,
                                actions=["emotion"],
                                enforce_detection=False,
                                silent=True
                            )
                            dominant = result[0]["dominant_emotion"]
                            score = result[0]["emotion"][dominant]
                            emotions_list.append(dominant)
                            confidences.append(score)
                        except Exception:
                            pass
                        time.sleep(0.15)

                cap.release()
                frame_placeholder.empty()

                if emotions_list:
                    most_common_mood = Counter(emotions_list).most_common(1)[0][0]
                    # Human-in-the-loop override: if user reports high stress (4 or 5) even with a neutral face
                    if most_common_mood == "neutral" and stress_before >= 4:
                        most_common_mood = "fear"  # Maps to anxiety-calming Raga Bageshri

                    st.session_state.detected_emotion = most_common_mood
                    st.session_state.confidence = round(sum(confidences) / len(confidences), 1)
                else:
                    st.warning("Could not detect a clear face. Please face the camera in good lighting and try again.")

    with col2:
        st.subheader("Step 2: Prescribed Raga Therapy")

        if st.session_state.detected_emotion:
            mood = st.session_state.detected_emotion
            prescription = RAGA_DATABASE.get(mood, RAGA_DATABASE["neutral"])

            st.success(f"**Detected State:** `{mood.upper()}` (AI Confidence: {st.session_state.confidence}%)")
            st.markdown(f"### 🎶 Prescribed: **{prescription['raga']}**")
            st.write(f"**Therapeutic Goal:** {prescription['goal']}")
            st.write(f"**Neuro-Acoustic Mechanism:** {prescription['science']}")

            st.warning(f"🌬️ **Guided Pranayama Rhythm:** `{prescription['breathing']}`")

            # Audio Controls
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                if st.button("▶️ Start Raga Therapy", use_container_width=True):
                    audio_path = prescription["file"]
                    if os.path.exists(audio_path):
                        pygame.mixer.music.load(audio_path)
                        pygame.mixer.music.play()
                        st.toast(f"Playing {prescription['raga']}...")
                    else:
                        st.error(f"Audio file missing: `{audio_path}`. Please add the MP3 file to the `ragas` folder.")

            with btn_col2:
                if st.button("⏹️ Stop Audio", use_container_width=True):
                    pygame.mixer.music.stop()

            st.divider()
            st.subheader("Step 3: Post-Session Feedback")
            stress_after = st.slider("How stressed/tired do you feel AFTER listening? (1 = Calm, 5 = Very Stressed)", 1, 5, max(1, stress_before - 1))

            if st.button("✅ Save Anonymized Result to Study", use_container_width=True):
                pygame.mixer.music.stop()
                log_session(mood, stress_before, prescription["raga"], stress_after)
                st.balloons()
                st.success("Session recorded! View updated statistics in the 'Live Research Data' tab.")
                st.session_state.detected_emotion = None
        else:
            st.info("👈 Click **'Scan My Mood'** on the left to generate your personalized Raga Chikitsa session.")

# ==========================================
# TAB 2: ANALYTICS DASHBOARD FOR RSBVP JUDGES
# ==========================================
with tab2:
    st.subheader("Empirical Impact Study (Live Exhibition Data)")
    if os.path.exists(LOG_FILE):
        df = pd.read_csv(LOG_FILE)

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Participants Tested", len(df))
        avg_drop = round(df["Stress_Reduction"].mean(), 2)
        m2.metric("Avg. Stress Reduction (1–5 Scale)", f"-{avg_drop} pts")
        top_raga = df["Prescribed_Raga"].mode()[0]
        m3.metric("Most Prescribed Raga", top_raga)

        chart_col1, chart_col2 = st.columns(2)
        with chart_col1:
            st.markdown("Detected Mood Distribution")
            st.bar_chart(df["AI_Detected_Mood"].value_counts())
        with chart_col2:
            st.markdown("Before vs. After Stress Levels")
            comparison_df = df[["Stress_Before_1_to_5", "Stress_After_1_to_5"]].mean()
            st.bar_chart(comparison_df)
            st.dataframe(df.tail(10), use_container_width=True)
    else:
            st.info("No sessions logged yet. Complete a scan in the Kiosk tab to populate live graphs!")
