from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import faiss
import chromadb
from typing import List, Dict, Tuple
import json
import pickle

class AdvancedJobMatcher:
    def __init__(self):
        # Multiple embedding models for ensemble
        self.models = {
            'general': SentenceTransformer('all-MiniLM-L6-v2'),
            'technical': SentenceTransformer('sentence-transformers/all-mpnet-base-v2'),
            'domain': SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
        }
        
        # Vector databases
        self.faiss_index = None
        self.chroma_client = chromadb.Client()
        self.chroma_collection = None
        
        # ML models for advanced scoring
        self.rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
        # Resume storage
        self.resumes = []
        self.resume_embeddings = {}
        
        # Learning data
        self.feedback_data = []
    
    def create_ensemble_embedding(self, text: str) -> np.ndarray:
        """Create ensemble embedding from multiple models"""
        embeddings = []
        
        for model_name, model in self.models.items():
            try:
                embedding = model.encode([text])[0]
                embeddings.append(embedding)
            except:
                # Fallback to general model
                embedding = self.models['general'].encode([text])[0]
                embeddings.append(embedding)
        
        # Concatenate embeddings
        return np.concatenate(embeddings)
    
    def setup_vector_databases(self):
        """Setup FAISS and ChromaDB for hybrid search"""
        if self.resumes:
            # FAISS setup
            sample_embedding = self.create_ensemble_embedding("sample text")
            dimension = len(sample_embedding)
            
            self.faiss_index = faiss.IndexFlatIP(dimension)
            
            # ChromaDB setup
            try:
                self.chroma_collection = self.chroma_client.create_collection(
                    name="resumes",
                    metadata={"hnsw:space": "cosine"}
                )
            except:
                self.chroma_collection = self.chroma_client.get_collection("resumes")
    
    def add_resumes(self, resumes: List[Dict]):
        """Add resumes with advanced indexing"""
        self.resumes = resumes
        
        # Create embeddings for all models
        for model_name in self.models.keys():
            self.resume_embeddings[model_name] = []
        
        ensemble_embeddings = []
        
        for i, resume in enumerate(resumes):
            text = resume['text']
            
            # Individual model embeddings
            for model_name, model in self.models.items():
                embedding = model.encode([text])[0]
                self.resume_embeddings[model_name].append(embedding)
            
            # Ensemble embedding
            ensemble_embedding = self.create_ensemble_embedding(text)
            ensemble_embeddings.append(ensemble_embedding)
        
        # Setup vector databases
        self.setup_vector_databases()
        
        # Add to FAISS
        if ensemble_embeddings:
            embeddings_array = np.array(ensemble_embeddings).astype('float32')
            self.faiss_index.add(embeddings_array)
        
        # Add to ChromaDB
        if self.chroma_collection:
            try:
                documents = [resume['text'][:1000] for resume in resumes]  # Limit text length
                metadatas = [{'email': resume.get('email', ''), 'skills': str(resume.get('skills', []))} for resume in resumes]
                ids = [f"resume_{i}" for i in range(len(resumes))]
                
                self.chroma_collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
            except Exception as e:
                print(f"ChromaDB error: {e}")
    
    def hybrid_search(self, query: str, top_k: int = 10) -> List[Tuple[Dict, float]]:
        """Hybrid search using FAISS + ChromaDB"""
        results = []
        
        # FAISS search
        if self.faiss_index:
            query_embedding = self.create_ensemble_embedding(query)
            scores, indices = self.faiss_index.search(
                query_embedding.reshape(1, -1).astype('float32'), 
                min(top_k, len(self.resumes))
            )
            
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.resumes):
                    results.append((self.resumes[idx], float(score)))
        
        # ChromaDB search (semantic)
        if self.chroma_collection:
            try:
                chroma_results = self.chroma_collection.query(
                    query_texts=[query],
                    n_results=min(top_k, len(self.resumes))
                )
                
                for i, doc_id in enumerate(chroma_results['ids'][0]):
                    resume_idx = int(doc_id.split('_')[1])
                    distance = chroma_results['distances'][0][i]
                    similarity = 1 - distance  # Convert distance to similarity
                    
                    # Combine with FAISS results
                    found = False
                    for j, (resume, score) in enumerate(results):
                        if resume == self.resumes[resume_idx]:
                            # Average the scores
                            results[j] = (resume, (score + similarity) / 2)
                            found = True
                            break
                    
                    if not found:
                        results.append((self.resumes[resume_idx], similarity))
            except Exception as e:
                print(f"ChromaDB search error: {e}")
        
        # Sort by score and return top_k
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
    
    def extract_advanced_features(self, resume: Dict, job_description: str) -> np.ndarray:
        """Extract advanced features for ML model"""
        features = []
        
        # Basic features
        features.append(len(resume.get('skills', [])))
        features.append(resume.get('experience_years', 0))
        features.append(resume.get('word_count', 0))
        features.append(resume.get('quality_score', 0))
        features.append(resume.get('readability_score', 0))
        
        # Sentiment features
        sentiment = resume.get('sentiment', {})
        features.append(sentiment.get('confidence', 0))
        features.append(sentiment.get('polarity', 0))
        features.append(sentiment.get('subjectivity', 0))
        
        # Education features
        education = resume.get('education', [])
        features.append(len(education))
        
        # Skill category diversity
        skills_cat = resume.get('skills_categorized', {})
        features.append(len(skills_cat))
        
        # Bias indicators (negative feature)
        bias_indicators = resume.get('bias_indicators', {})
        features.append(len(bias_indicators))
        
        # Text similarity features
        resume_text = resume.get('text', '')
        if resume_text and job_description:
            # Word overlap
            resume_words = set(resume_text.lower().split())
            jd_words = set(job_description.lower().split())
            overlap = len(resume_words.intersection(jd_words))
            features.append(overlap / max(len(resume_words), 1))
        else:
            features.append(0)
        
        return np.array(features)
    
    def train_ml_model(self, training_data: List[Dict]):
        """Train ML model on historical hiring data"""
        if not training_data:
            return
        
        X = []
        y = []
        
        for data in training_data:
            resume = data['resume']
            job_desc = data['job_description']
            score = data['hiring_score']  # 0-1 score
            
            features = self.extract_advanced_features(resume, job_desc)
            X.append(features)
            y.append(score)
        
        if X and y:
            X = np.array(X)
            y = np.array(y)
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train model
            self.rf_model.fit(X_scaled, y)
            self.is_trained = True
    
    def predict_hiring_probability(self, resume: Dict, job_description: str) -> float:
        """Predict hiring probability using ML model"""
        if not self.is_trained:
            return 0.5  # Default probability
        
        try:
            features = self.extract_advanced_features(resume, job_description)
            features_scaled = self.scaler.transform(features.reshape(1, -1))
            probability = self.rf_model.predict(features_scaled)[0]
            return max(0, min(1, probability))
        except:
            return 0.5
    
    def calculate_diversity_score(self, candidates: List[Dict]) -> float:
        """Calculate diversity score of candidate pool"""
        if not candidates:
            return 0.0
        
        # Skill diversity
        all_skills = set()
        for candidate in candidates:
            all_skills.update(candidate['resume'].get('skills', []))
        
        skill_diversity = len(all_skills) / max(len(candidates) * 5, 1)  # Normalize
        
        # Education diversity
        education_types = set()
        for candidate in candidates:
            for edu in candidate['resume'].get('education', []):
                education_types.add(edu.get('degree', '').lower())
        
        edu_diversity = len(education_types) / max(len(candidates), 1)
        
        return (skill_diversity + edu_diversity) / 2
    
    def rank_candidates_advanced(self, job_description: str, required_skills: List[str] = None, 
                                diversity_weight: float = 0.1) -> List[Dict]:
        """Advanced ranking with ML predictions and diversity"""
        if not self.resumes:
            return []
        
        # Get hybrid search results
        search_results = self.hybrid_search(job_description, len(self.resumes))
        
        ranked_candidates = []
        
        for resume, semantic_score in search_results:
            # Skill match score
            skill_score = 0.0
            if required_skills:
                skill_score = self.calculate_skill_match_score(resume['skills'], required_skills)
            
            # ML prediction
            ml_score = self.predict_hiring_probability(resume, job_description)
            
            # Quality score
            quality_score = resume.get('quality_score', 0.5)
            
            # Bias penalty
            bias_penalty = len(resume.get('bias_indicators', {})) * 0.05
            
            # Combined score
            combined_score = (
                0.4 * semantic_score +
                0.2 * skill_score +
                0.2 * ml_score +
                0.1 * quality_score -
                0.1 * bias_penalty
            )
            
            ranked_candidates.append({
                'resume': resume,
                'semantic_score': semantic_score,
                'skill_score': skill_score,
                'ml_score': ml_score,
                'quality_score': quality_score,
                'bias_penalty': bias_penalty,
                'combined_score': max(0, combined_score)
            })
        
        # Sort by combined score
        ranked_candidates.sort(key=lambda x: x['combined_score'], reverse=True)
        
        # Apply diversity boost
        if diversity_weight > 0:
            diversity_score = self.calculate_diversity_score(ranked_candidates[:10])
            for candidate in ranked_candidates[:10]:
                candidate['combined_score'] += diversity_weight * diversity_score
        
        return ranked_candidates
    
    def calculate_skill_match_score(self, resume_skills: List[str], required_skills: List[str]) -> float:
        """Calculate skill match score"""
        if not required_skills:
            return 0.0
        
        resume_skills_lower = [skill.lower() for skill in resume_skills]
        required_skills_lower = [skill.lower() for skill in required_skills]
        
        matches = sum(1 for skill in required_skills_lower if skill in resume_skills_lower)
        return matches / len(required_skills_lower)
    
    def add_feedback(self, resume: Dict, job_description: str, hired: bool, rating: float):
        """Add feedback for continuous learning"""
        feedback = {
            'resume': resume,
            'job_description': job_description,
            'hired': hired,
            'rating': rating,
            'hiring_score': rating if hired else 0.0
        }
        self.feedback_data.append(feedback)
        
        # Retrain if enough feedback
        if len(self.feedback_data) >= 10:
            self.train_ml_model(self.feedback_data)
    
    def save_model(self, filepath: str):
        """Save trained model"""
        if self.is_trained:
            model_data = {
                'rf_model': self.rf_model,
                'scaler': self.scaler,
                'feedback_data': self.feedback_data
            }
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
    
    def load_model(self, filepath: str):
        """Load trained model"""
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.rf_model = model_data['rf_model']
            self.scaler = model_data['scaler']
            self.feedback_data = model_data.get('feedback_data', [])
            self.is_trained = True
        except:
            pass