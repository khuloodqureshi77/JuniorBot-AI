#!/usr/bin/env python3
"""
Enhanced YouTube Video Transcript Processor
Downloads transcripts directly and stores them as vector embeddings in ChromaDB for RAG context
"""

import json
import os
import time
import re
from typing import Dict, List, Optional
from urllib.parse import urlparse, parse_qs
import sys

# Add the current directory to Python path for imports
sys.path.append('.')

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    from app.services.vector_service import VectorService
    from app.core.config import settings
except ImportError as e:
    print(f"Import error: {e}")
    print("Please install required packages: pip install youtube-transcript-api")
    sys.exit(1)

# Configuration
VIDEOS_FILE = "videos_to_process.json"
MAX_RETRIES = 3
RETRY_DELAY = 2

def extract_video_id(url: str) -> Optional[str]:
    """Extract YouTube video ID from various URL formats"""
    try:
        # Handle different YouTube URL formats
        if 'youtube.com/watch' in url:
            parsed_url = urlparse(url)
            query_params = parse_qs(parsed_url.query)
            video_id = query_params.get('v', [None])[0]
            return video_id
        elif 'youtu.be/' in url:
            video_id = url.split('youtu.be/')[-1].split('?')[0]
            return video_id
        elif 'youtube.com/embed/' in url:
            video_id = url.split('youtube.com/embed/')[-1].split('?')[0]
            return video_id
        else:
            print(f"Unsupported URL format: {url}")
            return None
    except Exception as e:
        print(f"Error extracting video ID from {url}: {e}")
        return None

def load_existing_transcript(video_id: str) -> Optional[str]:
    """Load transcript from existing transcripts.json file"""
    try:
        if not os.path.exists("transcripts.json"):
            print(f"  ❌ transcripts.json file not found")
            return None
        
        with open("transcripts.json", 'r', encoding='utf-8') as f:
            transcripts = json.load(f)
        
        # Find the transcript for this video ID
        for transcript_data in transcripts:
            if transcript_data.get('video_id') == video_id:
                transcript = transcript_data.get('transcript', '')
                if transcript:
                    print(f"  ✅ Found existing transcript ({len(transcript)} characters)")
                    return transcript
                else:
                    print(f"  ❌ Transcript is empty for this video")
                    return None
        
        print(f"  ❌ No transcript found for video ID: {video_id}")
        return None
        
    except Exception as e:
        print(f"  ❌ Error loading existing transcript: {e}")
        return None

def download_transcript(video_id: str, retries: int = MAX_RETRIES) -> Optional[str]:
    """Download transcript for a YouTube video (fallback to existing transcripts)"""
    # First try to load from existing transcripts
    existing_transcript = load_existing_transcript(video_id)
    if existing_transcript:
        return existing_transcript
    
    # If no existing transcript, try to download (but this will likely fail due to IP blocking)
    print(f"  ⚠️  No existing transcript found, attempting to download from YouTube...")
    print(f"  ⚠️  Note: YouTube may block requests due to IP restrictions")
    
    for attempt in range(1, retries + 1):
        try:
            print(f"  Attempting to download transcript (attempt {attempt}/{retries})...")
            
            # Create API instance and get transcript list
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)
            
            # Try to get English transcript first, then fallback to any available
            transcript = None
            try:
                transcript = transcript_list.find_transcript(['en'])
                print(f"  Found English transcript")
            except:
                try:
                    transcript = transcript_list.find_transcript(['en-US'])
                    print(f"  Found English (US) transcript")
                except:
                    try:
                        transcript = transcript_list.find_transcript(['en-GB'])
                        print(f"  Found English (UK) transcript")
                    except:
                        # Get the first available transcript
                        transcript = transcript_list[0]
                        print(f"  Found transcript in: {transcript.language_code}")
            
            # Fetch the transcript
            transcript_data = transcript.fetch()
            
            if transcript_data:
                # Combine all transcript parts
                full_transcript = ""
                for part in transcript_data:
                    full_transcript += part.text + " "  # Use .text attribute, not ['text']
                
                # Clean up the transcript
                full_transcript = re.sub(r'\s+', ' ', full_transcript).strip()
                
                if full_transcript:
                    print(f"  ✅ Successfully downloaded transcript ({len(full_transcript)} characters)")
                    return full_transcript
                else:
                    print(f"  ❌ Transcript is empty")
                    return None
            else:
                print(f"  ❌ No transcript data found")
                return None
                
        except Exception as e:
            print(f"  ❌ Attempt {attempt} failed: {str(e)}")
            if attempt < retries:
                print(f"  Waiting {RETRY_DELAY} seconds before retry...")
                time.sleep(RETRY_DELAY)
            else:
                print(f"  ❌ Failed to download transcript after {retries} attempts")
                return None
    
    return None

