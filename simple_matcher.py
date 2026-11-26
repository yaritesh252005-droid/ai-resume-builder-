from typing import List, Dict, Tuple
import re

class SimpleJobMatcher:
    def __init__(self):
        self.resumes = []
    
    def add_resumes(self, resumes: List[Dict]):
        self.resumes = resumes
    
    def calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Simple text similarity based on common words"""
        words1 = set(re.findall(r'\w+', text1.lower()))
        words2 = set(re.findall(r'\w+', text2.lower()))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def calculate_skill_match_score(self, resume_skills: List[str], required_skills: List[str]) -> float:
        if not required_skills:
            return 0.0
        
        resume_skills_lower = [skill.lower() for skill in resume_skills]
        required_skills_lower = [skill.lower() for skill in required_skills]
        
        matches = 0
        for req_skill in required_skills_lower:
            for resume_skill in resume_skills_lower:
                if req_skill in resume_skill or resume_skill in req_skill:
                    matches += 1
                    break
        
        return matches / len(required_skills_lower)
    
    def rank_candidates(self, job_description: str, required_skills: List[str] = None) -> List[Dict]:
        if not self.resumes:
            return []
        
        ranked_candidates = []
        
        for resume in self.resumes:
            if 'error' in resume:
                continue
            
            # Text similarity score
            text_similarity = self.calculate_text_similarity(
                resume.get('text', ''), job_description
            )
            
            # Skill match score
            skill_score = 0.0
            if required_skills:
                skill_score = self.calculate_skill_match_score(
                    resume.get('skills', []), required_skills
                )
            
            # Experience bonus
            exp_bonus = min(resume.get('experience_years', 0) * 0.05, 0.2)
            
            # Quality bonus
            quality_bonus = resume.get('quality_score', 0) * 0.1
            
            # Combined score
            combined_score = (
                0.4 * text_similarity +
                0.3 * skill_score +
                0.2 * exp_bonus +
                0.1 * quality_bonus
            )
            
            ranked_candidates.append({
                'resume': resume,
                'combined_score': combined_score,
                'text_similarity': text_similarity,
                'skill_score': skill_score,
                'experience_bonus': exp_bonus,
                'quality_bonus': quality_bonus
            })
        
        # Sort by combined score
        ranked_candidates.sort(key=lambda x: x['combined_score'], reverse=True)
        return ranked_candidates