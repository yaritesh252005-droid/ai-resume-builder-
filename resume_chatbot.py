from typing import List, Dict
import re

class ResumeChatbot:
    def __init__(self, resumes: List[Dict]):
        self.resumes = resumes
    
    def search_by_skills(self, skills: List[str]) -> List[Dict]:
        """Find candidates with specific skills"""
        matching_resumes = []
        skills_lower = [skill.lower() for skill in skills]
        
        for resume in self.resumes:
            resume_skills_lower = [skill.lower() for skill in resume['skills']]
            if any(skill in resume_skills_lower for skill in skills_lower):
                matching_resumes.append(resume)
        
        return matching_resumes
    
    def search_by_experience(self, min_years: int) -> List[Dict]:
        """Find candidates with minimum experience"""
        return [resume for resume in self.resumes if resume['experience_years'] >= min_years]
    
    def search_by_keyword(self, keyword: str) -> List[Dict]:
        """Search resumes by keyword in text"""
        keyword_lower = keyword.lower()
        matching_resumes = []
        
        for resume in self.resumes:
            if keyword_lower in resume['text'].lower():
                matching_resumes.append(resume)
        
        return matching_resumes
    
    def process_query(self, query: str) -> str:
        """Process natural language queries about resumes"""
        query_lower = query.lower()
        
        # Extract skills from query
        skill_patterns = [
            r'python', r'java', r'javascript', r'react', r'node\.?js', r'sql',
            r'machine learning', r'ml', r'deep learning', r'nlp', r'tensorflow',
            r'pytorch', r'aws', r'docker', r'kubernetes'
        ]
        
        found_skills = []
        for pattern in skill_patterns:
            if re.search(pattern, query_lower):
                found_skills.append(pattern.replace(r'\.?', '.').replace(r'\\', ''))
        
        # Extract experience requirements
        exp_match = re.search(r'(\d+)\s*(?:years?|yrs?)', query_lower)
        min_experience = int(exp_match.group(1)) if exp_match else 0
        
        # Process different query types
        if found_skills:
            results = self.search_by_skills(found_skills)
            if results:
                response = f"Found {len(results)} candidates with skills: {', '.join(found_skills)}\n\n"
                for i, resume in enumerate(results[:5], 1):
                    response += f"{i}. Email: {resume['email']}, Skills: {', '.join(resume['skills'][:5])}\n"
                return response
            else:
                return f"No candidates found with skills: {', '.join(found_skills)}"
        
        elif min_experience > 0:
            results = self.search_by_experience(min_experience)
            if results:
                response = f"Found {len(results)} candidates with {min_experience}+ years experience:\n\n"
                for i, resume in enumerate(results[:5], 1):
                    response += f"{i}. Email: {resume['email']}, Experience: {resume['experience_years']} years\n"
                return response
            else:
                return f"No candidates found with {min_experience}+ years experience"
        
        elif any(word in query_lower for word in ['how many', 'count', 'total']):
            return f"Total resumes in database: {len(self.resumes)}"
        
        else:
            # General keyword search
            keywords = query_lower.split()
            all_results = []
            for keyword in keywords:
                if len(keyword) > 3:  # Skip short words
                    results = self.search_by_keyword(keyword)
                    all_results.extend(results)
            
            # Remove duplicates
            unique_results = list({resume['email']: resume for resume in all_results}.values())
            
            if unique_results:
                response = f"Found {len(unique_results)} candidates matching your query:\n\n"
                for i, resume in enumerate(unique_results[:5], 1):
                    response += f"{i}. Email: {resume['email']}, Skills: {', '.join(resume['skills'][:3])}\n"
                return response
            else:
                return "No candidates found matching your query. Try asking about specific skills or experience."