def normalize_topic(topic: str) -> str:
    """Normalize topic names to match your system's expected topics"""
    topic_lower = topic.lower().strip()
    
    # Map to your system's topic categories
    topic_mapping = {
        "physical science": "physics",
        "physics": "physics",
        "chemistry": "chemistry", 
        "biology": "biology",
        "mathematics": "mathematics",
        "math": "mathematics",
        "general": "general"
    }
    
    # Check for specific keywords in the topic
    if any(word in topic_lower for word in ["atom", "molecule", "chemical", "reaction", "element"]):
        return "chemistry"
    elif any(word in topic_lower for word in ["force", "motion", "energy", "gravity", "velocity", "acceleration"]):
        return "physics"
    elif any(word in topic_lower for word in ["cell", "organism", "dna", "gene", "species"]):
        return "biology"
    elif any(word in topic_lower for word in ["equation", "algebra", "geometry", "calculus", "number"]):
        return "mathematics"
    
    # Return mapped topic or original if no match
    return topic_mapping.get(topic_lower, topic_lower)

def create_video_metadata_json(videos_data: List[Dict], output_file: str = "video_metadata_complete.json"):
    """Create a comprehensive JSON file with video metadata including clip information"""
    try:
        complete_metadata = []
        
        for video in videos_data:
            url = video.get('url', '')
            topic = video.get('topic', 'General')
            title = video.get('titles', 'Untitled')
            
            # Extract video ID
            video_id = extract_video_id(url)
            
            # Create metadata entry
            metadata_entry = {
                "video_id": video_id,
                "url": url,
                "title": title,
                "topic": topic,
                "normalized_topic": normalize_topic(topic),
                "duration": 0,  # Will be filled later if needed
                "transcript": "",  # Will be filled after processing
                "clips": [
                    # Template for manual clip updates
                    # You can manually add clips like this:
                    # {
                    #     "start_time": 0,  # Start time in seconds
                    #     "end_time": 30,   # End time in seconds
                    #     "title": "Introduction to the topic",
                    #     "description": "Brief description of what happens in this clip",
                    #     "keywords": ["introduction", "basics", "overview"]
                    # }
                ],
                "processed": False,
                "transcript_length": 0,
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S")
            }
            
            complete_metadata.append(metadata_entry)
        
        # Save to JSON file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(complete_metadata, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Created comprehensive metadata file: {output_file}")
        print(f"📝 This file contains {len(complete_metadata)} video entries")
        print(f"🎬 You can manually update the 'clips' array with timestamp information")
        print(f"⏰ Clip format: start_time (seconds), end_time (seconds), title, description, keywords")
        
        return output_file
        
    except Exception as e:
        print(f"❌ Error creating metadata file: {e}")
        return None

def update_metadata_with_transcripts(video_id: str, transcript: str, metadata_file: str = "video_metadata_complete.json"):
    """Update the metadata file with transcript information after processing"""
    try:
        if not os.path.exists(metadata_file):
            print(f"⚠️  Metadata file {metadata_file} not found, skipping transcript update")
            return
        
        # Load existing metadata
        with open(metadata_file, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        # Find and update the video entry
        for entry in metadata:
            if entry.get('video_id') == video_id:
                entry['transcript'] = transcript
                entry['transcript_length'] = len(transcript)
                entry['processed'] = True
                entry['updated_at'] = time.strftime("%Y-%m-%d %H:%M:%S")
                break
        
        # Save updated metadata
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"  📝 Updated metadata for video {video_id}")
        
    except Exception as e:
        print(f"  ⚠️  Could not update metadata: {e}")

