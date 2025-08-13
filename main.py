from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

app = FastAPI(title="AI Module Recommender", version="1.0.0")

# Data models
class RecommendationRequest(BaseModel):
    user_id: str
    top: int = 5 
class RecommendationItem(BaseModel):
    moduleId: str
    title: str
    score: float
    why: List[str]

class RecommendationResponse(BaseModel):
    
    items: List[RecommendationItem]
 
# Global variables for data and vectorizer
modules_data = []
users_data = []
tfidf_matrix = None
tfidf_vectorizer = None

def load_data():
    """Load modules and users data from JSON files"""
    global modules_data, users_data
    
    try:
        with open("data/modules.json", "r", encoding="utf-8") as f:
            modules_data = json.load(f)
        
        with open("data/users.json", "r", encoding="utf-8") as f:
            users_data = json.load(f)
            
        print(f"Loaded {len(modules_data)} modules and {len(users_data)} users")
    except FileNotFoundError as e:
        print(f"Error loading data: {e}")
        raise

def prepare_tfidf():
    """Prepare TF-IDF vectors for modules"""
    global tfidf_matrix, tfidf_vectorizer
    
    # Combine title and description for each module
    module_texts = []
    for module in modules_data:
        text = f"{module['title']} {module['desc']}"
        module_texts.append(text)
    
    # Create TF-IDF vectors
    tfidf_vectorizer = TfidfVectorizer(
        stop_words='english',
        max_features=1000,
        ngram_range=(1, 2)
    )
    tfidf_matrix = tfidf_vectorizer.fit_transform(module_texts)
    print(f"TF-IDF matrix shape: {tfidf_matrix.shape}")

def get_user_skills_text(user_id: str) -> str:
    """Get user skills as text for vectorization"""
    user = next((u for u in users_data if u['user_id'] == user_id), None)
    if not user:
        raise ValueError(f"User {user_id} not found")
    
    # Combine skills and interests
    skills_text = " ".join(user['skills'])
    interests_text = " ".join(user['interests'])
    return f"{skills_text} {interests_text}"

def calculate_similarity(user_skills_text: str) -> List[float]:
    """Calculate cosine similarity between user skills and modules"""
    # Transform user skills to TF-IDF vector
    user_vector = tfidf_vectorizer.transform([user_skills_text])
    
    # Calculate cosine similarity
    similarities = cosine_similarity(user_vector, tfidf_matrix).flatten()
    return similarities

def generate_explanations(module, user_skills: List[str], similarity_score: float, user_id: str) -> List[str]:
    """Generate explanations for why a module was recommended"""
    explanations = []
    
    # Check for skill overlap
    skill_overlap = set(module['skills']) & set(user_skills)
    if len(skill_overlap) > 0:
        explanations.append(f"Skill overlap: {', '.join(list(skill_overlap)[:2])}")
    
    # Check for content match based on score
    if similarity_score > 0.7:
        explanations.append("High content relevance")
    elif similarity_score > 0.5:
        explanations.append("Good content match")
    else:
        explanations.append("Moderate relevance")
    
    # Check for category interest
    user_interests = next((u['interests'] for u in users_data if u['user_id'] == user_id), [])
    if module['category'] in user_interests:
        explanations.append(f"Matches your interest in {module['category']}")
    
    return explanations[:2]  # Return max 2 explanations

@app.on_event("startup")
async def startup_event():
    """Initialize data and TF-IDF on startup"""
    load_data()
    prepare_tfidf()

@app.get("/")
async def root():
    return {"message": "AI Module Recommender Service", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "modules_count": len(modules_data), "users_count": len(users_data)}

@app.post("/reco", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """Get personalized module recommendations for a user"""
    try:
        # Validate user exists
        user = next((u for u in users_data if u['user_id'] == request.user_id), None)
        if not user:
            raise HTTPException(status_code=404, detail=f"User {request.user_id} not found")
        
        # Validate top parameter
        if request.top <= 0 or request.top > len(modules_data):
            request.top = min(5, len(modules_data))
        
        # Get user skills text and calculate similarities
        user_skills_text = get_user_skills_text(request.user_id)
        similarities = calculate_similarity(user_skills_text)
        
        # Create module-score pairs and sort by similarity
        module_scores = []
        for i, module in enumerate(modules_data):
            score = float(similarities[i])
            module_scores.append((module, score))
        
        # Sort by score (descending) and get top N
        module_scores.sort(key=lambda x: x[1], reverse=True)
        top_modules = module_scores[:request.top]
        
        # Generate recommendations with explanations
        recommendations = []
        for module, score in top_modules:
            explanations = generate_explanations(module, user['skills'], score, request.user_id)
            
            recommendation = RecommendationItem(
                moduleId=module['id'],
                title=module['title'],
                score=round(score, 4),
                why=explanations
            )
            recommendations.append(recommendation)
        
        return RecommendationResponse(items=recommendations)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Error in recommendations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/modules")
async def get_modules():
    """Get all available modules (for debugging)"""
    return {"modules": modules_data}

@app.get("/users")
async def get_users():
    """Get all users (for debugging)"""
    return {"users": users_data}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
