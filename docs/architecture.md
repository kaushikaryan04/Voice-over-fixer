# SoundRefine Architecture

## High-Level Pipeline

```
┌──────────┐    ┌──────────────┐    ┌────────────┐    ┌────────────┐    ┌──────────┐
│  Upload  │───▶│  Extract     │───▶│ Transcribe │───▶│  Correct   │───▶│Synthesize│
│  Video   │    │  Audio       │    │  (STT)     │    │  (GPT)     │    │  (TTS)   │
└──────────┘    └──────────────┘    └────────────┘    └────────────┘    └────┬─────┘
                                                                             │
                ┌──────────────┐    ┌──────────────────────────────────┐     │
                │   Download   │◀───│  Merge Audio + Original Video   │◀────┘
                │   Result     │    │         (MoviePy)               │
                └──────────────┘    └──────────────────────────────────┘
```

## Component Responsibilities

### `app.py` — Streamlit Front-End
- Renders the upload form, progress bar, and result tabs
- Delegates all processing to the `Pipeline` orchestrator
- Provides voice selection and configuration status in the sidebar

### `pipeline.py` — Orchestrator
- Coordinates the five pipeline stages in sequence
- Emits progress callbacks for the UI layer
- Collects results into a single `PipelineResult` object

### `services/video.py` — Video I/O
- **Extract**: Reads the video file with MoviePy, writes the audio track as WAV
- **Merge**: Replaces the audio track of the original video with the enhanced version

### `services/transcription.py` — Speech-to-Text
- Sends audio to AssemblyAI's transcription API
- Returns word-level timestamps (`TimedWord` list) alongside the full text

### `services/correction.py` — Grammar Correction
- Sends the full transcription text to Azure OpenAI with a system prompt
- Re-aligns the corrected words with the original timestamps
- Handles cases where correction produces more or fewer words than the original

### `services/synthesis.py` — Text-to-Speech
- Batches corrected words into groups (default 5) to reduce Polly API calls
- Inserts silence segments to preserve the original video timing
- Exports the combined result as MP3

### `models/schemas.py` — Data Structures
- `TimedWord`: Immutable word + start/end timestamps
- `TranscriptionResult`: Output of the STT stage
- `CorrectionResult`: Output of the grammar-correction stage
- `PipelineResult`: Final aggregate with all paths and texts

### `config.py` — Configuration
- Loads `.env` file and exposes typed dataclass configs
- Validates required API keys and reports missing ones
- Creates data directories on startup

### `utils/` — Shared Utilities
- `file_handler.py`: Safe filename generation, upload persistence, directory cleanup
- `logging_setup.py`: Consistent structured logging across all modules

## Data Flow

```
Input Video (.mp4/.mov)
    │
    ▼
data/uploads/video.mp4              ← saved upload
    │
    ▼
data/extracted_audio/video.wav      ← raw audio track
    │
    ▼
[AssemblyAI API]                    ← transcription
    │
    ▼
[Azure OpenAI API]                  ← grammar correction
    │
    ▼
[Amazon Polly API]                  ← speech synthesis
    │
    ▼
data/processed_audio/video_enhanced.mp3  ← new audio
    │
    ▼
data/output/video.mp4               ← final enhanced video
```

## Error Handling Strategy

- **Configuration errors** are surfaced in the Streamlit sidebar before any processing starts
- **API failures** (AssemblyAI, Azure, Polly) raise `RuntimeError` with descriptive messages
- **Synthesis failures** for individual word groups are logged and skipped (graceful degradation)
- **File I/O errors** propagate naturally; data directories are auto-created at startup

## Testing Approach

- **Unit tests** for pure logic (timing alignment, filename sanitization, config validation)
- **Integration tests** can mock external APIs using `pytest-mock` or `responses`
- All tests use `tmp_path` fixtures to avoid polluting the real data directories
