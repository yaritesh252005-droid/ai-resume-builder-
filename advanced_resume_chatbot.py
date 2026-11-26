from typing import List, Dict, Optional
import re
import json
from textblob import TextBlob
import openai
from transformers import pipeline

class AdvancedResumeChatbot:
    def __init__(self, resumes: List[Dict], openai_api_key: Optional[str] = None):
        self.resumes = resumes
        self.openai_api_key = openai_api_key
        
        # Initialize AI models
        self.qa_pipeline = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")
        self.classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
        
        # Query categories for intelligent routing
        self.query_categories = [
            "skill_search", "experience_search", "education_search", 
            "location_search", "analytics", "comparison", "recommendation"
        ]
        
        # Advanced query patterns
        self.advanced_patterns = {
            'comparison': [r'compare', r'versus', r'vs', r'difference between'],
            'ranking': [r'best', r'top', r'rank', r'order by', r'sort by'],
            'analytics': [r'how many', r'count', r'statistics', r'average', r'total'],
            'recommendation': [r'recommend', r'suggest', r'should I hire', r'best fit'],
            'complex_skills': [r'and', r'or', r'with', r'plus', r'also'],
            'experience_level': [r'senior', r'junior', r'entry level', r'experienced', r'years']
        }
        
        # Context memory for conversation
        self.conversation_history = []
    
    def classify_query_intent(self, query: str) -> str:
        """Classify query intent using AI"""
        try:
            result = self.classifier(query, self.query_categories)
            return result['labels'][0]
        except:
            return "skill_search"  # Default
    
    def extract_entities_from_query(self, query: str) -> Dict:
        """Extract entities from user query"""
        entities = {
            'skills': [],
            'experience_years': None,
            'education_level': None,
            'location': None,
            'comparison_type': None
        }
        
        query_lower = query.lower()
        
        # Extract skills
        skill_keywords = [
            'python', 'java', 'javascript', 'react', 'node.js', 'sql', 'mongodb',
            'machine learning', 'ml', 'ai', 'deep learning', 'nlp', 'tensorflow',
            'pytorch', 'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'git'
        ]
        
        for skill in skill_keywords:
            if skill in query_lower:
                entities['skills'].append(skill)
        
        # Extract experience
        exp_match = re.search(r'(\d+)\s*(?:years?|yrs?)', query_lower)
        if exp_match:
            entities['experience_years'] = int(exp_match.group(1))
        
        # Extract education level
        education_keywords = ['bachelor', 'master', 'phd', 'doctorate', 'mba']
        for edu in education_keywords:
            if edu in query_lower:
                entities['education_level'] = edu
                break
        
        return entities
    
    def search_by_complex_criteria(self, entities: Dict, query: str) -> List[Dict]:
        """Advanced search with complex criteria"""
        matching_resumes = []
        
        for resume in self.resumes:
            match_score = 0
            
            # Skill matching with AND/OR logic
            if entities['skills']:
                resume_skills_lower = [s.lower() for s in resume.get('skills', [])]
                
                if 'and' in query.lower() or 'with' in query.lower():
                    # AND logic - all skills must be present
                    if all(skill.lower() in resume_skills_lower for skill in entities['skills']):
                        match_score += 3
                else:
                    # OR logic - any skill matches
                    skill_matches = sum(1 for skill in entities['skills'] 
                                      if skill.lower() in resume_skills_lower)
                    match_score += skill_matches
            
            # Experience matching
            if entities['experience_years']:
                resume_exp = resume.get('experience_years', 0)
                if resume_exp >= entities['experience_years']:
                    match_score += 2
            
            # Education matching
            if entities['education_level']:
                education = resume.get('education', [])
                for edu in education:
                    if entities['education_level'].lower() in edu.get('degree', '').lower():
                        match_score += 1
                        break
            
            # Quality score bonus
            quality_score = resume.get('quality_score', 0)
            match_score += quality_score
            
            if match_score > 0:
                matching_resumes.append({
                    'resume': resume,
                    'match_score': match_score
                })
        
        # Sort by match score
        matching_resumes.sort(key=lambda x: x['match_score'], reverse=True)
        return [item['resume'] for item in matching_resumes]
    
    def generate_analytics_response(self, query: str) -> str:
        """Generate analytics and statistics"""
        query_lower = query.lower()
        
        if 'total' in query_lower or 'how many' in query_lower:
            return f"📊 **Database Statistics:**\n\n• Total resumes: {len(self.resumes)}\n• Average skills per resume: {sum(len(r.get('skills', [])) for r in self.resumes) / len(self.resumes):.1f}\n• Average experience: {sum(r.get('experience_years', 0) for r in self.resumes) / len(self.resumes):.1f} years"
        
        elif 'skill' in query_lower and ('most' in query_lower or 'popular' in query_lower):
            # Most popular skills
            skill_counts = {}
            for resume in self.resumes:
                for skill in resume.get('skills', []):
                    skill_counts[skill] = skill_counts.get(skill, 0) + 1
            
            top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            
            response = "🔥 **Most Popular Skills:**\n\n"
            for i, (skill, count) in enumerate(top_skills, 1):
                percentage = (count / len(self.resumes)) * 100
                response += f"{i}. {skill}: {count} candidates ({percentage:.1f}%)\n"
            
            return response
        
        elif 'experience' in query_lower and 'distribution' in query_lower:
            # Experience distribution
            exp_ranges = {'0-2 years': 0, '3-5 years': 0, '6-10 years': 0, '10+ years': 0}
            
            for resume in self.resumes:
                exp = resume.get('experience_years', 0)
                if exp <= 2:
                    exp_ranges['0-2 years'] += 1
                elif exp <= 5:
                    exp_ranges['3-5 years'] += 1
                elif exp <= 10:
                    exp_ranges['6-10 years'] += 1
                else:
                    exp_ranges['10+ years'] += 1
            
            response = "📈 **Experience Distribution:**\n\n"
            for range_name, count in exp_ranges.items():
                percentage = (count / len(self.resumes)) * 100
                response += f"• {range_name}: {count} candidates ({percentage:.1f}%)\n"
            
            return response
        
        return "I can provide analytics on skills, experience distribution, or general statistics. Try asking 'What are the most popular skills?' or 'Show experience distribution'."
    
    def compare_candidates(self, query: str) -> str:
        """Compare candidates based on query"""
        # Extract emails or identifiers from query
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, query)
        
        if len(emails) >= 2:
            candidates = []
            for email in emails[:2]:  # Compare first two
                for resume in self.resumes:
                    if resume.get('email') == email:
                        candidates.append(resume)
                        break
            
            if len(candidates) == 2:
                response = f"🔍 **Candidate Comparison:**\n\n"
                
                for i, candidate in enumerate(candidates, 1):
                    response += f"**Candidate {i} ({candidate.get('email', 'Unknown')}):**\n"
                    response += f"• Skills: {', '.join(candidate.get('skills', [])[:5])}\n"
                    response += f"• Experience: {candidate.get('experience_years', 0)} years\n"
                    response += f"• Quality Score: {candidate.get('quality_score', 0):.2f}\n"
                    response += f"• Education: {len(candidate.get('education', []))} degrees\n\n"
                
                # Recommendation
                if candidates[0].get('quality_score', 0) > candidates[1].get('quality_score', 0):
                    response += f"💡 **Recommendation:** Candidate 1 has a higher overall quality score."
                else:
                    response += f"💡 **Recommendation:** Candidate 2 has a higher overall quality score."
                
                return response
        
        return "To compare candidates, please provide their email addresses in your query. Example: 'Compare john@email.com and jane@email.com'"
    
    def generate_llm_response(self, query: str, context: str) -> str:
        """Generate response using OpenAI LLM"""
        if not self.openai_api_key:
            return None
        
        try:
            openai.api_key = self.openai_api_key
            
            prompt = f"""
            You are an AI recruiter assistant. Based on the resume database context below, answer the user's question.
            
            Context: {context[:2000]}  # Limit context length
            
            User Question: {query}
            
            Provide a helpful, specific answer based on the resume data. Be concise and actionable.
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except:
            return None
    
    def process_advanced_query(self, query: str) -> str:
        """Process advanced queries with AI routing"""
        # Add to conversation history
        self.conversation_history.append(query)
        
        # Classify query intent
        intent = self.classify_query_intent(query)
        
        # Extract entities
        entities = self.extract_entities_from_query(query)
        
        # Route to appropriate handler
        if intent == "analytics":
            return self.generate_analytics_response(query)
        
        elif intent == "comparison":
            return self.compare_candidates(query)
        
        elif intent == "recommendation":
            # Find best candidates and recommend
            if entities['skills'] or entities['experience_years']:
                results = self.search_by_complex_criteria(entities, query)
                if results:
                    top_candidate = results[0]
                    return f"💼 **Recommendation:** I suggest {top_candidate.get('email', 'this candidate')} based on their skills: {', '.join(top_candidate.get('skills', [])[:5])} and {top_candidate.get('experience_years', 0)} years of experience."
                else:
                    return "No candidates match your criteria for recommendation."
        
        else:
            # Default skill/experience search
            results = self.search_by_complex_criteria(entities, query)
            
            if results:
                response = f"🎯 **Found {len(results)} matching candidates:**\n\n"
                
                for i, resume in enumerate(results[:5], 1):
                    response += f"**{i}. {resume.get('email', 'Unknown')}**\n"
                    response += f"• Skills: {', '.join(resume.get('skills', [])[:4])}\n"
                    response += f"• Experience: {resume.get('experience_years', 0)} years\n"
                    response += f"• Quality Score: {resume.get('quality_score', 0):.2f}\n\n"
                
                if len(results) > 5:
                    response += f"... and {len(results) - 5} more candidates.\n"
                
                return response
            else:
                # Try LLM fallback
                context = json.dumps([{
                    'email': r.get('email', ''),
                    'skills': r.get('skills', [])[:5],
                    'experience': r.get('experience_years', 0)
                } for r in self.resumes[:10]])
                
                llm_response = self.generate_llm_response(query, context)
                if llm_response:
                    return llm_response
                
                return "❌ No candidates found matching your criteria. Try different skills or lower experience requirements."
    
    def get_query_suggestions(self) -> List[str]:
        """Get intelligent query suggestions"""
        suggestions = [
            "Find Python developers with 5+ years experience",
            "Compare john@email.com and jane@email.com",
            "What are the most popular skills in our database?",
            "Show me React and Node.js developers",
            "Recommend the best candidate for a senior ML role",
            "How many candidates have AWS experience?",
            "Show experience distribution across all candidates"
        ]
        return suggestions