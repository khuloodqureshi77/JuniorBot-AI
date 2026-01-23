import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import os
from app.core.config import settings
import json

class VectorService:
    def __init__(self):
        try:
            self.client = chromadb.PersistentClient(
                path=settings.chroma_persist_directory
            )
            
            self.collection = self.client.get_or_create_collection(
                name="stem_transcripts",
                metadata={"hnsw:space": "cosine"}
            )
            
        except Exception as e:
            print(f"Error initializing VectorService: {e}")
            raise
    
    def add_transcript(self, video_id: str, transcript: str, topic: str, title: str):
        """Add transcript to vector database"""
        if not transcript or not transcript.strip():
            # Nothing to index
            return
        # Split transcript into chunks (simple approach)
        chunks = self._split_text(transcript, chunk_size=1000, overlap=200)

        if not chunks:
            return
        
        documents = []
        metadatas = []
        ids = []
        
        for i, chunk in enumerate(chunks):
            doc_id = f"{video_id}_chunk_{i}"
            documents.append(chunk)
            
            metadatas.append({
                "video_id": video_id,
                "topic": topic,
                "title": title,
                "chunk_index": i
            })
            ids.append(doc_id)
        
        # Add to collection (guard against empty lists)
        if documents and metadatas and ids:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
    
    def search_similar(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for similar content in the vector database using semantic similarity"""
        try:
            count = self.collection.count()
            if count == 0:
                print(f"🔍 Vector database is empty (0 documents)")
                return []
            
            print(f"🔍 Searching for '{query}' in {count} documents using semantic similarity")
            
            # Use semantic search to find the most relevant content
            results = self.collection.query(
                query_texts=[query],
                n_results=min(n_results, count),  # Don't ask for more results than available
                include=['documents', 'metadatas', 'distances']
            )
            
            # Format results
            formatted_results = []
            if results and 'documents' in results and results['documents']:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'content': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i] if 'metadatas' in results and results['metadatas'] else {},
                        'distance': results['distances'][0][i] if 'distances' in results and results['distances'] else None
                    })
                
                print(f"  📊 Found {len(formatted_results)} semantically relevant results")
                # Log similarity scores for debugging
                if formatted_results:
                    for i, result in enumerate(formatted_results[:3]):
                        distance = result.get('distance', 'unknown')
                        title = result['metadata'].get('title', 'Unknown')
                        print(f"  📋 Result {i+1}: {title} (similarity: {distance})")
            
            return formatted_results
            
        except Exception as e:
            print(f"Error in search_similar: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_context_for_query(self, query: str, topic: str = None) -> str:
        """Get relevant context for a query based on semantic similarity"""
        try:
            # Always search for semantically similar content regardless of topic
            # The vector database will return the most relevant chunks based on content similarity
            results = self.search_similar(query, n_results=5)
            
            if not results:
                print(f"🔍 No search results found for query: '{query}'")
                return ""
            
            context = ""
            print(f"🎯 Vector context: Found {len(results)} relevant chunks based on semantic similarity")
            
            # Take the top 3 most relevant chunks (they're already ranked by similarity)
            for i, result in enumerate(results[:3]):
                content = result['content']
                metadata = result['metadata']
                distance = result.get('distance', 'unknown')
                
                # Add content with metadata info for context
                context += f"[From: {metadata.get('title', 'Unknown')} - {metadata.get('topic', 'Unknown topic')}]\n{content}\n\n"
                
                print(f"  📹 Chunk {i+1}: {metadata.get('title', 'Unknown')} (similarity: {distance})")
            
            final_context = context.strip()
            return final_context
            
        except Exception as e:
            print(f"Error in vector service: {e}")
            import traceback
            traceback.print_exc()
            return ""
    


    def _split_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
        
        return chunks
    
    def delete_video_transcripts(self, video_id: str):
        """Delete all chunks for a specific video"""
        # Get all documents for this video
        results = self.collection.get(
            where={"video_id": video_id}
        )
        
        if results['ids']:
            self.collection.delete(ids=results['ids'])
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection"""
        try:
            count = self.collection.count()
            
            if count > 0:
                # Get a sample document to see the structure
                sample = self.collection.get(limit=1)
                if sample and sample['documents']:
                    return {
                        "count": count,
                        "sample_length": len(sample['documents'][0]),
                        "sample_metadata": sample['metadatas'][0] if 'metadatas' in sample else {}
                    }
            
            return {"count": count}
            
        except Exception as e:
            print(f"Error getting collection stats: {e}")
            return {"error": str(e)}
    
    def check_database_health(self) -> bool:
        """Check if the vector database is healthy and has data"""
        try:
            count = self.collection.count()
            return count > 0
        except Exception as e:
            print(f"Vector database health check failed: {e}")
            return False 