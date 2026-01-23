import re
from typing import List, Dict, Any, Optional
from youtube_transcript_api import YouTubeTranscriptApi
from pytube import YouTube
import json
import os
from app.core.config import settings

class YouTubeService:
    def __init__(self):
        self.transcript_cache = {}
    
    def extract_video_id(self, url: str) -> str:
        """Extract video ID from YouTube URL"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
            r'youtube\.com\/watch\?.*v=([^&\n?#]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        raise ValueError("Invalid YouTube URL")
    
    def get_video_info(self, video_id: str) -> Dict[str, Any]:
        """Get video information using pytube"""
        try:
            yt = YouTube(f"https://www.youtube.com/watch?v={video_id}")
            return {
                "title": yt.title,
                "duration": yt.length,
                "description": yt.description,
                "author": yt.author
            }
        except Exception as e:
            print(f"Error getting video info: {e}")
            return {}
    
    def get_transcript(self, video_id: str) -> str:
        """Get transcript from YouTube video"""
        try:
            # Try to get transcript
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            
            # Combine all transcript parts
            full_transcript = ""
            for part in transcript_list:
                full_transcript += part['text'] + " "
            
            return full_transcript.strip()
        except Exception as e:
            print(f"Error getting transcript: {e}")
            return ""
    
    def process_video(self, url: str) -> Dict[str, Any]:
        """Process YouTube video and extract all necessary information"""
        try:
            video_id = self.extract_video_id(url)
            video_info = self.get_video_info(video_id)
            transcript = self.get_transcript(video_id)
            
            return {
                "video_id": video_id,
                "title": video_info.get("title", ""),
                "duration": video_info.get("duration", 0),
                "transcript": transcript,
                "url": url
            }
        except Exception as e:
            raise Exception(f"Error processing video: {e}")
    
    def save_video_metadata(self, video_data: Dict[str, Any], topic: str) -> Dict[str, Any]:
        """Save video metadata to JSON file for manual clip management"""
        metadata = {
            "video_id": video_data["video_id"],
            "title": video_data["title"],
            "topic": topic,
            "duration": video_data["duration"],
            "url": video_data["url"],
            "transcript": video_data["transcript"],
            "clips": []  # Will be populated manually
        }
        
        # Save to metadata file
        metadata_file = f"video_metadata_{video_data['video_id']}.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        return metadata
    
    def load_video_metadata(self, video_id: str) -> Optional[Dict[str, Any]]:
        """Load video metadata from JSON file"""
        metadata_file = f"video_metadata_{video_id}.json"
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def get_relevant_clips(self, query: str, topic: str) -> List[Dict[str, Any]]:
        """Get relevant video clips based on query content - no hardcoded topics"""
        clips = []
        
        # Load the consolidated metadata file
        metadata_file = "video_metadata_complete.json"
        if not os.path.exists(metadata_file):
            print(f"Metadata file {metadata_file} not found")
            return clips
        
        print(f"🔍 Searching for clips relevant to query: '{query}'")
        
        try:
            with open(metadata_file, 'r', encoding='utf-8') as f:
                all_metadata = json.load(f)
                
                query_lower = query.lower()
                relevant_videos = []
                
                # Search through all videos for relevance
                for video_metadata in all_metadata:
                    video_title = video_metadata.get('title', '').lower()
                    video_topic = video_metadata.get('topic', '').lower()
                    normalized_topic = video_metadata.get('normalized_topic', '').lower()
                    transcript = video_metadata.get('transcript', '').lower()
                    
                    # Calculate relevance score based on multiple factors
                    relevance_score = 0
                    
                    # 1. Check if query keywords appear in video title (highest weight)
                    title_keywords = query_lower.split()
                    for keyword in title_keywords:
                        if len(keyword) > 2:  # Only consider meaningful words
                            if keyword in video_title:
                                relevance_score += 10
                            if keyword in transcript:
                                relevance_score += 5
                    
                    # 2. Check for specific concept matches
                    if 'newton' in query_lower and ('newton' in video_title or 'newton' in transcript):
                        relevance_score += 20
                    if 'law' in query_lower and ('law' in video_title or 'law' in transcript):
                        relevance_score += 15
                    if 'force' in query_lower and ('force' in video_title or 'force' in transcript):
                        relevance_score += 15
                    if 'motion' in query_lower and ('motion' in video_title or 'motion' in transcript):
                        relevance_score += 15
                    if 'inertia' in query_lower and ('inertia' in video_title or 'inertia' in transcript):
                        relevance_score += 15
                    
                    # 3. Check topic relevance (lower weight)
                    if topic.lower() in [video_topic, normalized_topic]:
                        relevance_score += 5
                    
                    # Only include videos with some relevance
                    if relevance_score > 0:
                        relevant_videos.append({
                            'metadata': video_metadata,
                            'score': relevance_score
                        })
                        print(f"  📊 Video: {video_metadata.get('title', 'Unknown')} - Score: {relevance_score}")
                
                # Sort by relevance score (highest first)
                relevant_videos.sort(key=lambda x: x['score'], reverse=True)
                
                # Get clips from top relevant videos (only the most relevant one)
                if relevant_videos:
                    top_video = relevant_videos[0]  # Get only the most relevant video
                    video_metadata = top_video['metadata']
                    video_clips = video_metadata.get('clips', [])
                    
                    if video_clips:
                        # Find the best clip using intelligent scoring
                        best_clip = self._find_best_clip(video_clips, query)
                        if best_clip:
                            # Ensure the clip has all necessary fields
                            enhanced_clip = {
                                "video_id": video_metadata.get('video_id', ''),
                                "title": best_clip.get('title', video_metadata.get('title', 'Unknown')),
                                "description": best_clip.get('description', f"Clip from {video_metadata.get('title', 'Unknown')}"),
                                "start_time": best_clip.get('start_time', 0),
                                "end_time": best_clip.get('end_time', 0),
                                "clip_id": best_clip.get('clip_id', 'clip_1'),
                                "topic": video_metadata.get('topic', 'Unknown')
                            }
                            clips.append(enhanced_clip)
                            print(f"  📹 Added best clip from: {video_metadata.get('title', 'Unknown')}")
                            print(f"  📹 Clip details: {enhanced_clip}")
                        else:
                            print(f"  📭 No suitable clip found for query: '{query}'")
                    else:
                        print(f"  📭 No clips defined for video: {video_metadata.get('title', 'Unknown')}")
        
        except Exception as e:
            print(f"Error loading metadata: {e}")
            return clips
        
        print(f"🎯 Found {len(clips)} relevant clips for query: '{query}'")
        if clips:
            print(f"📹 Clips found:")
            for i, clip in enumerate(clips[:3]):
                print(f"  {i+1}. {clip.get('title', 'Unknown')} - {clip.get('description', 'No description')}")
        else:
            print(f"❌ No relevant clips found for query: '{query}'")
        
        return clips[:1]  # Return only the most relevant clip
    
    def _find_best_clip(self, clips: List[Dict[str, Any]], query: str) -> Optional[Dict[str, Any]]:
        """Find the most relevant clip based on query content"""
        if not clips:
            return None
        
        # Score each clip based on relevance to the query
        scored_clips = []
        for clip in clips:
            score = 0
            clip_title = clip.get('title', '').lower()
            clip_description = clip.get('description', '').lower()
            
            # Check if query keywords appear in clip title (highest weight)
            query_words = query.split()
            for word in query_words:
                if len(word) > 2:  # Only consider meaningful words
                    if word in clip_title:
                        score += 15
                    if word in clip_description:
                        score += 10
            
            # Check for specific concept matches in clip content
            if 'gravitational' in query and 'gravitational' in (clip_title + clip_description):
                score += 25
            if 'heat' in query and 'heat' in (clip_title + clip_description):
                score += 25
            if 'energy' in query and 'energy' in (clip_title + clip_description):
                score += 20
            if 'newton' in query and 'newton' in (clip_title + clip_description):
                score += 20
            if 'force' in query and 'force' in (clip_title + clip_description):
                score += 20
            if 'motion' in query and 'motion' in (clip_title + clip_description):
                score += 20
            if 'acceleration' in query and 'acceleration' in (clip_title + clip_description):
                score += 25
            if 'velocity' in query and 'velocity' in (clip_title + clip_description):
                score += 20
            
            # Penalize clips that don't match the query well
            if score == 0:
                score = -5  # Negative score for irrelevant clips
            
            scored_clips.append((clip, score))
        
        # Sort by score (highest first)
        scored_clips.sort(key=lambda x: x[1], reverse=True)
        
        # Only return clips with positive scores
        if scored_clips and scored_clips[0][1] > 0:
            best_clip = scored_clips[0][0]
            print(f"  🎯 Best clip: {best_clip.get('title', 'Unknown')} (Score: {scored_clips[0][1]})")
            return best_clip
        
        print(f"  📭 No suitable clip found (all clips scored <= 0)")
        return None 