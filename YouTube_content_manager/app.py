import streamlit as st
import time
from typing import List
from main import (
    extract_playlist_id, 
    get_playlist_videos, 
    get_transcripts_for_videos, 
    generate_summaries_for_videos,
    VideoInfo
)

# Page config
st.set_page_config(
    page_title="YouTube Playlist Summarizer",
    page_icon="🎥",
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
    
    .error-message {
        background: #ffe8e8;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #e74c3c;
        color: #c0392b;
    }
</style>
""", unsafe_allow_html=True)

def display_video_card(video: VideoInfo, index: int):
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
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🎥 YouTube Playlist Summarizer</h1>', unsafe_allow_html=True)
    
    # Description
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem; color: #7f8c8d;">
        Transform your YouTube playlists into concise summaries! Enter a playlist URL below to get both short and detailed summaries of each video.
    </div>
    """, unsafe_allow_html=True)
    
    # Input section
    st.markdown("### 🔗 Playlist Input")
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        playlist_url = st.text_input(
            "",
            placeholder="https://www.youtube.com/playlist?list=YOUR_PLAYLIST_ID",
            help="Paste your YouTube playlist URL here"
        )
    
    with col2:
        st.write("")  # Spacing
        process_button = st.button("🚀 Process Playlist", type="primary")
    
    # Settings
    with st.expander("⚙️ Settings"):
        max_videos = st.slider("Maximum videos to process", 1, 10, 5, help="Limit the number of videos to avoid long processing times and API costs")
        
        col1, col2 = st.columns(2)
        with col1:
            show_transcripts = st.checkbox("Show transcript previews", value=False)
        with col2:
            enable_export = st.checkbox("Enable markdown export", value=True)
    
    # Process playlist
    if process_button and playlist_url:
        
        # Validate URL
        playlist_id = extract_playlist_id(playlist_url)
        if not playlist_id:
            st.error("❌ Invalid YouTube playlist URL. Please check the format.")
            st.stop()
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Step 1: Extract playlist videos
            status_text.text("🎬 Extracting playlist videos...")
            progress_bar.progress(20)
            
            videos = get_playlist_videos(playlist_url, max_videos=max_videos)
            
            if not videos:
                st.error("❌ No videos found in playlist or playlist is private.")
                st.stop()
            
            available_videos = [v for v in videos if v.is_available]
            st.success(f"✅ Found {len(available_videos)} available videos out of {len(videos)} total")
            
            # Step 2: Extract transcripts
            status_text.text("📄 Extracting video transcripts...")
            progress_bar.progress(40)
            
            videos_with_transcripts = get_transcripts_for_videos(videos)
            
            # Step 3: Generate summaries
            videos_with_successful_transcripts = [v for v in videos_with_transcripts if v.transcript]
            
            if videos_with_successful_transcripts:
                status_text.text("🤖 Generating AI summaries...")
                progress_bar.progress(70)
                
                final_videos = generate_summaries_for_videos(videos_with_transcripts)
                
                status_text.text("✅ Processing complete!")
                progress_bar.progress(100)
                
                # Clear progress indicators
                time.sleep(1)
                progress_bar.empty()
                status_text.empty()
                
                # Display results
                st.markdown("---")
                st.markdown("## 📋 Summary Results")
                
                # Stats
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Videos", len(videos))
                with col2:
                    st.metric("Transcripts Found", len([v for v in final_videos if v.transcript]))
                with col3:
                    st.metric("Summaries Generated", len([v for v in final_videos if v.short_summary]))
                with col4:
                    total_words = sum(len(v.transcript.split()) for v in final_videos if v.transcript)
                    st.metric("Total Words", f"{total_words:,}")
                
                # Display each video
                for i, video in enumerate(final_videos, 1):
                    display_video_card(video, i)
                    
                    # Show transcript preview if enabled
                    if show_transcripts and video.transcript:
                        with st.expander(f"📄 View transcript for video {i}"):
                            st.text_area("", video.transcript, height=200, disabled=True)
                
                # Export option
                if enable_export:
                    st.markdown("---")
                    st.markdown("### 📥 Export Options")
                    
                    if st.button("📝 Generate Markdown Export"):
                        markdown_content = generate_markdown_export(final_videos, playlist_url)
                        st.download_button(
                            label="💾 Download Markdown File",
                            data=markdown_content,
                            file_name="playlist_summaries.md",
                            mime="text/markdown"
                        )
            else:
                progress_bar.progress(100)
                status_text.empty()
                progress_bar.empty()
                st.warning("⚠️ No transcripts could be extracted. This might be due to:")
                st.markdown("""
                - YouTube rate limiting (try again in 30-60 minutes)
                - Videos have transcripts disabled
                - Private or unavailable videos
                - Network connectivity issues
                """)
                
                # Still show the videos that were found
                if videos:
                    st.markdown("### Videos Found (without transcripts):")
                    for i, video in enumerate(videos, 1):
                        if video.is_available:
                            st.write(f"{i}. **{video.title}** - {video.duration//60:02d}:{video.duration%60:02d}")
                        else:
                            st.write(f"{i}. ❌ {video.error_message}")
                
        except Exception as e:
            progress_bar.empty()
            status_text.empty()
            st.error(f"❌ An error occurred: {str(e)}")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #95a5a6; margin-top: 3rem;">
        Built with ❤️ using Streamlit | Powered by OpenAI GPT-4
    </div>
    """, unsafe_allow_html=True)

def generate_markdown_export(videos: List[VideoInfo], playlist_url: str) -> str:
    """Generate markdown content for export."""
    
    content = f"""# YouTube Playlist Summary

**Playlist URL:** {playlist_url}
**Generated:** {time.strftime("%Y-%m-%d %H:%M:%S")}
**Total Videos Processed:** {len(videos)}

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
            
        else:
            content += f"**Error:** {video.transcript_error}\n\n"
        
        content += "---\n\n"
    
    return content

if __name__ == "__main__":
    main()