Problem Statement: 
I watch a lot of YouTube and there's so many videos I'm interested in. However, content through audio and video form takes a long time to digest. Sometimes I just want to get the jist of a video. The problem with YouTube summarizer apps is that they do one link at a time. However, I would like it to summarize multiple videos at once. Also they cost money. 

Solution:
I would like to build a YouTube playlist summarizer that pulls multiple transcripts and turns them into summaries

Requirements:
* A user can enter a YouTube playlist URL at the top in some UI
* The system will take the URL, parse, and summarize the YouTube videos
* Must display each video of playlist and YouTube title and screenshot
* Must display a short summary and a detailed summary
* (nice to have) Can export transcripts into a MD file
* Error handling: Display "Private/unavailable" for videos that are private/unavailable
* Summaries are not stored, just temporary. A user will need to copy and paste the UI somewhere else
* The playlist size limit is 10 to summarize but can be adjustable via code

Technical Specs:
* Extract the YouTube video ID from the video link using regex.
* Use the video ID to extract the transcript using youtube-transcript-api.
* Write a prompt to summarize the video transcript.
* Send the prompt to GPT-4o using OpenAI’s Responses API

Not in scope:
* No authentication
* No performance requirements, for personal use only

Questions
* How should we display? I'd like to build a custom page potentially or maybe just use something simple or use shad.cn framework

