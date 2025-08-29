"""
Demo mode with realistic transcript data to showcase the complete system.
Use this to test the full pipeline while YouTube is blocking transcript requests.
"""

from main import VideoInfo, generate_summaries_for_videos
from dotenv import load_dotenv

load_dotenv()

# Realistic transcript samples from educational YouTube videos
SAMPLE_TRANSCRIPTS = {
    "neural_network": """
    This is a 3. It's sloppily written and rendered at an extremely low resolution of 28x28 pixels, but your brain has no trouble recognizing it as a 3. And I want you to take a moment to appreciate how crazy it is that brains can do this so effortlessly. I mean, what are the muscles and neurons in your brain actually doing when you recognize this 3? Well, in machine learning, we mimic this process using something called a neural network. So what is a neural network exactly? To start, let me show you the simplest possible neural network, one that might learn to recognize handwritten digits. The structure is made up of layers of neurons where each individual neuron is essentially just a function that takes in some numbers and spits out a number. The network starts with an input layer where you would feed in the image, and it ends with an output layer which should give you the network's answer for what digit this is. In this case, I'm using a network with two hidden layers, each one with 16 neurons, and admittedly that's kind of an arbitrary choice. Frankly, I chose two layers based on how I want to motivate the structure in a moment, and 16, well that was just a nice number to fit on the screen. In practice, there's a lot of room to experiment with how many hidden layers you have and how many neurons each one has. The way the network operates is that activations in one layer determine the activations of the next layer. And of course, the heart of the network as a mechanism for processing information comes down to exactly how those activations from one layer bring about activations in the next layer. It's meant to be loosely analogous to how in biological networks of neurons, some groups of neurons firing cause certain others to fire. Now the network I'm showing here is already trained, meaning we've already figured out what all of these weights should be, so that it correctly classifies digits. But if we were seeing this network for the first time with no prior knowledge, figuring out what all these weights should be based on a training set would feel hopeless. But it turns out there's a really elegant algorithm for learning, called gradient descent, and what I want to do is give you a sense of how this algorithm works.
    """,
    
    "gradient_descent": """
    Last video I laid out the structure of a neural network. I'll give a quick recap here so that it's fresh in our minds, and then I have two main goals for this video. The first is to introduce the idea of gradient descent, which underlies not just how neural networks learn, but how a lot of other machine learning works as well. Then after that, we'll dig a little more into how this particular network is thinking about the specific task of recognizing digits. As a reminder, our goal is to get a network to learn to classify 10-digit images. Each image is 28x28 pixels, so that's 784 pixels total. I think of each of these as getting its own neuron in the input layer of the network, so we have 784 input neurons. Each pixel has a gray-scale value between 0 and 1, where 0 is black and 1 is white, and this number is the activation of the corresponding neuron. Our network has two hidden layers, each with 16 neurons, and the output layer has 10 neurons, corresponding to the 10 digits. The activation of each of these output neurons is some number between 0 and 1, and we want the activation of the neuron corresponding to the correct digit to be pushed towards 1, while all the others get pushed towards 0. Remember, the way information flows from one layer to the next is that you compute a weighted sum of all the activations in the first layer, and then you apply some function to that weighted sum, like the sigmoid function, to get the activation of each neuron in the next layer. So the network is determined by all of its weights and biases. That's a lot of parameters. This particular network has almost 13,000 parameters in total. So our question is, what values should all of these parameters have so that the network will do a good job classifying digits?
    """,
    
    "backpropagation": """
    Here, we tackle backpropagation, the core algorithm behind how neural networks learn. After a quick recap for where we are, the first thing I'll do is an intuitive walkthrough for what the algorithm is actually doing, without any reference to the formulas. Then, for those of you who do want to dive into the math, the next video goes through the calculus underlying all this. So right now, we're looking at the classic example of recognizing handwritten digits. In the last two videos, I talked about the structure of the network, and the cost function, and the idea that what we want is to find which weights and biases minimize this cost function. As a quick reminder, for a single training example, the cost is the sum of the squares of the differences between each output activation and the value we want it to have. And the cost of the full training set is just the average of those individual costs over all the tens of thousands of training examples. As conceptually nice as gradient descent is, and as well as it works in practice, when you first look at it, it feels like you're not making much progress. I mean, initially, the weights and biases are all random, so the network is basically just outputting random noise. So even for a very simple training example, like this image of a 3, the output looks all garbled. So you compute the gradient of the cost function, which tells you what nudges to all of these weights and biases cause the fastest decrease to the cost function. You nudge the weights accordingly, and then repeat this over and over. But especially early on, the predictions are still looking like random noise, so it can feel like you're getting nowhere, even though each iteration is indeed making the network perform better on the training set.
    """
}

