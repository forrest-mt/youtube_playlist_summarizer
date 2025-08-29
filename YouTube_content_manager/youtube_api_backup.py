"""
YouTube Data API v3 backup implementation for playlist parsing.

This provides a more reliable alternative to yt-dlp when YouTube blocks requests.
Requires a YouTube Data API key from Google Cloud Console.

Usage:
1. Get API key from https://console.cloud.google.com/apis/credentials
2. Add YOUTUBE_API_KEY to your .env file
3. Replace the import in main.py to switch over

Features:
- Official Google API (more stable)
- Clear rate limits (10,000 units/day free)
- Better error handling
- Handles private/deleted videos gracefully
"""

import os
from typing import List, Optional
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from main import VideoInfo


def extract_playlist_id_api(playlist_url: str) -> Optional[str]:
    """
    Extract playlist ID from YouTube playlist URL.
    Same implementation as main.py for consistency.
    """
    import re
    
    patterns = [
        r'list=([a-zA-Z0-9_-]+)',
        r'playlist\?list=([a-zA-Z0-9_-]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, playlist_url)
        if match:
            return match.group(1)
    return None


def get_playlist_videos_api(playlist_url: str, max_videos: int = 10) -> List[VideoInfo]:
    """
    Extract video information from YouTube playlist using YouTube Data API v3.
    
    Args:
        playlist_url: YouTube playlist URL
        max_videos: Maximum number of videos to process
    
    Returns:
        List of VideoInfo objects
    
    Raises:
        Exception: If API key is missing or API request fails
    """
    
    # Check for API key
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise Exception("YouTube Data API key not found. Please set YOUTUBE_API_KEY in your .env file")
    
    # Extract playlist ID
    playlist_id = extract_playlist_id_api(playlist_url)
    if not playlist_id:
        raise Exception("Invalid YouTube playlist URL")
    
    # Build YouTube API client
    try:
        youtube = build('youtube', 'v3', developerKey=api_key)
    except Exception as e:
        raise Exception(f"Failed to initialize YouTube API client: {str(e)}")
    
    videos = []
    next_page_token = None
    
    try:
        while len(videos) < max_videos:
            # Calculate how many videos to request this batch
            remaining_videos = max_videos - len(videos)
            page_size = min(remaining_videos, 50)  # API max is 50 per request
            
            # Get playlist items
            request = youtube.playlistItems().list(
                part='snippet,contentDetails',
                playlistId=playlist_id,
                maxResults=page_size,
                pageToken=next_page_token
            )
            
            response = request.execute()
            
            # Process each video in the response
            for item in response.get('items', []):
                if len(videos) >= max_videos:
                    break
                    
                snippet = item['snippet']
                
                # Check if video is available
                if snippet.get('title') == 'Private video' or snippet.get('title') == 'Deleted video':
                    videos.append(VideoInfo(
                        id="unavailable",
                        title="Private/Deleted Video",
                        url="",
                        thumbnail="",
                        is_available=False,
                        error_message="Video is private or has been deleted"
                    ))
                    continue
                
                # Extract video information
                video_id = snippet['resourceId']['videoId']
                title = snippet['title']
                thumbnail_url = snippet.get('thumbnails', {}).get('medium', {}).get('url', '')
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                
                # Get video duration (requires separate API call)
                duration = None
                try:
                    video_details = youtube.videos().list(
                        part='contentDetails',
                        id=video_id
                    ).execute()
                    
                    if video_details['items']:
                        duration_str = video_details['items'][0]['contentDetails']['duration']
                        duration = parse_youtube_duration(duration_str)
                        
                except Exception:
                    # If we can't get duration, just continue without it
                    pass
                
                video = VideoInfo(
                    id=video_id,
                    title=title,
                    url=video_url,
                    thumbnail=thumbnail_url,
                    duration=duration,
                    is_available=True
                )
                
                videos.append(video)
            
            # Check if there are more pages
            next_page_token = response.get('nextPageToken')
            if not next_page_token:
                break
    
    except HttpError as e:
        if e.resp.status == 403:
            raise Exception("YouTube API quota exceeded or invalid API key")
        elif e.resp.status == 404:
            raise Exception("Playlist not found or is private")
        else:
            raise Exception(f"YouTube API error: {str(e)}")
    
    except Exception as e:
        raise Exception(f"Error fetching playlist: {str(e)}")
    
    return videos


def parse_youtube_duration(duration_str: str) -> Optional[int]:
    """
    Parse YouTube API duration format (PT4M13S) to seconds.
    
    Args:
        duration_str: Duration in ISO 8601 format (e.g., "PT4M13S")
    
    Returns:
        Duration in seconds or None if parsing fails
    """
    import re
    
    # Remove PT prefix
    duration_str = duration_str.replace('PT', '')
    
    # Extract hours, minutes, seconds
    hours = 0
    minutes = 0
    seconds = 0
    
    # Match hours
    hours_match = re.search(r'(\d+)H', duration_str)
    if hours_match:
        hours = int(hours_match.group(1))
    
    # Match minutes
    minutes_match = re.search(r'(\d+)M', duration_str)
    if minutes_match:
        minutes = int(minutes_match.group(1))
    
    # Match seconds
    seconds_match = re.search(r'(\d+)S', duration_str)
    if seconds_match:
        seconds = int(seconds_match.group(1))
    
    return hours * 3600 + minutes * 60 + seconds


def test_youtube_api():
    """Test function to verify YouTube Data API setup."""
    
    print("Testing YouTube Data API v3...")
    print("=" * 50)
    
    # Check API key
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        print("❌ YouTube Data API key not found!")
        print("To set up:")
        print("1. Go to https://console.cloud.google.com/apis/credentials")
        print("2. Create a new API key")
        print("3. Enable YouTube Data API v3")
        print("4. Add YOUTUBE_API_KEY=your-key to .env file")
        return False
    
    print(f"✓ API key found: {api_key[:10]}...")
    
    # Test with a known playlist
    test_url = "https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi"
    
    try:
        videos = get_playlist_videos_api(test_url, max_videos=3)
        
        print(f"✓ Successfully fetched {len(videos)} videos")
        
        for i, video in enumerate(videos, 1):
            if video.is_available:
                duration_str = f"{video.duration//60:02d}:{video.duration%60:02d}" if video.duration else "Unknown"
                print(f"  {i}. {video.title[:50]}... ({duration_str})")
            else:
                print(f"  {i}. ❌ {video.error_message}")
        
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        return False


if __name__ == "__main__":
    # Load environment variables for testing
    from dotenv import load_dotenv
    load_dotenv()
    
    test_youtube_api()