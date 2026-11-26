import re
import os
from typing import Dict, List

class SimpleResumeParser:
    def __init__(self):
        self.skills_keywords = [
            'python', 'java', 'javascript', 'react', 'node.js', 'sql', 'mongodb',
            'machine learning', 'ml', 'ai', 'deep learning', 'tensorflow', 'pytorch',
            'aws', 'azure', 'docker', 'kubernetes', 'git', 'html', 'css', 'angular'
        ]
    
    def extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from TXT files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
    
    def extract_email(self, text: str) -> str:
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else ""
    
    def extract_phone(self, text: str) -> str:
        phone_pattern = r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        phones = re.findall(phone_pattern, text)
        return phones[0] if phones else ""
    
    def extract_skills(self, text: str) -> List[str]:
        text_lower = text.lower()
        found_skills = []
        for skill in self.skills_keywords:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        return found_skills
    
    def extract_experience_years(self, text: str) -> int:
        # Look for experience patterns
        exp_patterns = [
            r'(\d+)\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp)',
            r'experience\s*(?:of\s*)?(\d+)\s*(?:years?|yrs?)',
            r'(\d+)\+\s*(?:years?|yrs?)'
        ]
        
        for pattern in exp_patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                return int(matches[0])
        
        return 0
    
    def calculate_quality_score(self, resume_data: Dict) -> float:
        score = 0.0
        
        # Contact info (30%)
        if resume_data.get('email'): score += 0.15
        if resume_data.get('phone'): score += 0.15
        
        # Skills (40%)
        skills_count = len(resume_data.get('skills', []))
        score += min(skills_count * 0.05, 0.4)
        
        # Experience (20%)
        exp_years = resume_data.get('experience_years', 0)
        score += min(exp_years * 0.02, 0.2)
        
        # Content length (10%)
        word_count = len(resume_data.get('text', '').split())
        if word_count > 100:
            score += 0.1
        
        return min(score, 1.0)
    
    def parse_resume(self, file_path: str) -> Dict:
        """Parse resume from TXT file"""
        if not file_path.endswith('.txt'):
            return {'error': 'Only TXT files supported'}
        
        try:
            text = self.extract_text_from_txt(file_path)
            
            resume_data = {
                'file_path': file_path,
                'filename': os.path.basename(file_path),
                'text': text,
                'email': self.extract_email(text),
                'phone': self.extract_phone(text),
                'skills': self.extract_skills(text),
                'experience_years': self.extract_experience_years(text),
                'word_count': len(text.split())
            }
            
            resume_data['quality_score'] = self.calculate_quality_score(resume_data)
            return resume_data
            
        except Exception as e:
            return {'error': f'Error parsing file: {str(e)}'}