def create_demo_videos() -> list[VideoInfo]:
    """Create demo video objects with realistic transcript data."""
    
    return [
        VideoInfo(
            id="aircAruvnKk",
            title="But what is a neural network? | Deep learning chapter 1",
            url="https://www.youtube.com/watch?v=aircAruvnKk",
            thumbnail="https://i.ytimg.com/vi/aircAruvnKk/mqdefault.jpg",
            duration=1120,  # 18:40
            is_available=True,
            transcript=SAMPLE_TRANSCRIPTS["neural_network"].strip(),
            transcript_error=None
        ),
        
        VideoInfo(
            id="IHZwWFHWa-w",
            title="Gradient descent, how neural networks learn | Deep Learning Chapter 2", 
            url="https://www.youtube.com/watch?v=IHZwWFHWa-w",
            thumbnail="https://i.ytimg.com/vi/IHZwWFHWa-w/mqdefault.jpg",
            duration=1233,  # 20:33
            is_available=True,
            transcript=SAMPLE_TRANSCRIPTS["gradient_descent"].strip(),
            transcript_error=None
        ),
        
        VideoInfo(
            id="Ilg3gGewQ5U",
            title="Backpropagation, intuitively | Deep Learning Chapter 3",
            url="https://www.youtube.com/watch?v=Ilg3gGewQ5U", 
            thumbnail="https://i.ytimg.com/vi/Ilg3gGewQ5U/mqdefault.jpg",
            duration=767,  # 12:47
            is_available=True,
            transcript=SAMPLE_TRANSCRIPTS["backpropagation"].strip(),
            transcript_error=None
        )
    ]

def demo_complete_pipeline():
    """Demonstrate the complete pipeline with sample data."""
    
    print("🎬 DEMO MODE: Complete YouTube Playlist Summarizer")
    print("="*60)
    print("Using sample transcript data to showcase full functionality")
    print("="*60)
    
    # Create demo videos
    demo_videos = create_demo_videos()
    
    print(f"\n📋 Processing {len(demo_videos)} videos...")
    
    # Display video info
    for i, video in enumerate(demo_videos, 1):
        mins, secs = divmod(video.duration, 60)
        word_count = len(video.transcript.split())
        print(f"{i}. {video.title}")
        print(f"   Duration: {mins:02d}:{secs:02d} | Transcript: {word_count:,} words")
    
    # Generate summaries
    print(f"\n🤖 Generating AI summaries...")
    final_videos = generate_summaries_for_videos(demo_videos)
    
    # Display complete results
    print(f"\n{'='*80}")
    print("🎯 COMPLETE RESULTS")
    print(f"{'='*80}")
    
    for i, video in enumerate(final_videos, 1):
        print(f"\n{i}. {video.title}")
        print(f"   Duration: {video.duration//60:02d}:{video.duration%60:02d}")
        print(f"   URL: {video.url}")
        print()
        
        if video.transcript:
            transcript_words = len(video.transcript.split())
            print(f"   📄 Transcript: {transcript_words:,} words extracted")
        
        if video.short_summary and video.detailed_summary:
            short_words = len(video.short_summary.split())
            detailed_words = len(video.detailed_summary.split())
            
            print(f"   📝 SHORT SUMMARY ({short_words} words):")
            print(f"   {video.short_summary}")
            print()
            print(f"   📖 DETAILED SUMMARY ({detailed_words} words):")
            print(f"   {video.detailed_summary}")
        else:
            print(f"   ❌ Summary Error: {video.summary_error}")
        
        print("-" * 80)
    
    # Statistics
    total_transcript_words = sum(len(v.transcript.split()) for v in final_videos if v.transcript)
    successful_summaries = sum(1 for v in final_videos if v.short_summary)
    
    print(f"\n📊 STATISTICS:")
    print(f"   Videos processed: {len(final_videos)}")
    print(f"   Total transcript words: {total_transcript_words:,}")
    print(f"   Successful summaries: {successful_summaries}/{len(final_videos)}")
    
    print(f"\n✨ This demonstrates the complete pipeline working end-to-end!")
    print(f"   Once YouTube transcript blocking clears, it will work exactly like this.")

if __name__ == "__main__":
    demo_complete_pipeline()