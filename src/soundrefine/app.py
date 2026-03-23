"""
Streamlit front-end for the SoundRefine audio-enhancement pipeline.

Launch with:
    streamlit run src/soundrefine/app.py
"""

from __future__ import annotations

import streamlit as st
from pathlib import Path

from soundrefine import __version__
from soundrefine.config import get_config
from soundrefine.pipeline import Pipeline
from soundrefine.utils.file_handler import save_uploaded_file, cleanup_directory
from soundrefine.utils.logging_setup import configure_logging

configure_logging()

POLLY_VOICES = {
    "Joey (Male, US English)": "Joey",
    "Matthew (Male, US English)": "Matthew",
    "Joanna (Female, US English)": "Joanna",
    "Salli (Female, US English)": "Salli",
    "Kendra (Female, US English)": "Kendra",
    "Amy (Female, British English)": "Amy",
    "Brian (Male, British English)": "Brian",
}


def _setup_page() -> None:
    st.set_page_config(
        page_title="SoundRefine",
        page_icon="🎙️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        .main-header {
            font-size: 2.4rem;
            font-weight: 700;
            background: linear-gradient(90deg, #4F46E5, #7C3AED);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0;
        }
        .sub-header {
            color: #6B7280;
            font-size: 1.05rem;
            margin-top: -8px;
            margin-bottom: 28px;
        }
        .step-badge {
            display: inline-block;
            background: #EEF2FF;
            color: #4F46E5;
            border-radius: 9999px;
            padding: 2px 12px;
            font-size: 0.82rem;
            font-weight: 600;
            margin-right: 6px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_sidebar(config) -> dict:
    """Draw the sidebar and return user-selected options."""
    with st.sidebar:
        st.markdown(f"### SoundRefine `v{__version__}`")
        st.divider()

        st.markdown("#### Voice Settings")
        voice_label = st.selectbox(
            "Polly Voice",
            list(POLLY_VOICES.keys()),
            index=0,
            help="Amazon Polly voice used for the re-synthesized audio.",
        )

        st.divider()
        st.markdown("#### Pipeline Info")
        st.markdown(
            """
            1. **Extract** audio from video
            2. **Transcribe** speech → text (AssemblyAI)
            3. **Correct** grammar (Azure OpenAI / GPT)
            4. **Synthesize** new audio (Amazon Polly)
            5. **Merge** enhanced audio back into video
            """
        )

        st.divider()
        issues = config.validate()
        if issues:
            st.error("Missing configuration:\n" + "\n".join(f"- {i}" for i in issues))
        else:
            st.success("All API keys configured")

    return {"voice_id": POLLY_VOICES[voice_label]}


def _render_main(config, options: dict) -> None:
    """Draw the main content area."""
    st.markdown('<p class="main-header">SoundRefine</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">AI-powered video audio enhancement &mdash; transcribe, correct, re-voice, merge.</p>',
        unsafe_allow_html=True,
    )

    col_upload, col_preview = st.columns([1.2, 1])

    with col_upload:
        uploaded = st.file_uploader(
            "Upload a video file",
            type=list(config.streamlit.allowed_extensions),
            help=f"Max {config.streamlit.max_upload_mb} MB. Supported: {', '.join(config.streamlit.allowed_extensions)}",
        )

    if uploaded is not None:
        with col_preview:
            st.video(uploaded)

        if st.button("Enhance Audio", type="primary", use_container_width=True):
            _run_pipeline(config, uploaded, options)


def _run_pipeline(config, uploaded_file, options: dict) -> None:
    """Execute the full pipeline with progress feedback."""
    progress = st.progress(0, text="Initializing...")
    stage_weights = {
        "extract": 0.10,
        "transcribe": 0.35,
        "correct": 0.55,
        "synthesize": 0.80,
        "merge": 0.95,
        "done": 1.0,
    }

    def on_progress(stage: str, detail: str) -> None:
        pct = stage_weights.get(stage, 0.0)
        progress.progress(pct, text=detail)

    video_path = save_uploaded_file(uploaded_file, config.paths.uploads)
    pipeline = Pipeline(config)

    try:
        result = pipeline.run(
            video_path,
            voice_id=options.get("voice_id"),
            on_progress=on_progress,
        )
    except Exception as exc:
        st.error(f"Pipeline failed: {exc}")
        return
    finally:
        progress.empty()

    st.success("Enhancement complete!")

    tab_video, tab_text, tab_details = st.tabs(["Output Video", "Transcription Diff", "Details"])

    with tab_video:
        st.video(str(result.output_video_path))
        with open(result.output_video_path, "rb") as f:
            st.download_button(
                "Download Enhanced Video",
                data=f,
                file_name=result.output_video_path.name,
                mime="video/mp4",
                use_container_width=True,
            )

    with tab_text:
        col_orig, col_corr = st.columns(2)
        with col_orig:
            st.markdown("**Original Transcription**")
            st.text_area("Original", result.original_text, height=200, disabled=True, label_visibility="collapsed")
        with col_corr:
            st.markdown("**Corrected Transcription**")
            st.text_area("Corrected", result.corrected_text, height=200, disabled=True, label_visibility="collapsed")

    with tab_details:
        st.json({
            "pipeline_steps": result.processing_steps,
            "input_video": str(result.input_video_path),
            "extracted_audio": str(result.extracted_audio_path),
            "processed_audio": str(result.processed_audio_path),
            "output_video": str(result.output_video_path),
        })


def main() -> None:
    config = get_config()
    _setup_page()
    options = _render_sidebar(config)
    _render_main(config, options)


if __name__ == "__main__":
    main()
