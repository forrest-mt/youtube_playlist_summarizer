import re
import os
import time
import yt_dlp
from typing import List, Dict, Optional
from dataclasses import dataclass
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound, VideoUnavailable
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


@dataclass
class VideoInfo:
    id: str
    title: str
    url: str
    thumbnail: str
    duration: Optional[int] = None
    is_available: bool = True
    error_message: Optional[str] = None
    transcript: Optional[str] = None
    transcript_error: Optional[str] = None
    short_summary: Optional[str] = None
    detailed_summary: Optional[str] = None
    summary_error: Optional[str] = None


def extract_playlist_id(playlist_url: str) -> Optional[str]:
    """Extract playlist ID from YouTube playlist URL."""
    patterns = [
        r'list=([a-zA-Z0-9_-]+)',
        r'playlist\?list=([a-zA-Z0-9_-]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, playlist_url)
        if match:
            return match.group(1)
    return None


def get_playlist_videos(playlist_url: str, max_videos: int = 10) -> List[VideoInfo]:
    """
    Extract video information from YouTube playlist using yt-dlp.
    
    Args:
        playlist_url: YouTube playlist URL
        max_videos: Maximum number of videos to process (default 10)
    
    Returns:
        List of VideoInfo objects
    """
    videos = []
    
    # Configure yt-dlp options
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,  # Don't download, just get metadata
        'playlist_items': f'1:{max_videos}',  # Limit to first N videos
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract playlist info
            playlist_info = ydl.extract_info(playlist_url, download=False)
            
            if not playlist_info or 'entries' not in playlist_info:
                print(f"Error: Could not extract playlist information")
                return videos
            
            print(f"Found {len(playlist_info['entries'])} videos in playlist")
            
            # Process each video in the playlist
            for entry in playlist_info['entries']:
                if len(videos) >= max_videos:
                    break
                    
                if entry is None:
                    # Skip unavailable videos
                    videos.append(VideoInfo(
                        id="unavailable",
                        title="Private/Unavailable Video",
                        url="",
                        thumbnail="",
                        is_available=False,
                        error_message="Video is private or unavailable"
                    ))
                    continue
                
                # Create VideoInfo object
                video = VideoInfo(
                    id=entry.get('id', ''),
                    title=entry.get('title', 'Unknown Title'),
                    url=entry.get('webpage_url', f"https://www.youtube.com/watch?v={entry.get('id', '')}"),
                    thumbnail=entry.get('thumbnail', ''),
                    duration=entry.get('duration'),
                    is_available=True
                )
                videos.append(video)
                
    except Exception as e:
        print(f"Error processing playlist: {str(e)}")
        return []
    
    return videos


def get_video_transcript(video_id: str) -> tuple[Optional[str], Optional[str]]:
    """
    Extract transcript for a single YouTube video.
    
    Args:
        video_id: YouTube video ID
        
    Returns:
        Tuple of (transcript_text, error_message)
    """
    try:
        # Create API instance
        api = YouTubeTranscriptApi()
        
        # Try different approaches in order of preference
        try:
            # First, try to get English transcript directly
            transcript_data = api.fetch(video_id, languages=['en'])
            full_text = ' '.join([entry.text for entry in transcript_data])
            full_text = full_text.replace('\n', ' ').strip()
            return full_text, None
            
        except Exception as first_error:
            # If English fails, try auto-generated English
            try:
                # Get list of available transcripts
                transcript_list = api.list(video_id)
                
                # Look for English auto-generated specifically
                for transcript in transcript_list:
                    transcript_info = str(transcript)
                    if 'en' in transcript_info and 'auto-generated' in transcript_info.lower():
                        transcript_data = transcript.fetch()
                        full_text = ' '.join([entry.text for entry in transcript_data])
                        full_text = full_text.replace('\n', ' ').strip()
                        return full_text, None
                
                # If no auto-generated English, try any English transcript
                for transcript in transcript_list:
                    transcript_info = str(transcript)
                    if 'en' in transcript_info:
                        transcript_data = transcript.fetch()
                        full_text = ' '.join([entry.text for entry in transcript_data])
                        full_text = full_text.replace('\n', ' ').strip()
                        return full_text, None
                
                # If no English at all, try first available
                transcript_list = api.list(video_id)  # Reset iterator
                first_transcript = next(iter(transcript_list))
                transcript_data = first_transcript.fetch()
                full_text = ' '.join([entry.text for entry in transcript_data])
                full_text = full_text.replace('\n', ' ').strip()
                return full_text, None
                
            except Exception as second_error:
                # Check if this is an IP blocking issue
                error_msg = str(second_error).lower()
                if 'ip' in error_msg and 'block' in error_msg:
                    return None, "YouTube is blocking transcript requests (try again later or use VPN)"
                elif 'too many requests' in error_msg:
                    return None, "Rate limited by YouTube (try again in a few minutes)"
                else:
                    return None, f"Transcript unavailable: {str(second_error)[:100]}..."
            
    except TranscriptsDisabled:
        return None, "Transcripts are disabled for this video"
    except NoTranscriptFound:
        return None, "No transcript found for this video"
    except VideoUnavailable:
        return None, "Video is unavailable"
    except Exception as e:
        error_msg = str(e).lower()
        if 'ip' in error_msg and 'block' in error_msg:
            return None, "YouTube is blocking transcript requests (try again later or use VPN)"
        return None, f"Error extracting transcript: {str(e)[:100]}..."


def get_transcripts_for_videos(videos: List[VideoInfo]) -> List[VideoInfo]:
    """
    Extract transcripts for all videos in the list with rate limiting protection.
    
    Args:
        videos: List of VideoInfo objects
        
    Returns:
        Updated list with transcript data
    """
    print(f"\nExtracting transcripts for {len(videos)} videos...")
    
    for i, video in enumerate(videos, 1):
        if not video.is_available:
            print(f"{i}. Skipping unavailable video: {video.title[:50]}...")
            continue
        
        # Add delay between requests to avoid rate limiting (except for first video)
        if i > 1:
            print("   ⏳ Waiting 3 seconds to avoid rate limiting...")
            time.sleep(3)
            
        print(f"{i}. Getting transcript for: {video.title[:50]}...")
        
        transcript, error = get_video_transcript(video.id)
        video.transcript = transcript
        video.transcript_error = error
        
        if transcript:
            word_count = len(transcript.split())
            print(f"   ✓ Transcript extracted ({word_count} words)")
        else:
            print(f"   ✗ {error}")
    
    return videos


def create_summary_prompt(title: str, transcript: str, summary_type: str) -> str:
    """
    Create a structured prompt for OpenAI summarization.
    
    Args:
        title: Video title
        transcript: Full video transcript
        summary_type: 'short' or 'detailed'
    
    Returns:
        Formatted prompt string
    """
    if summary_type == 'short':
        return f"""Please provide a concise bullet-point summary of this YouTube video (approximately 50 words total).

Video Title: {title}

Transcript: {transcript}

Instructions:
- Use 3-4 bullet points
- Put each bullet point on a separate line
- Focus on the main topic and key insights  
- Keep each bullet brief and clear
- Avoid technical jargon unless essential
- Make it engaging and informative

Format exactly as:
• [Main point 1]

• [Key insight 2]

• [Important detail 3]

• [Conclusion/takeaway]

IMPORTANT: Each bullet point must be on its own line with a blank line between bullets.

Short Summary:"""
    
    elif summary_type == 'detailed':
        return f"""Please provide a comprehensive bullet-point summary of this YouTube video (up to 500 words).

Video Title: {title}

Transcript: {transcript}

Instructions:
- Use bullet points organized by topic/section
- Cover all main topics and key points discussed
- Include important examples or explanations given
- Add sub-bullets for supporting details when helpful
- Make it detailed and accessible
- Include actionable insights if applicable

Format as:
• **Main Topic 1**: [Description]
  - Supporting detail
  - Example or explanation
• **Main Topic 2**: [Description]
  - Key insight
  - Practical application
• **Conclusion/Takeaways**: [Summary of key points]

Detailed Summary:"""


def summarize_transcript(title: str, transcript: str) -> tuple[Optional[str], Optional[str], Optional[str]]:
    """
    Generate both short and detailed summaries using OpenAI.
    
    Args:
        title: Video title
        transcript: Full video transcript
        
    Returns:
        Tuple of (short_summary, detailed_summary, error_message)
    """
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        if not os.getenv("OPENAI_API_KEY"):
            return None, None, "OpenAI API key not found. Please set OPENAI_API_KEY in your .env file"
        
        # Generate short summary
        short_prompt = create_summary_prompt(title, transcript, 'short')
        short_response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": short_prompt}],
            max_tokens=100,
            temperature=0.3
        )
        short_summary = short_response.choices[0].message.content.strip()
        
        # Generate detailed summary
        detailed_prompt = create_summary_prompt(title, transcript, 'detailed')
        detailed_response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": detailed_prompt}],
            max_tokens=300,
            temperature=0.3
        )
        detailed_summary = detailed_response.choices[0].message.content.strip()
        
        return short_summary, detailed_summary, None
        
    except Exception as e:
        return None, None, f"Error generating summaries: {str(e)}"