def process_video(video_data: Dict, vector_service: VectorService, metadata_file: str = "video_metadata_complete.json") -> bool:
    """Process a single video: download transcript and store in vector database"""
    url = video_data.get('url', '')
    topic = video_data.get('topic', 'General')
    title = video_data.get('titles', 'Untitled')  # Note: your JSON uses 'titles' not 'title'
    
    print(f"\n🎬 Processing: {title}")
    print(f"   URL: {url}")
    print(f"   Topic: {topic}")
    
    # Extract video ID
    video_id = extract_video_id(url)
    if not video_id:
        print(f"   ❌ Could not extract video ID from URL")
        return False
    
    print(f"   Video ID: {video_id}")
    
    # Download transcript
    transcript = download_transcript(video_id)
    if not transcript:
        print(f"   ❌ Failed to download transcript")
        return False
    
    # Normalize topic
    normalized_topic = normalize_topic(topic)
    print(f"   Normalized Topic: {normalized_topic}")
    
    try:
        # Store transcript in vector database
        print(f"   📚 Storing transcript in vector database...")
        vector_service.add_transcript(
            video_id=video_id,
            transcript=transcript,
            topic=normalized_topic,
            title=title
        )
        
        # Update metadata file with transcript
        update_metadata_with_transcripts(video_id, transcript, metadata_file)
        
        print(f"   ✅ Successfully processed and stored in vector database")
        return True
        
    except Exception as e:
        print(f"   ❌ Error storing in vector database: {e}")
        return False

def cleanup_existing_embeddings(vector_service: VectorService):
    """Clean up existing embeddings to start fresh"""
    try:
        print("🧹 Cleaning up existing embeddings...")
        count = vector_service.collection.count()
        if count > 0:
            # Delete all documents in the collection
            vector_service.collection.delete(where={})
            print(f"✅ Deleted {count} existing embeddings")
            print("🆕 Database is now clean and ready for new processing")
        else:
            print("✅ Database is already empty")
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")

