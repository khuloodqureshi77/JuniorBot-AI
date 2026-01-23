import requests
from typing import Dict, Any, Optional, List
import re

class Model3DService:
    def __init__(self):
        self.base_url = "https://sketchfab.com/v3"
        self.search_url = f"{self.base_url}/search"
    
    def search_models(self, query: str, topic: str = "physics") -> Optional[Dict[str, Any]]:
        """Search for 3D models on Sketchfab and return the best one"""
        try:
            # Build search query
            search_query = self._build_search_query(query, topic)
            print(f"🔍 Searching Sketchfab for: '{search_query}'")
            
            # Search parameters
            params = {
                'q': search_query,
                'type': 'models',
                'count': 10,  # Get more results for better filtering
                'sort_by': 'relevance'
            }
            
            # Make request to Sketchfab API
            response = requests.get(self.search_url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                
                if results:
                    print(f"✅ Found {len(results)} models on Sketchfab")
                    # Find the best model from results
                    best_model = self._find_best_model(results, query, topic)
                    if best_model:
                        return best_model
                    else:
                        print("❌ No suitable model found after filtering")
                        return None
                else:
                    print("❌ No models found in search results")
                    return None
            else:
                print(f"❌ Sketchfab search failed: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error during search: {e}")
            return None
    
    def _build_search_query(self, query: str, topic: str) -> str:
        """Build an optimized search query for Sketchfab"""
        # Remove common stop words and punctuation
        stop_words = {'what', 'is', 'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between', 'among'}
        
        # Clean the query
        words = re.findall(r'\b\w+\b', query.lower())
        meaningful_words = [word for word in words if word not in stop_words and len(word) > 2]
        
        if topic == "physics":
            # For physics queries, prioritize physics-related keywords
            physics_keywords = ['newton', 'force', 'motion', 'gravity', 'gravitational', 'energy', 'acceleration', 'velocity', 'mass', 'friction', 'momentum', 'kinetic', 'potential', 'wave', 'sound', 'light', 'electric', 'magnetic', 'nuclear', 'atom', 'molecule', 'particle']
            
            # Find physics keywords in the query
            found_physics = [word for word in meaningful_words if word in physics_keywords]
            
            if found_physics:
                # Use the most relevant physics keyword + 'physics' for better results
                best_keyword = found_physics[0]
                return f"{best_keyword} physics"
            else:
                # Fallback to first 2-3 meaningful words
                return " ".join(meaningful_words[:3])
        else:
            # For other topics, use the most relevant words
            return " ".join(meaningful_words[:3])
    
    def _find_best_model(self, models: List[Dict[str, Any]], query: str, topic: str) -> Optional[Dict[str, Any]]:
        """Find the best model from search results based on relevance and quality"""
        if not models:
            return None
        
        scored_models = []
        
        for model in models:
            score = 0
            title = model.get('name', '').lower()
            tags = []
            raw_tags = model.get('tags', [])
            for tag in raw_tags:
                if isinstance(tag, dict):
                    tags.append(tag.get('name', '').lower())
                else:
                    tags.append(str(tag).lower())
            description = model.get('description', '').lower()
            
            # Physics-specific scoring
            if topic == "physics":
                # Boost for physics-related content
                physics_terms = ['physics', 'science', 'mechanical', 'engineering', 'force', 'motion', 'gravity', 'energy', 'acceleration', 'velocity', 'mass', 'friction', 'momentum', 'kinetic', 'potential', 'wave', 'sound', 'light', 'electric', 'magnetic', 'nuclear', 'atom', 'molecule', 'particle']
                
                for term in physics_terms:
                    if term in title:
                        score += 20
                    if term in tags:
                        score += 15
                    if term in description:
                        score += 10
                
                # Penalize non-physics models
                non_physics_terms = ['character', 'game', 'fantasy', 'anime', 'cartoon', 'furniture', 'clothing', 'food', 'vehicle', 'building', 'landscape']
                for term in non_physics_terms:
                    if term in title or term in tags:
                        score -= 10
            
            # General query matching
            query_words = query.lower().split()
            for word in query_words:
                if len(word) > 2:
                    if word in title:
                        score += 15
                    if word in tags:
                        score += 10
                    if word in description:
                        score += 5
            
            # Quality indicators
            view_count = model.get('view_count', 0)
            like_count = model.get('like_count', 0)
            
            # Boost for popular models (but not too much)
            if view_count > 1000:
                score += 5
            if like_count > 100:
                score += 5
            
            scored_models.append((model, score))
        
        # Sort by score (highest first)
        scored_models.sort(key=lambda x: x[1], reverse=True)
        
        # Return the best model if it has a positive score
        if scored_models and scored_models[0][1] > 0:
            best_model = scored_models[0][0]
            print(f"🏆 Best model: {best_model.get('name', 'Unknown')} (Score: {scored_models[0][1]})")
            return best_model
        
        print("📭 No suitable model found (all models scored <= 0)")
        return None
    
    def get_model_embed_html(self, model_uid: str) -> str:
        """Generate HTML for embedding a Sketchfab model"""
        embed_url = f"https://sketchfab.com/models/{model_uid}/embed"
        return f'<iframe title="3D Model" frameborder="0" allowfullscreen mozallowfullscreen="true" webkitallowfullscreen="true" src="{embed_url}" style="width: 100%; height: 100%;"></iframe>'
    
    def get_model_info_display(self, model: Dict[str, Any]) -> Dict[str, str]:
        """Get formatted model information for display"""
        return {
            'title': model.get('name', 'Unknown Model'),
            'author': model.get('user', {}).get('display_name', 'Unknown Author'),
            'embed_url': f"https://sketchfab.com/models/{model.get('uid')}/embed",
            'view_url': f"https://sketchfab.com/models/{model.get('uid')}"
        }
