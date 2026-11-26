import PyPDF2
import docx
import re
import spacy
from textblob import TextBlob
from transformers import pipeline
from typing import Dict, List, Tuple
import numpy as np

class AdvancedResumeParser:
    def __init__(self):
        # Load NLP models
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None
        
        # AI models for advanced analysis
        self.sentiment_analyzer = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment-latest")
        self.ner_pipeline = pipeline("ner", model="dbmdz/bert-large-cased-finetuned-conll03-english", aggregation_strategy="simple")
        
        # Enhanced skill categories
        self.skill_categories = {
            'programming': ['python', 'java', 'javascript', 'c++', 'c#', 'go', 'rust', 'kotlin', 'swift'],
            'web_dev': ['react', 'angular', 'vue.js', 'node.js', 'django', 'flask', 'spring', 'express'],
            'data_science': ['machine learning', 'deep learning', 'nlp', 'tensorflow', 'pytorch', 'pandas', 'numpy'],
            'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ansible'],
            'databases': ['sql', 'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch'],
            'tools': ['git', 'jenkins', 'jira', 'confluence', 'slack', 'figma', 'photoshop']
        }
        
        # Bias detection keywords
        self.bias_indicators = {
            'age': ['young', 'old', 'recent graduate', 'experienced professional', 'senior'],
            'gender': ['he', 'she', 'his', 'her', 'male', 'female'],
            'education': ['ivy league', 'top university', 'prestigious', 'elite'],
            'location': ['local', 'remote', 'relocate', 'visa', 'citizen']
        }
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        text = ""
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text()
        return text
    
    def extract_text_from_docx(self, file_path: str) -> str:
        doc = docx.Document(file_path)
        return '\n'.join([paragraph.text for paragraph in doc.paragraphs])
    
    def extract_text(self, file_path: str) -> str:
        if file_path.endswith('.pdf'):
            return self.extract_text_from_pdf(file_path)
        elif file_path.endswith('.docx'):
            return self.extract_text_from_docx(file_path)
        return ""
    
    def extract_entities_ai(self, text: str) -> Dict:
        """Extract entities using AI NER"""
        entities = {'persons': [], 'organizations': [], 'locations': []}
        
        try:
            ner_results = self.ner_pipeline(text[:512])  # Limit text length
            for entity in ner_results:
                if entity['entity_group'] == 'PER':
                    entities['persons'].append(entity['word'])
                elif entity['entity_group'] == 'ORG':
                    entities['organizations'].append(entity['word'])
                elif entity['entity_group'] == 'LOC':
                    entities['locations'].append(entity['word'])
        except:
            pass
        
        return entities
    
    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze resume sentiment and tone"""
        try:
            # Use first 512 characters for sentiment analysis
            result = self.sentiment_analyzer(text[:512])
            sentiment = result[0]['label'].lower()
            confidence = result[0]['score']
            
            # TextBlob for additional analysis
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            return {
                'sentiment': sentiment,
                'confidence': confidence,
                'polarity': polarity,
                'subjectivity': subjectivity,
                'tone': 'positive' if polarity > 0.1 else 'negative' if polarity < -0.1 else 'neutral'
            }
        except:
            return {'sentiment': 'neutral', 'confidence': 0.5, 'polarity': 0, 'subjectivity': 0, 'tone': 'neutral'}
    
    def detect_bias_indicators(self, text: str) -> Dict:
        """Detect potential bias indicators in resume text"""
        text_lower = text.lower()
        detected_bias = {}
        
        for bias_type, keywords in self.bias_indicators.items():
            found_keywords = [kw for kw in keywords if kw in text_lower]
            if found_keywords:
                detected_bias[bias_type] = found_keywords
        
        return detected_bias
    
    def extract_skills_advanced(self, text: str) -> Dict:
        """Extract skills by category with confidence scores"""
        text_lower = text.lower()
        categorized_skills = {}
        
        for category, skills in self.skill_categories.items():
            found_skills = []
            for skill in skills:
                if skill.lower() in text_lower:
                    # Calculate confidence based on context
                    skill_count = text_lower.count(skill.lower())
                    confidence = min(skill_count * 0.2 + 0.6, 1.0)
                    found_skills.append({'skill': skill, 'confidence': confidence})
            
            if found_skills:
                categorized_skills[category] = found_skills
        
        return categorized_skills
    
    def extract_education_advanced(self, text: str) -> List[Dict]:
        """Extract education with degree levels and institutions"""
        education = []
        
        # Degree patterns
        degree_patterns = [
            r'(bachelor|b\.?s\.?|b\.?a\.?|undergraduate)',
            r'(master|m\.?s\.?|m\.?a\.?|mba|graduate)',
            r'(phd|ph\.?d\.?|doctorate|doctoral)'
        ]
        
        # Institution patterns
        institution_pattern = r'(university|college|institute|school)\s+of\s+[\w\s]+'
        
        for pattern in degree_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                degree_text = match.group()
                # Look for nearby institution
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                context = text[start:end]
                
                institution_match = re.search(institution_pattern, context, re.IGNORECASE)
                institution = institution_match.group() if institution_match else "Unknown"
                
                education.append({
                    'degree': degree_text,
                    'institution': institution,
                    'context': context.strip()
                })
        
        return education
    
    def calculate_resume_quality_score(self, resume_data: Dict) -> float:
        """Calculate overall resume quality score"""
        score = 0.0
        
        # Contact info completeness (20%)
        if resume_data.get('email'): score += 0.1
        if resume_data.get('phone'): score += 0.1
        
        # Skills diversity (30%)
        skill_categories = len(resume_data.get('skills_categorized', {}))
        score += min(skill_categories * 0.05, 0.3)
        
        # Education (20%)
        education_count = len(resume_data.get('education', []))
        score += min(education_count * 0.1, 0.2)
        
        # Experience (20%)
        exp_years = resume_data.get('experience_years', 0)
        score += min(exp_years * 0.02, 0.2)
        
        # Sentiment/Tone (10%)
        sentiment_data = resume_data.get('sentiment', {})
        if sentiment_data.get('tone') == 'positive':
            score += 0.1
        elif sentiment_data.get('tone') == 'neutral':
            score += 0.05
        
        return min(score, 1.0)
    
    def parse_resume_advanced(self, file_path: str) -> Dict:
        """Advanced resume parsing with AI features"""
        text = self.extract_text(file_path)
        
        # Basic extraction
        email = self.extract_email(text)
        phone = self.extract_phone(text)
        
        # Advanced AI-powered extraction
        entities = self.extract_entities_ai(text)
        sentiment = self.analyze_sentiment(text)
        bias_indicators = self.detect_bias_indicators(text)
        skills_categorized = self.extract_skills_advanced(text)
        education = self.extract_education_advanced(text)
        
        # Flatten skills for backward compatibility
        all_skills = []
        for category, skills in skills_categorized.items():
            all_skills.extend([s['skill'] for s in skills])
        
        resume_data = {
            'file_path': file_path,
            'text': text,
            'email': email,
            'phone': phone,
            'skills': all_skills,
            'skills_categorized': skills_categorized,
            'entities': entities,
            'sentiment': sentiment,
            'bias_indicators': bias_indicators,
            'education': education,
            'experience_years': self.extract_experience_years(text),
            'word_count': len(text.split()),
            'readability_score': self.calculate_readability(text)
        }
        
        # Calculate quality score
        resume_data['quality_score'] = self.calculate_resume_quality_score(resume_data)
        
        return resume_data
    
    def extract_email(self, text: str) -> str:
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return emails[0] if emails else ""
    
    def extract_phone(self, text: str) -> str:
        phone_pattern = r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        phones = re.findall(phone_pattern, text)
        return phones[0] if phones else ""
    
    def extract_experience_years(self, text: str) -> int:
        year_pattern = r'\b(19|20)\d{2}\b'
        years = re.findall(year_pattern, text)
        return len(set(years)) if years else 0
    
    def calculate_readability(self, text: str) -> float:
        """Simple readability score based on sentence and word length"""
        sentences = text.split('.')
        words = text.split()
        
        if not sentences or not words:
            return 0.0
        
        avg_sentence_length = len(words) / len(sentences)
        avg_word_length = sum(len(word) for word in words) / len(words)
        
        # Simple readability formula (lower is better)
        readability = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_word_length / 100)
        return max(0, min(100, readability)) / 100