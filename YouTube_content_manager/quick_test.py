#!/usr/bin/env python3
"""
Quick test to check if YouTube transcript API is working.
Run this anytime to see if the blocking has cleared.
"""

from main import get_video_transcript
import time

def quick_transcript_test():
    """Quick test of YouTube transcript API status."""
    
    print("🧪 Quick YouTube Transcript API Test")
    print("="*40)
    
    # Test with a known video that has transcripts
    test_video_id = "aircAruvnKk"  # 3Blue1Brown neural network video
    test_title = "But what is a neural network?"
    
    print(f"Testing video: {test_title}")
    print(f"Video ID: {test_video_id}")
    print("Attempting transcript extraction...")
    print()
    
    start_time = time.time()
    transcript, error = get_video_transcript(test_video_id)
    end_time = time.time()
    
    print(f"⏱️ Test completed in {end_time - start_time:.2f} seconds")
    print()
    
    if transcript:
        word_count = len(transcript.split())
        char_count = len(transcript)
        
        print("✅ SUCCESS! Transcript API is working!")
        print(f"   📄 Transcript length: {word_count:,} words ({char_count:,} characters)")
        print(f"   📝 Preview: {transcript[:100]}...")
        print()
        print("🎉 Your YouTube Playlist Summarizer is ready to use!")
        print("   Run: streamlit run app.py")
        return True
        
    else:
        print("❌ STILL BLOCKED")
        print(f"   Error: {error}")
        print()
        
        if "blocking" in error.lower() or "ip" in error.lower():
            print("💡 This is YouTube's rate limiting protection")
            print("   Try again in 15-30 minutes, or:")
            print("   • Use a VPN to change your IP address")
            print("   • Switch to YouTube Data API backup")
            print("   • Continue with demo mode for now")
        
        return False

if __name__ == "__main__":
    quick_transcript_test()