def process_videos_from_json():
    """Process all videos from the JSON file"""
    if not os.path.exists(VIDEOS_FILE):
        print(f"❌ {VIDEOS_FILE} not found. Please create this file with your video data.")
        return
    
    try:
        # Load video data
        with open(VIDEOS_FILE, 'r', encoding='utf-8') as f:
            videos = json.load(f)
        
        if not videos:
            print(f"❌ {VIDEOS_FILE} is empty. Please add video entries.")
            return
        
        print(f"📋 Found {len(videos)} videos to process")
        
        # Create comprehensive metadata file first
        print("\n📝 Creating comprehensive metadata file...")
        metadata_file = create_video_metadata_json(videos)
        if not metadata_file:
            print("❌ Failed to create metadata file, but continuing with processing...")
            metadata_file = "video_metadata_complete.json"
        
        # Initialize vector service
        print("\n🔧 Initializing vector service...")
        try:
            vector_service = VectorService()
            print("✅ Vector service initialized successfully")
        except Exception as e:
            print(f"❌ Failed to initialize vector service: {e}")
            return
        
        # Check if database has existing data and ask user what to do
        existing_count = vector_service.collection.count()
        if existing_count > 0:
            print(f"\n⚠️  Found {existing_count} existing embeddings in database")
            print("🔄 New processing will use enhanced chunking strategy")
            cleanup_choice = input("Do you want to delete existing embeddings and start fresh? (y/n): ").lower().strip()
            
            if cleanup_choice == 'y':
                cleanup_existing_embeddings(vector_service)
            else:
                print("📝 Keeping existing embeddings - new ones will be added")
        
        # Process each video
        successful = 0
        failed = 0
        
        for i, video in enumerate(videos, 1):
            print(f"\n{'='*60}")
            print(f"📹 Video {i}/{len(videos)}")
            
            
            if process_video(video, vector_service, metadata_file):
                successful += 1
            else:
                failed += 1
            
            # Small delay between videos to be respectful
            if i < len(videos):
                print("   ⏳ Waiting 1 second before next video...")
                time.sleep(1)
        
        # Summary
        print(f"\n{'='*60}")
        print("🎉 PROCESSING COMPLETE!")
        print(f"✅ Successful: {successful}")
        print(f"❌ Failed: {failed}")
        print(f"📊 Total: {len(videos)}")
        
        if successful > 0:
            print(f"\n🎯 Vector database now contains {successful} video transcripts")
            print("🔍 These can now be used for RAG context in your chatbot!")
            
            # Show vector database stats
            try:
                stats = vector_service.get_collection_stats()
                print(f"📈 Vector DB Stats: {stats}")
                
                # Show detailed chunking statistics
                chunking_stats = vector_service.get_chunking_stats()
                print(f"✂️  Chunking Stats: {chunking_stats}")
                
            except Exception as e:
                print(f"⚠️  Could not retrieve vector DB stats: {e}")
            
            # Show metadata file info
            print(f"\n📁 Metadata file created: {metadata_file}")
            print("🎬 You can now manually edit this file to add clip timestamps")
            print("⏰ Example clip format:")
            print("   {")
            print('     "start_time": 0,')
            print('     "end_time": 30,')
            print('     "title": "Introduction",')
            print('     "description": "Topic introduction",')
            print('     "keywords": ["intro", "basics"]')
            print("   }")
        
    except FileNotFoundError:
        print(f"❌ File {VIDEOS_FILE} not found")
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in {VIDEOS_FILE}: {str(e)}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

def create_sample_json():
    """Create a sample JSON file with the correct format"""
    sample_videos = [
        {
            "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "topic": "Physical Science",
            "titles": "Sample Physics Video"
        },
        {
            "url": "https://www.youtube.com/watch?v=ANOTHER_VIDEO_ID",
            "topic": "Physical Science", 
            "titles": "Sample Chemistry Video"
        }
    ]
    
    with open(VIDEOS_FILE, "w", encoding='utf-8') as f:
        json.dump(sample_videos, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Created sample {VIDEOS_FILE} file")
    print("📝 Please edit this file with your actual video links")
    print("\n💡 After running the script, you'll get 'video_metadata_complete.json'")
    print("   You can manually add clip timestamps to that file for UI integration")

def check_dependencies():
    """Check if all required packages are installed"""
    try:
        import youtube_transcript_api
        print("✅ youtube-transcript-api is installed")
    except ImportError:
        print("❌ youtube-transcript-api is not installed")
        print("   Install with: pip install youtube-transcript-api")
        return False
    
    try:
        import chromadb
        print("✅ chromadb is installed")
    except ImportError:
        print("❌ chromadb is not installed")
        print("   Install with: pip install chromadb")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 Enhanced YouTube Video Transcript Processor")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies and try again.")
        sys.exit(1)
    
    # Check if videos file exists
    if not os.path.exists(VIDEOS_FILE):
        print(f"\n❌ {VIDEOS_FILE} not found.")
        create_sample = input("Would you like me to create a sample file? (y/n): ").lower().strip()
        if create_sample == 'y':
            create_sample_json()
            print(f"\n📝 Please edit {VIDEOS_FILE} with your actual video links, then run this script again.")
        else:
            print("Please create the videos file manually and try again.")
        sys.exit(1)
    
    # Process videos
    print(f"\n📁 Using video file: {VIDEOS_FILE}")
    process_videos_from_json()
    
    print(f"\n🎯 NEXT STEPS:")
    print(f"1. Check 'video_metadata_complete.json' for all video information")
    print(f"2. Manually edit the JSON file to add clip timestamps")
    print(f"3. Use the metadata file in your chatbot UI for timestamped clips")
    print(f"4. The vector database now contains transcripts for RAG context!")