from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple
import faiss

class JobMatcher:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.resume_embeddings = None
        self.resumes = []
        self.index = None
    
    def add_resumes(self, resumes: List[Dict]):
        self.resumes = resumes
        resume_texts = [resume['text'] for resume in resumes]
        self.resume_embeddings = self.model.encode(resume_texts)
        
        # Create FAISS index for fast similarity search
        dimension = self.resume_embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(self.resume_embeddings.astype('float32'))
    
    def match_job_description(self, job_description: str, top_k: int = 10) -> List[Tuple[Dict, float]]:
        if not self.resumes:
            return []
        
        jd_embedding = self.model.encode([job_description])
        
        # Search using FAISS
        scores, indices = self.index.search(jd_embedding.astype('float32'), min(top_k, len(self.resumes)))
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            results.append((self.resumes[idx], float(score)))
        
        return results
    
    def calculate_skill_match_score(self, resume_skills: List[str], required_skills: List[str]) -> float:
        if not required_skills:
            return 0.0
        
        resume_skills_lower = [skill.lower() for skill in resume_skills]
        required_skills_lower = [skill.lower() for skill in required_skills]
        
        matches = sum(1 for skill in required_skills_lower if skill in resume_skills_lower)
        return matches / len(required_skills_lower)
    
    def rank_candidates(self, job_description: str, required_skills: List[str] = None) -> List[Dict]:
        if not self.resumes:
            return []
        
        # Get semantic similarity scores
        semantic_matches = self.match_job_description(job_description, len(self.resumes))
        
        ranked_candidates = []
        for resume, semantic_score in semantic_matches:
            skill_score = 0.0
            if required_skills:
                skill_score = self.calculate_skill_match_score(resume['skills'], required_skills)
            
            # Combined score (70% semantic, 30% skill match)
            combined_score = 0.7 * semantic_score + 0.3 * skill_score
            
            ranked_candidates.append({
                'resume': resume,
                'semantic_score': semantic_score,
                'skill_score': skill_score,
                'combined_score': combined_score
            })
        
        return sorted(ranked_candidates, key=lambda x: x['combined_score'], reverse=True)