# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

YouTube Content Manager is a playlist summarizer that processes YouTube playlists to generate AI-powered summaries of video transcripts. The application extracts video metadata, retrieves transcripts, and creates both short and detailed summaries using OpenAI's API.

## Environment Setup

1. Get an OpenAI API key from https://platform.openai.com/api-keys
2. Set the environment variable:
```bash
export OPENAI_API_KEY="your-api-key-here"
```
3. Create a `.env` file in the project root:
```
OPENAI_API_KEY=your-api-key-here
# Optional: YouTube Data API v3 for backup playlist parsing
# YOUTUBE_API_KEY=your-youtube-api-key-here
```

### YouTube Data API v3 Setup (Backup Method)
If you encounter YouTube rate limiting with the default method:
1. Go to https://console.cloud.google.com/apis/credentials
2. Create a new project or select existing
3. Enable "YouTube Data API v3"
4. Create credentials (API key)
5. Add `YOUTUBE_API_KEY=your-key` to `.env`
6. Switch the import in main.py from yt-dlp to youtube_api_backup.py

## Development Commands

```bash
# Install dependencies using uv (preferred) or pip
uv sync
# or
pip install -e .

# Run the application (ensure you're in the workspace venv)
source "/Users/michaeltrang/Documents/Coding Projects/AI Builders Bootcamp/.venv/bin/activate"
python main.py
# or
uv run python main.py

# Run Streamlit app (once implemented)
streamlit run main.py
# Runs on http://localhost:8501
```

## Architecture

This is a Python-based project using:
- **uv** for dependency management (pyproject.toml)
- **Streamlit** (planned) for the web interface
- **yt-dlp** for YouTube playlist parsing
- **youtube-transcript-api** for transcript extraction
- **OpenAI API** for summarization via Responses API

## Key Implementation Details

- Playlist limit: 10 videos (configurable in code)
- Summaries are temporary (not stored)
- Error handling for private/unavailable videos
- Uses structured output via OpenAI Responses API
- Optional markdown export for transcripts

## Requirements Reference

See `requirements.md` for complete feature specifications and technical requirements. The project focuses on batch processing of YouTube playlists with dual summary formats (short/detailed) and comprehensive error handling.