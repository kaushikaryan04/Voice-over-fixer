# SoundRefine

**AI-powered video audio enhancement pipeline** — automatically transcribes, corrects, and re-voices video audio for polished, professional results.

---

## Overview

SoundRefine takes a video with imperfect audio and produces a cleaned-up version through a fully automated pipeline:

| Stage | Technology | Description |
|-------|-----------|-------------|
| **Extract** | MoviePy | Separates the audio track from the input video |
| **Transcribe** | AssemblyAI | Converts speech to text with word-level timestamps |
| **Correct** | Azure OpenAI (GPT) | Fixes grammar, clarity, and phrasing |
| **Synthesize** | Amazon Polly | Generates natural-sounding speech from corrected text |
| **Merge** | MoviePy | Combines the enhanced audio back into the original video |

## Architecture

```
src/soundrefine/
├── app.py              # Streamlit UI entry point
├── pipeline.py         # End-to-end orchestrator
├── config.py           # Environment & settings management
├── services/
│   ├── video.py        # Audio extraction & merging (MoviePy)
│   ├── transcription.py# Speech-to-text (AssemblyAI)
│   ├── correction.py   # Grammar correction (Azure OpenAI)
│   └── synthesis.py    # Text-to-speech (Amazon Polly)
├── models/
│   └── schemas.py      # Typed data structures (TimedWord, PipelineResult, etc.)
└── utils/
    ├── file_handler.py # File I/O & cleanup utilities
    └── logging_setup.py# Application-wide logging config
```

## Prerequisites

- **Python 3.10+**
- **ffmpeg** installed and on `PATH`
- API keys for:
  - [AssemblyAI](https://www.assemblyai.com/) — speech-to-text
  - [Azure OpenAI](https://azure.microsoft.com/en-us/products/ai-services/openai-service) — grammar correction
  - [AWS credentials](https://docs.aws.amazon.com/polly/latest/dg/getting-started.html) configured for Amazon Polly

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/your-username/SoundRefine.git
cd SoundRefine
pip install -e ".[dev]"
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Run the app

```bash
streamlit run src/soundrefine/app.py
```

The web UI will open at [http://localhost:8501](http://localhost:8501).

### 4. Run tests

```bash
pytest tests/ -v
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ASSEMBLYAI_API_KEY` | Yes | AssemblyAI API key for transcription |
| `OPENAI_API_KEY` | Yes | Azure OpenAI API key for grammar correction |
| `AZURE_ENDPOINT_URL` | Yes | Azure OpenAI endpoint URL |
| `AWS_ACCESS_KEY_ID` | Yes | AWS credentials for Amazon Polly |
| `AWS_SECRET_ACCESS_KEY` | Yes | AWS credentials for Amazon Polly |
| `AWS_DEFAULT_REGION` | No | AWS region (defaults to `us-east-1`) |

## Data Directories

Runtime data is stored under `data/` (git-ignored):

```
data/
├── uploads/           # Temporary uploaded video files
├── extracted_audio/   # WAV audio extracted from input video
├── processed_audio/   # Enhanced MP3 audio from Polly
└── output/            # Final video with corrected audio
```

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run linter
ruff check src/ tests/

# Run type checker
mypy src/soundrefine/

# Run tests with coverage
pytest tests/ -v --cov=soundrefine
```

## License

MIT
