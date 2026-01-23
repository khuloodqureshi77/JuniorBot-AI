from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import VideoMetadata, VideoClip
from app.schemas import VideoMetadataCreate, VideoMetadataResponse, VideoClipCreate, VideoClipResponse
from app.services.auth_service import AuthService
from app.services.youtube_service import YouTubeService
from app.services.vector_service import VectorService
from typing import List
import json

router = APIRouter()
auth_service = AuthService()
youtube_service = YouTubeService()
vector_service = VectorService()
security = HTTPBearer()

@router.post("/process", response_model=VideoMetadataResponse)
def process_youtube_video(
    url: str,
    topic: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Process a YouTube video and extract transcript"""
    try:
        # Process the video
        video_data = youtube_service.process_video(url)
        
        # Save metadata to JSON file for manual clip management
        metadata = youtube_service.save_video_metadata(video_data, topic)
        
        # Add transcript to vector database
        vector_service.add_transcript(
            video_id=video_data["video_id"],
            transcript=video_data["transcript"],
            topic=topic,
            title=video_data["title"]
        )
        
        # Save to database
        db_video = VideoMetadata(
            video_id=video_data["video_id"],
            title=video_data["title"],
            topic=topic,
            duration=video_data["duration"],
            transcript=video_data["transcript"],
            clips=metadata["clips"]
        )
        db.add(db_video)
        db.commit()
        db.refresh(db_video)
        
        return db_video
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing video: {str(e)}"
        )

@router.post("/clips", response_model=VideoClipResponse)
def add_video_clip(
    clip: VideoClipCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Add a video clip to the database"""
    # Check if video exists
    video = db.query(VideoMetadata).filter(
        VideoMetadata.video_id == clip.video_id
    ).first()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    # Create clip
    db_clip = VideoClip(
        video_id=clip.video_id,
        start_time=clip.start_time,
        end_time=clip.end_time,
        topic=clip.topic,
        description=clip.description
    )
    db.add(db_clip)
    db.commit()
    db.refresh(db_clip)
    
    return db_clip

@router.get("/metadata", response_model=List[VideoMetadataResponse])
def get_video_metadata(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    topic: str = None
):
    """Get video metadata, optionally filtered by topic"""
    query = db.query(VideoMetadata)
    
    if topic:
        query = query.filter(VideoMetadata.topic == topic)
    
    videos = query.all()
    return videos

@router.get("/clips", response_model=List[VideoClipResponse])
def get_video_clips(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    topic: str = None,
    video_id: str = None
):
    """Get video clips, optionally filtered by topic or video_id"""
    query = db.query(VideoClip)
    
    if topic:
        query = query.filter(VideoClip.topic == topic)
    
    if video_id:
        query = query.filter(VideoClip.video_id == video_id)
    
    clips = query.all()
    return clips

@router.post("/upload-metadata")
def upload_metadata_file(
    file: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Upload a metadata JSON file for video clips"""
    try:
        # Read the uploaded file
        content = file.file.read()
        metadata = json.loads(content.decode('utf-8'))
        
        # Validate metadata structure
        if not isinstance(metadata, dict) or "video_id" not in metadata:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid metadata format"
            )
        
        # Check if video exists
        video = db.query(VideoMetadata).filter(
            VideoMetadata.video_id == metadata["video_id"]
        ).first()
        
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found in database"
            )
        
        # Update video metadata with clips
        video.clips = metadata.get("clips", [])
        db.commit()
        
        return {"message": "Metadata uploaded successfully", "video_id": metadata["video_id"]}
        
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON format"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing file: {str(e)}"
        )

@router.delete("/{video_id}")
def delete_video(
    video_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Delete a video and its associated data"""
    # Delete from database
    video = db.query(VideoMetadata).filter(VideoMetadata.video_id == video_id).first()
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )
    
    # Delete clips
    db.query(VideoClip).filter(VideoClip.video_id == video_id).delete()
    
    # Delete video metadata
    db.delete(video)
    
    # Delete from vector database
    vector_service.delete_video_transcripts(video_id)
    
    db.commit()
    
    return {"message": "Video deleted successfully"}

@router.get("/stats")
def get_video_stats(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """Get statistics about videos and clips"""
    # Database stats
    total_videos = db.query(VideoMetadata).count()
    total_clips = db.query(VideoClip).count()
    
    # Vector database stats
    vector_stats = vector_service.get_collection_stats()
    
    return {
        "total_videos": total_videos,
        "total_clips": total_clips,
        "vector_database": vector_stats
    } 