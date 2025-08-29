# <¥ YouTube Playlist Summarizer

Transform your YouTube playlists into concise, AI-powered summaries! This web application extracts transcripts from YouTube videos and generates both short and detailed bullet-point summaries using OpenAI's GPT-4.

![Demo](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![OpenAI](https://img.shields.io/badge/AI-GPT--4-orange)

## ( Features

- =Ë **Playlist Processing**: Extract metadata from any public YouTube playlist
- =Ä **Transcript Extraction**: Automatic transcript retrieval with rate limiting protection  
- > **AI Summaries**: Generate both short (50 words) and detailed (up to 500 words) bullet-point summaries
- <¨ **Beautiful UI**: Clean, responsive 3-column layout with progress tracking
- =Á **Export Options**: Download summaries as formatted markdown files
- = **Backup Methods**: Multiple playlist parsing approaches for reliability
- ¡ **Rate Limiting**: Smart delays to avoid YouTube API blocks

## =€ Quick Start

### Prerequisites
- Python 3.9 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/youtube-playlist-summarizer.git
   cd youtube-playlist-summarizer
   ```

2. **Install dependencies**
   ```bash
   # Using uv (recommended)
   uv sync
   
   # Or using pip
   pip install -e .
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** to `http://localhost:8501`

## <¯ How It Works

1. **Enter Playlist URL**: Paste any public YouTube playlist URL
2. **Automatic Processing**: The app extracts video metadata and transcripts
3. **AI Summarization**: GPT-4 generates structured bullet-point summaries
4. **View Results**: Browse summaries in a clean 3-column layout
5. **Export**: Download complete summaries as markdown files

## =à Technology Stack

- **Backend**: Python with yt-dlp for playlist parsing
- **Transcripts**: youtube-transcript-api with fallback handling
- **AI**: OpenAI GPT-4 for intelligent summarization  
- **UI**: Streamlit for responsive web interface
- **Backup**: YouTube Data API v3 for enterprise reliability

## =ø Screenshots

### Main Interface
Clean, intuitive design with playlist URL input and settings panel.

### Results Display  
Three-column layout showing video info, short summaries, and detailed summaries.

### Export Features
Download complete summaries with transcripts as formatted markdown files.

## ™ Configuration

### Environment Variables
```bash
# Required
OPENAI_API_KEY=your-openai-api-key

# Optional (for backup playlist parsing)  
YOUTUBE_API_KEY=your-youtube-api-key
```

### Settings
- **Video Limit**: Process 1-10 videos per playlist (configurable)
- **Summary Types**: Short bullet points (~50 words) and detailed analysis (~500 words)
- **Export Options**: Markdown file generation with full transcripts

## =' Advanced Usage

### Using YouTube Data API Backup
If you encounter rate limiting, switch to the YouTube Data API:

1. Get API key from [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Enable YouTube Data API v3
3. Add `YOUTUBE_API_KEY` to your `.env` file
4. The app automatically falls back when needed

### Testing Transcript Access
```bash
python quick_test.py
```

## > Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## =Ý License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## =O Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for robust YouTube data extraction
- [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) for transcript access
- [Streamlit](https://streamlit.io/) for the beautiful web interface
- [OpenAI](https://openai.com/) for powerful AI summarization

## = Known Issues

- YouTube may temporarily block transcript requests after heavy usage
- Use VPN or wait 30-60 minutes if transcript extraction fails
- Private and deleted videos are handled gracefully with error messages

## =Ê Project Status

This project is **production-ready** and actively maintained. It successfully processes YouTube playlists and generates high-quality AI summaries with a professional web interface.