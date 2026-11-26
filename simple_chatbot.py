from typing import List, Dict
import re

class SimpleChatbot:
    def __init__(self, resumes: List[Dict]):
        self.resumes = [r for r in resumes if 'error' not in r]
    
    def search_by_skills(self, skills: List[str]) -> List[Dict]:
        matching_resumes = []
        skills_lower = [skill.lower() for skill in skills]
        
        for resume in self.resumes:
            resume_skills_lower = [skill.lower() for skill in resume.get('skills', [])]
            if any(skill in resume_skills_lower for skill in skills_lower):
                matching_resumes.append(resume)
        
        return matching_resumes
    
    def search_by_experience(self, min_years: int) -> List[Dict]:
        return [resume for resume in self.resumes 
                if resume.get('experience_years', 0) >= min_years]
    
    def search_by_keyword(self, keyword: str) -> List[Dict]:
        keyword_lower = keyword.lower()
        matching_resumes = []
        
        for resume in self.resumes:
            if keyword_lower in resume.get('text', '').lower():
                matching_resumes.append(resume)
        
        return matching_resumes
    
    def get_analytics(self) -> Dict:
        if not self.resumes:
            return {}
        
        total_resumes = len(self.resumes)
        avg_quality = sum(r.get('quality_score', 0) for r in self.resumes) / total_resumes
        avg_experience = sum(r.get('experience_years', 0) for r in self.resumes) / total_resumes
        
        # Skills analysis
        all_skills = []
        for resume in self.resumes:
            all_skills.extend(resume.get('skills', []))
        
        skill_counts = {}
        for skill in all_skills:
            skill_counts[skill] = skill_counts.get(skill, 0) + 1
        
        top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_resumes': total_resumes,
            'avg_quality': round(avg_quality, 2),
            'avg_experience': round(avg_experience, 1),
            'top_skills': top_skills
        }
    
    def process_query(self, query: str) -> str:
        query_lower = query.lower()
        
        # Extract skills from query
        skill_keywords = ['python', 'java', 'javascript', 'react', 'node.js', 'sql', 
                         'machine learning', 'ml', 'ai', 'aws', 'docker']
        
        found_skills = []
        for skill in skill_keywords:
            if skill in query_lower:
                found_skills.append(skill)
        
        # Extract experience
        exp_match = re.search(r'(\d+)\s*(?:years?|yrs?)', query_lower)
        min_experience = int(exp_match.group(1)) if exp_match else 0
        
        # Process different query types
        if found_skills:
            results = self.search_by_skills(found_skills)
            if results:
                response = f"🎯 Found {len(results)} candidates with skills: {', '.join(found_skills)}\n\n"
                for i, resume in enumerate(results[:3], 1):
                    response += f"{i}. {resume.get('email', 'Unknown')} - Skills: {', '.join(resume.get('skills', [])[:3])}\n"
                return response
            else:
                return f"❌ No candidates found with skills: {', '.join(found_skills)}"
        
        elif min_experience > 0:
            results = self.search_by_experience(min_experience)
            if results:
                response = f"📈 Found {len(results)} candidates with {min_experience}+ years experience:\n\n"
                for i, resume in enumerate(results[:3], 1):
                    response += f"{i}. {resume.get('email', 'Unknown')} - {resume.get('experience_years', 0)} years\n"
                return response
            else:
                return f"❌ No candidates found with {min_experience}+ years experience"
        
        elif any(word in query_lower for word in ['analytics', 'stats', 'summary']):
            analytics = self.get_analytics()
            response = f"📊 **Database Analytics:**\n\n"
            response += f"• Total resumes: {analytics.get('total_resumes', 0)}\n"
            response += f"• Average quality: {analytics.get('avg_quality', 0)}\n"
            response += f"• Average experience: {analytics.get('avg_experience', 0)} years\n\n"
            
            if analytics.get('top_skills'):
                response += "🔥 **Top Skills:**\n"
                for skill, count in analytics['top_skills']:
                    response += f"• {skill}: {count} candidates\n"
            
            return response
        
        else:
            # General keyword search
            keywords = [word for word in query_lower.split() if len(word) > 3]
            all_results = []
            
            for keyword in keywords:
                results = self.search_by_keyword(keyword)
                all_results.extend(results)
            
            # Remove duplicates
            unique_results = list({resume['email']: resume for resume in all_results}.values())
            
            if unique_results:
                response = f"🔍 Found {len(unique_results)} candidates matching your query:\n\n"
                for i, resume in enumerate(unique_results[:3], 1):
                    response += f"{i}. {resume.get('email', 'Unknown')} - {', '.join(resume.get('skills', [])[:3])}\n"
                return response
            else:
                return "❌ No candidates found. Try asking about specific skills or experience levels."