def generate_summaries_for_videos(videos: List[VideoInfo]) -> List[VideoInfo]:
    """
    Generate summaries for all videos with transcripts.
    
    Args:
        videos: List of VideoInfo objects with transcripts
        
    Returns:
        Updated list with summary data
    """
    videos_with_transcripts = [v for v in videos if v.transcript and v.is_available]
    
    if not videos_with_transcripts:
        print("No videos with transcripts found for summarization.")
        return videos
    
    print(f"\nGenerating summaries for {len(videos_with_transcripts)} videos...")
    
    for i, video in enumerate(videos_with_transcripts, 1):
        print(f"{i}. Creating summaries for: {video.title[:50]}...")
        
        short_summary, detailed_summary, error = summarize_transcript(video.title, video.transcript)
        
        video.short_summary = short_summary
        video.detailed_summary = detailed_summary
        video.summary_error = error
        
        if short_summary and detailed_summary:
            short_words = len(short_summary.split())
            detailed_words = len(detailed_summary.split())
            print(f"   ✓ Summaries generated (Short: {short_words} words, Detailed: {detailed_words} words)")
        else:
            print(f"   ✗ {error}")
    
    return videos


def main():
    """Test the complete YouTube playlist summarizer functionality."""
    # Test with a sample playlist URL
    test_url = input("Enter YouTube playlist URL: ")
    
    if not test_url.strip():
        print("No URL provided, exiting...")
        return
    
    playlist_id = extract_playlist_id(test_url)
    if not playlist_id:
        print("Error: Invalid YouTube playlist URL")
        return
    
    print(f"Playlist ID: {playlist_id}")
    print("Extracting videos...")
    
    videos = get_playlist_videos(test_url, max_videos=3)  # Reduced to 3 for testing summaries
    
    if not videos:
        print("No videos found or error occurred")
        return
    
    print(f"\nFound {len(videos)} videos:")
    print("-" * 60)
    
    for i, video in enumerate(videos, 1):
        if video.is_available:
            print(f"{i}. {video.title}")
            print(f"   ID: {video.id}")
            if video.duration:
                mins, secs = divmod(video.duration, 60)
                print(f"   Duration: {mins:02d}:{secs:02d}")
            print()
        else:
            print(f"{i}. {video.error_message}")
            print()
    
    # Extract transcripts
    videos_with_transcripts = get_transcripts_for_videos(videos)
    
    # Generate summaries
    videos_with_summaries = generate_summaries_for_videos(videos_with_transcripts)
    
    # Display final results
    print(f"\n{'='*80}")
    print("FINAL RESULTS: VIDEO SUMMARIES")
    print(f"{'='*80}")
    
    for i, video in enumerate(videos_with_summaries, 1):
        print(f"\n{i}. {video.title}")
        print(f"   Duration: {video.duration // 60:02d}:{video.duration % 60:02d}" if video.duration else "   Duration: Unknown")
        print(f"   URL: {video.url}")
        print()
        
        if video.transcript:
            transcript_words = len(video.transcript.split())
            print(f"   📄 Transcript: {transcript_words} words extracted")
        else:
            print(f"   ❌ Transcript: {video.transcript_error}")
            continue
        
        if video.short_summary and video.detailed_summary:
            print(f"   📝 SHORT SUMMARY ({len(video.short_summary.split())} words):")
            print(f"   {video.short_summary}")
            print()
            print(f"   📖 DETAILED SUMMARY ({len(video.detailed_summary.split())} words):")
            print(f"   {video.detailed_summary}")
        else:
            print(f"   ❌ Summaries: {video.summary_error}")
        
        print("-" * 80)


if __name__ == "__main__":
    main()
