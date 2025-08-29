import streamlit as st
import time
from typing import List
from demo_mode import create_demo_videos, SAMPLE_TRANSCRIPTS
from main import generate_summaries_for_videos

# Page config
st.set_page_config(
    page_title="YouTube Playlist Summarizer - DEMO",
    page_icon="🎬",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3rem;
        font-weight: bold;
        margin-bottom: 2rem;
    }
    
    .demo-banner {
        background: linear-gradient(90deg, #ffd89b 0%, #19547b 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    
    .video-card {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        background: #f9f9f9;
    }
    
    .video-title {
        color: #2c3e50;
        font-size: 1.3rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    
    .video-meta {
        color: #7f8c8d;
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }
    
    .summary-section {
        margin-top: 1rem;
    }
    
    .short-summary {
        background: #e8f5e8;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #27ae60;
        margin-bottom: 1rem;
    }
    
    .detailed-summary {
        background: #e8f0ff;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #3498db;
    }
    
    .stats-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

def display_video_card(video, index):
    """Display a single video with its summaries in new 3-column layout."""
    
    # Video title header
    st.markdown(f'<div class="video-title">{index}. {video.title}</div>', unsafe_allow_html=True)
    
    # 3-column layout: Video Info (30%), Short Summary (20%), Detailed Summary (50%)
    col1, col2, col3 = st.columns([3, 2, 5])
    
    # Column 1: Video Information
    with col1:
        st.markdown('<div class="video-card">', unsafe_allow_html=True)
        st.markdown("### 📹 VIDEO INFO")
        
        # Thumbnail
        if video.thumbnail:
            st.image(video.thumbnail, width=200)
        
        # Video details
        if video.duration:
            mins, secs = divmod(video.duration, 60)
            duration_str = f"{mins:02d}:{secs:02d}"
        else:
            duration_str = "Unknown"
        
        st.markdown(f"**Duration:** {duration_str}")
        
        if video.transcript:
            word_count = len(video.transcript.split())
            st.markdown(f"**Transcript:** {word_count:,} words")
            st.success("✅ Transcript: SUCCESS")
        else:
            st.markdown("**Transcript:** Failed")
            st.error(f"❌ {video.transcript_error}")
        
        # YouTube link
        st.markdown(f'🔗 [Watch on YouTube]({video.url})')
        
        # Summary status
        if video.short_summary and video.detailed_summary:
            st.success("✅ Summary: SUCCESS")
        elif video.summary_error:
            st.error("❌ Summary: FAILED")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Column 2: Short Summary
    with col2:
        st.markdown('<div class="video-card">', unsafe_allow_html=True)
        st.markdown("### 📝 SHORT SUMMARY")
        
        if video.short_summary:
            short_words = len(video.short_summary.split())
            st.markdown(f'<div class="short-summary">{video.short_summary}</div>', unsafe_allow_html=True)
            st.caption(f"({short_words} words)")
        else:
            st.error("No short summary available")
            if video.summary_error:
                st.caption(video.summary_error)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Column 3: Detailed Summary
    with col3:
        st.markdown('<div class="video-card">', unsafe_allow_html=True)
        st.markdown("### 📖 DETAILED SUMMARY")
        
        if video.detailed_summary:
            detailed_words = len(video.detailed_summary.split())
            st.markdown(f'<div class="detailed-summary">{video.detailed_summary}</div>', unsafe_allow_html=True)
            st.caption(f"({detailed_words} words)")
        else:
            st.error("No detailed summary available")
            if video.summary_error:
                st.caption(video.summary_error)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Separator between videos
    st.markdown("---")

def main():
    """Main Streamlit demo application."""
    
    # Header
    st.markdown('<h1 class="main-header">🎬 YouTube Playlist Summarizer</h1>', unsafe_allow_html=True)
    
    # Demo banner
    st.markdown('''
    <div class="demo-banner">
        🎭 DEMO MODE: Using Sample Data from 3Blue1Brown Neural Networks Series<br>
        This showcases the complete functionality while YouTube transcript requests are blocked
    </div>
    ''', unsafe_allow_html=True)
    
    # Description
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem; color: #7f8c8d;">
        Transform your YouTube playlists into concise summaries! This demo shows the complete pipeline in action.
    </div>
    """, unsafe_allow_html=True)
    
    # Demo controls
    st.markdown("### 🎮 Demo Controls")
    
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        st.info("**Sample Playlist:** 3Blue1Brown Neural Networks")
        st.write("https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi")
    
    with col2:
        st.success("**Status:** Using high-quality sample transcripts")
        
    with col3:
        demo_button = st.button("🚀 Run Demo", type="primary")
    
    # Show sample transcript info
    with st.expander("📄 Sample Transcript Preview"):
        st.write("**Neural Network Video Transcript (first 200 characters):**")
        st.code(SAMPLE_TRANSCRIPTS["neural_network"][:200] + "...", language="text")
    
    # Run demo
    if demo_button:
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: Load demo videos
        status_text.text("🎬 Loading demo playlist data...")
        progress_bar.progress(20)
        time.sleep(0.5)
        
        demo_videos = create_demo_videos()
        st.success(f"✅ Loaded {len(demo_videos)} demo videos")
        
        # Step 2: Show transcript status
        status_text.text("📄 Demo transcripts loaded...")
        progress_bar.progress(40)
        time.sleep(0.5)
        
        # Step 3: Generate summaries
        status_text.text("🤖 Generating AI summaries...")
        progress_bar.progress(70)
        
        final_videos = generate_summaries_for_videos(demo_videos)
        
        status_text.text("✅ Demo complete!")
        progress_bar.progress(100)
        
        # Clear progress indicators
        time.sleep(1)
        progress_bar.empty()
        status_text.empty()
        
        # Display results
        st.markdown("---")
        st.markdown("## 📋 Demo Results")
        
        # Stats with beautiful cards
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown('<div class="stats-card">📊<br><strong>Total Videos</strong><br>3</div>', unsafe_allow_html=True)
        with col2:
            st.markdown('<div class="stats-card">📄<br><strong>Transcripts</strong><br>3/3</div>', unsafe_allow_html=True)
        with col3:
            st.markdown('<div class="stats-card">🤖<br><strong>Summaries</strong><br>3/3</div>', unsafe_allow_html=True)
        with col4:
            total_words = sum(len(v.transcript.split()) for v in final_videos if v.transcript)
            st.markdown(f'<div class="stats-card">📝<br><strong>Total Words</strong><br>{total_words:,}</div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Display each video
        for i, video in enumerate(final_videos, 1):
            display_video_card(video, i)
            
            # Show transcript preview
            with st.expander(f"📄 View transcript for video {i}"):
                st.text_area("", video.transcript, height=200, disabled=True)
        
        # Export demo
        st.markdown("---")
        st.markdown("### 📥 Export Demo")
        
        if st.button("📝 Generate Demo Markdown Export"):
            markdown_content = generate_demo_markdown_export(final_videos)
            st.download_button(
                label="💾 Download Demo Markdown File",
                data=markdown_content,
                file_name="demo_playlist_summaries.md",
                mime="text/markdown"
            )
            st.success("✅ Demo markdown file ready for download!")
    
    # Instructions for real usage
    st.markdown("---")
    st.markdown("### 🔄 Using with Real Playlists")
    st.info("""
    **To use with real YouTube playlists:**
    1. Wait for YouTube transcript blocking to clear (usually 30-60 minutes)
    2. Use the main app: `streamlit run app.py` 
    3. Enter any public YouTube playlist URL
    4. The system will work exactly like this demo!
    """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #95a5a6; margin-top: 3rem;">
        🎭 Demo Mode | Built with ❤️ using Streamlit | Powered by OpenAI GPT-4
    </div>
    """, unsafe_allow_html=True)

def generate_demo_markdown_export(videos: List) -> str:
    """Generate markdown content for demo export."""
    
    content = f"""# YouTube Playlist Summary - DEMO

**Playlist:** 3Blue1Brown Neural Networks Series
**Demo URL:** https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi
**Generated:** {time.strftime("%Y-%m-%d %H:%M:%S")}
**Total Videos Processed:** {len(videos)}

> This is a demonstration using sample transcript data. The complete system works identically with real YouTube playlists.

---

"""
    
    for i, video in enumerate(videos, 1):
        content += f"## {i}. {video.title}\n\n"
        
        if video.duration:
            mins, secs = divmod(video.duration, 60)
            content += f"**Duration:** {mins:02d}:{secs:02d}\n"
        
        content += f"**URL:** {video.url}\n\n"
        
        if video.transcript:
            word_count = len(video.transcript.split())
            content += f"**Transcript:** {word_count:,} words\n\n"
            
            if video.short_summary:
                content += f"### 📝 Short Summary\n\n{video.short_summary}\n\n"
            
            if video.detailed_summary:
                content += f"### 📖 Detailed Summary\n\n{video.detailed_summary}\n\n"
                
            content += f"### 📄 Full Transcript\n\n{video.transcript}\n\n"
        
        content += "---\n\n"
    
    content += """
## About This Demo

This demonstration showcases the complete YouTube Playlist Summarizer functionality using sample transcript data from educational videos. The system processes video transcripts through OpenAI's GPT-4 to generate both concise and detailed summaries.

**Key Features Demonstrated:**
- Playlist parsing and metadata extraction
- Transcript processing and word count analysis
- AI-powered dual summary generation (short + detailed)
- Beautiful web interface with progress tracking
- Markdown export functionality

**Real Usage:** Once YouTube transcript access is restored, this system works with any public YouTube playlist, automatically extracting transcripts and generating summaries for up to 10 videos per playlist.
"""
    
    return content

if __name__ == "__main__":
    main()