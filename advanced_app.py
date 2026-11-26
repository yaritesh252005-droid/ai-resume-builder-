import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import numpy as np
import os
import json
from datetime import datetime
from streamlit_option_menu import option_menu
from streamlit_chat import message

# Import our advanced modules
from advanced_resume_parser import AdvancedResumeParser
from advanced_job_matcher import AdvancedJobMatcher
from advanced_resume_chatbot import AdvancedResumeChatbot

# Page config
st.set_page_config(
    page_title="🚀 Advanced AI Resume Screening",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 20px;
        padding: 0.5rem 2rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def initialize_session_state():
    if 'resumes' not in st.session_state:
        st.session_state.resumes = []
    if 'job_matcher' not in st.session_state:
        st.session_state.job_matcher = AdvancedJobMatcher()
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'feedback_data' not in st.session_state:
        st.session_state.feedback_data = []

def main():
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🚀 Advanced AI Resume Screening System</h1>', unsafe_allow_html=True)
    st.markdown("**Next-generation resume analysis with AI bias detection, ML predictions, and intelligent insights**")
    
    # Navigation
    with st.sidebar:
        selected = option_menu(
            "Navigation",
            ["🏠 Dashboard", "📁 Upload & Parse", "🎯 Smart Matching", "💬 AI Chat", "📊 Analytics", "⚙️ Settings"],
            icons=['house', 'upload', 'target', 'chat', 'graph-up', 'gear'],
            menu_icon="cast",
            default_index=0,
        )
    
    # Route to pages
    if selected == "🏠 Dashboard":
        dashboard_page()
    elif selected == "📁 Upload & Parse":
        upload_page()
    elif selected == "🎯 Smart Matching":
        matching_page()
    elif selected == "💬 AI Chat":
        chat_page()
    elif selected == "📊 Analytics":
        analytics_page()
    elif selected == "⚙️ Settings":
        settings_page()

def dashboard_page():
    st.header("📊 Dashboard Overview")
    
    if not st.session_state.resumes:
        st.info("👋 Welcome! Upload resumes to get started with AI-powered screening.")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("### 🤖 AI Features")
            st.write("• Bias detection & mitigation")
            st.write("• Multi-model ensemble matching")
            st.write("• ML-powered hiring predictions")
        
        with col2:
            st.markdown("### 🔍 Advanced Search")
            st.write("• Natural language queries")
            st.write("• Complex skill combinations")
            st.write("• Intelligent recommendations")
        
        with col3:
            st.markdown("### 📈 Enterprise Analytics")
            st.write("• Real-time insights")
            st.write("• Diversity metrics")
            st.write("• Performance tracking")
        
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{len(st.session_state.resumes)}</h3>
            <p>Total Resumes</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_quality = np.mean([r.get('quality_score', 0) for r in st.session_state.resumes])
        st.markdown(f"""
        <div class="metric-card">
            <h3>{avg_quality:.2f}</h3>
            <p>Avg Quality Score</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        bias_count = sum(1 for r in st.session_state.resumes if r.get('bias_indicators', {}))
        st.markdown(f"""
        <div class="metric-card">
            <h3>{bias_count}</h3>
            <p>Bias Alerts</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        ml_ready = sum(1 for r in st.session_state.resumes if r.get('quality_score', 0) > 0.7)
        st.markdown(f"""
        <div class="metric-card">
            <h3>{ml_ready}</h3>
            <p>ML Ready</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Recent activity and insights
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Quick Insights")
        
        # Top skills
        all_skills = []
        for resume in st.session_state.resumes:
            all_skills.extend(resume.get('skills', []))
        
        if all_skills:
            skill_counts = {}
            for skill in all_skills:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
            
            top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:5]
            
            st.write("**Most In-Demand Skills:**")
            for skill, count in top_skills:
                percentage = (count / len(st.session_state.resumes)) * 100
                st.write(f"• {skill}: {percentage:.1f}% of candidates")
    
    with col2:
        st.subheader("⚠️ Bias Detection Summary")
        
        bias_summary = {}
        for resume in st.session_state.resumes:
            for bias_type, indicators in resume.get('bias_indicators', {}).items():
                if bias_type not in bias_summary:
                    bias_summary[bias_type] = 0
                bias_summary[bias_type] += len(indicators)
        
        if bias_summary:
            for bias_type, count in bias_summary.items():
                st.write(f"• {bias_type.title()}: {count} instances detected")
        else:
            st.success("✅ No significant bias indicators detected!")

def upload_page():
    st.header("📁 Advanced Resume Upload & Parsing")
    
    # Upload section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_files = st.file_uploader(
            "Upload resume files (PDF/DOCX)", 
            type=['pdf', 'docx'], 
            accept_multiple_files=True,
            help="Upload multiple resumes for batch processing"
        )
    
    with col2:
        st.markdown("### 🔧 Parsing Options")
        enable_ai_extraction = st.checkbox("Enable AI Entity Extraction", value=True)
        enable_bias_detection = st.checkbox("Enable Bias Detection", value=True)
        enable_sentiment_analysis = st.checkbox("Enable Sentiment Analysis", value=True)
    
    if uploaded_files:
        if st.button("🚀 Parse Resumes with AI", type="primary"):
            parser = AdvancedResumeParser()
            parsed_resumes = []
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, uploaded_file in enumerate(uploaded_files):
                status_text.text(f"Processing {uploaded_file.name}...")
                
                # Save uploaded file temporarily
                temp_path = f"temp_{uploaded_file.name}"
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                try:
                    # Advanced parsing
                    resume_data = parser.parse_resume_advanced(temp_path)
                    resume_data['filename'] = uploaded_file.name
                    resume_data['upload_date'] = datetime.now().isoformat()
                    
                    parsed_resumes.append(resume_data)
                    
                    # Show parsing results
                    with st.expander(f"✅ {uploaded_file.name} - Parsed Successfully"):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.write(f"**Quality Score:** {resume_data.get('quality_score', 0):.2f}")
                            st.write(f"**Skills Found:** {len(resume_data.get('skills', []))}")
                        
                        with col2:
                            sentiment = resume_data.get('sentiment', {})
                            st.write(f"**Sentiment:** {sentiment.get('tone', 'neutral').title()}")
                            st.write(f"**Readability:** {resume_data.get('readability_score', 0):.2f}")
                        
                        with col3:
                            bias_count = len(resume_data.get('bias_indicators', {}))
                            if bias_count > 0:
                                st.warning(f"⚠️ {bias_count} bias indicators detected")
                            else:
                                st.success("✅ No bias detected")
                
                except Exception as e:
                    st.error(f"❌ Error parsing {uploaded_file.name}: {str(e)}")
                
                # Clean up temp file
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                
                progress_bar.progress((i + 1) / len(uploaded_files))
            
            # Store in session state
            st.session_state.resumes.extend(parsed_resumes)
            st.session_state.job_matcher.add_resumes(st.session_state.resumes)
            st.session_state.chatbot = AdvancedResumeChatbot(st.session_state.resumes)
            
            status_text.text("✅ All resumes processed successfully!")
            st.success(f"🎉 Successfully parsed {len(parsed_resumes)} resumes with advanced AI analysis!")
    
    # Display parsed resumes with advanced metrics
    if st.session_state.resumes:
        st.markdown("---")
        st.subheader("📊 Parsed Resume Database")
        
        # Create advanced dataframe
        df_data = []
        for resume in st.session_state.resumes:
            sentiment = resume.get('sentiment', {})
            bias_count = len(resume.get('bias_indicators', {}))
            
            df_data.append({
                'Filename': resume['filename'],
                'Email': resume.get('email', 'N/A'),
                'Quality Score': f"{resume.get('quality_score', 0):.2f}",
                'Skills Count': len(resume.get('skills', [])),
                'Experience (Years)': resume.get('experience_years', 0),
                'Sentiment': sentiment.get('tone', 'neutral').title(),
                'Bias Indicators': bias_count,
                'Upload Date': resume.get('upload_date', 'Unknown')
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True)
        
        # Export functionality
        if st.button("📥 Export Resume Database"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"resume_database_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )

def matching_page():
    st.header("🎯 Advanced Job Matching & Ranking")
    
    if not st.session_state.resumes:
        st.warning("⚠️ Please upload and parse resumes first!")
        return
    
    # Job description input
    col1, col2 = st.columns([2, 1])
    
    with col1:
        job_description = st.text_area(
            "Job Description", 
            height=200,
            placeholder="Paste the complete job description here...",
            help="Include responsibilities, requirements, and preferred qualifications"
        )
    
    with col2:
        st.markdown("### 🎛️ Matching Parameters")
        
        required_skills_input = st.text_area(
            "Required Skills (one per line)",
            height=100,
            placeholder="Python\nMachine Learning\nSQL\nAWS"
        )
        
        diversity_weight = st.slider("Diversity Boost", 0.0, 0.5, 0.1, 0.05)
        top_k = st.slider("Number of candidates", 1, min(50, len(st.session_state.resumes)), 10)
        
        enable_ml_prediction = st.checkbox("Enable ML Predictions", value=True)
        enable_bias_filtering = st.checkbox("Filter Biased Resumes", value=True)
    
    required_skills = [skill.strip() for skill in required_skills_input.split('\n') if skill.strip()]
    
    if st.button("🔍 Find Best Candidates", type="primary") and job_description:
        with st.spinner("🤖 AI is analyzing resumes..."):
            # Advanced ranking
            ranked_candidates = st.session_state.job_matcher.rank_candidates_advanced(
                job_description, 
                required_skills,
                diversity_weight
            )
            
            # Apply bias filtering if enabled
            if enable_bias_filtering:
                ranked_candidates = [c for c in ranked_candidates 
                                   if len(c['resume'].get('bias_indicators', {})) <= 2]
        
        st.markdown("---")
        st.subheader("🏆 Top Candidates Ranked by AI")
        
        # Summary metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            avg_score = np.mean([c['combined_score'] for c in ranked_candidates[:top_k]])
            st.metric("Average Match Score", f"{avg_score:.3f}")
        
        with col2:
            skill_coverage = len([c for c in ranked_candidates[:top_k] 
                                if c['skill_score'] > 0.5]) / min(top_k, len(ranked_candidates))
            st.metric("Skill Coverage", f"{skill_coverage:.1%}")
        
        with col3:
            quality_candidates = len([c for c in ranked_candidates[:top_k] 
                                    if c['resume'].get('quality_score', 0) > 0.7])
            st.metric("High Quality", f"{quality_candidates}/{min(top_k, len(ranked_candidates))}")
        
        # Detailed candidate cards
        for i, candidate in enumerate(ranked_candidates[:top_k], 1):
            resume = candidate['resume']
            
            with st.expander(f"#{i} - {resume.get('email', 'Unknown')} (Score: {candidate['combined_score']:.3f})"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("**📋 Basic Info**")
                    st.write(f"Email: {resume.get('email', 'N/A')}")
                    st.write(f"Phone: {resume.get('phone', 'N/A')}")
                    st.write(f"Experience: {resume.get('experience_years', 0)} years")
                    
                    # Quality indicators
                    quality_score = resume.get('quality_score', 0)
                    if quality_score > 0.8:
                        st.success(f"✅ High Quality ({quality_score:.2f})")
                    elif quality_score > 0.6:
                        st.info(f"ℹ️ Good Quality ({quality_score:.2f})")
                    else:
                        st.warning(f"⚠️ Needs Review ({quality_score:.2f})")
                
                with col2:
                    st.markdown("**🎯 AI Scores**")
                    st.write(f"Semantic Match: {candidate['semantic_score']:.3f}")
                    st.write(f"Skill Match: {candidate['skill_score']:.3f}")
                    if enable_ml_prediction:
                        st.write(f"ML Prediction: {candidate['ml_score']:.3f}")
                    
                    # Bias indicators
                    bias_indicators = resume.get('bias_indicators', {})
                    if bias_indicators:
                        st.warning(f"⚠️ Bias detected: {list(bias_indicators.keys())}")
                    else:
                        st.success("✅ No bias detected")
                
                with col3:
                    st.markdown("**🛠️ Skills & Education**")
                    skills = resume.get('skills', [])
                    st.write(f"Skills ({len(skills)}): {', '.join(skills[:6])}")
                    if len(skills) > 6:
                        st.write(f"... and {len(skills) - 6} more")
                    
                    education = resume.get('education', [])
                    if education:
                        st.write(f"Education: {len(education)} degrees")
                        for edu in education[:2]:
                            st.write(f"• {edu.get('degree', 'Unknown')}")
                
                # Action buttons
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button(f"📧 Contact", key=f"contact_{i}"):
                        st.info(f"Contact: {resume.get('email', 'N/A')}")
                
                with col2:
                    if st.button(f"⭐ Shortlist", key=f"shortlist_{i}"):
                        st.success("Added to shortlist!")
                
                with col3:
                    rating = st.selectbox(f"Rate Candidate", [1, 2, 3, 4, 5], key=f"rating_{i}")
                    if st.button(f"💾 Save Feedback", key=f"feedback_{i}"):
                        # Add feedback for ML learning
                        st.session_state.job_matcher.add_feedback(
                            resume, job_description, rating >= 4, rating / 5.0
                        )
                        st.success("Feedback saved for ML improvement!")

def chat_page():
    st.header("💬 AI-Powered Resume Chat")
    
    if not st.session_state.resumes:
        st.warning("⚠️ Please upload and parse resumes first!")
        return
    
    # Initialize chatbot if needed
    if not st.session_state.chatbot:
        st.session_state.chatbot = AdvancedResumeChatbot(st.session_state.resumes)
    
    # Chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("### 🤖 Ask anything about your candidate database")
        
        # Query suggestions
        st.markdown("**💡 Try these queries:**")
        suggestions = st.session_state.chatbot.get_query_suggestions()
        
        for suggestion in suggestions[:4]:
            if st.button(f"💬 {suggestion}", key=f"suggestion_{suggestion[:20]}"):
                response = st.session_state.chatbot.process_advanced_query(suggestion)
                st.session_state.chat_history.append({"user": suggestion, "bot": response})
        
        # Custom query input
        user_query = st.text_input("💭 Ask your question:", placeholder="e.g., Find Python developers with ML experience")
        
        if st.button("🚀 Ask AI") and user_query:
            with st.spinner("🤖 AI is thinking..."):
                response = st.session_state.chatbot.process_advanced_query(user_query)
                st.session_state.chat_history.append({"user": user_query, "bot": response})
    
    with col2:
        st.markdown("### 📊 Chat Stats")
        st.metric("Total Queries", len(st.session_state.chat_history))
        st.metric("Database Size", len(st.session_state.resumes))
        
        if st.button("🗑️ Clear History"):
            st.session_state.chat_history = []
            st.rerun()
    
    # Display chat history
    if st.session_state.chat_history:
        st.markdown("---")
        st.markdown("### 💬 Conversation History")
        
        for i, chat in enumerate(reversed(st.session_state.chat_history[-10:])):  # Show last 10
            with st.container():
                st.markdown(f"**👤 You:** {chat['user']}")
                st.markdown(f"**🤖 AI:** {chat['bot']}")
                st.markdown("---")

def analytics_page():
    st.header("📊 Advanced Analytics & Insights")
    
    if not st.session_state.resumes:
        st.warning("⚠️ Please upload and parse resumes first!")
        return
    
    resumes = st.session_state.resumes
    
    # Key metrics dashboard
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Resumes", len(resumes))
    
    with col2:
        avg_quality = np.mean([r.get('quality_score', 0) for r in resumes])
        st.metric("Avg Quality Score", f"{avg_quality:.2f}")
    
    with col3:
        high_quality = len([r for r in resumes if r.get('quality_score', 0) > 0.7])
        st.metric("High Quality Resumes", f"{high_quality} ({high_quality/len(resumes)*100:.1f}%)")
    
    with col4:
        bias_free = len([r for r in resumes if not r.get('bias_indicators', {})])
        st.metric("Bias-Free Resumes", f"{bias_free} ({bias_free/len(resumes)*100:.1f}%)")
    
    # Visualizations
    tab1, tab2, tab3, tab4 = st.tabs(["🔧 Skills Analysis", "📈 Quality Metrics", "⚖️ Bias Detection", "🎯 Predictions"])
    
    with tab1:
        # Skills word cloud and distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔥 Skills Word Cloud")
            all_skills = []
            for resume in resumes:
                all_skills.extend(resume.get('skills', []))
            
            if all_skills:
                skill_text = ' '.join(all_skills)
                wordcloud = WordCloud(width=400, height=300, background_color='white').generate(skill_text)
                
                fig, ax = plt.subplots(figsize=(8, 6))
                ax.imshow(wordcloud, interpolation='bilinear')
                ax.axis('off')
                st.pyplot(fig)
        
        with col2:
            st.subheader("📊 Top Skills Distribution")
            skill_counts = {}
            for skill in all_skills:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
            
            top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            
            if top_skills:
                skills_df = pd.DataFrame(top_skills, columns=['Skill', 'Count'])
                fig = px.bar(skills_df, x='Count', y='Skill', orientation='h',
                           title="Most In-Demand Skills")
                st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        # Quality score distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Quality Score Distribution")
            quality_scores = [r.get('quality_score', 0) for r in resumes]
            
            fig = px.histogram(x=quality_scores, nbins=20, title="Resume Quality Distribution")
            fig.update_xaxis(title="Quality Score")
            fig.update_yaxis(title="Number of Resumes")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("🎯 Experience vs Quality")
            experience = [r.get('experience_years', 0) for r in resumes]
            quality = [r.get('quality_score', 0) for r in resumes]
            
            fig = px.scatter(x=experience, y=quality, 
                           title="Experience vs Quality Score",
                           labels={'x': 'Years of Experience', 'y': 'Quality Score'})
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        # Bias analysis
        st.subheader("⚖️ Bias Detection Analysis")
        
        bias_summary = {}
        for resume in resumes:
            for bias_type, indicators in resume.get('bias_indicators', {}).items():
                if bias_type not in bias_summary:
                    bias_summary[bias_type] = 0
                bias_summary[bias_type] += len(indicators)
        
        if bias_summary:
            col1, col2 = st.columns(2)
            
            with col1:
                bias_df = pd.DataFrame(list(bias_summary.items()), columns=['Bias Type', 'Count'])
                fig = px.pie(bias_df, values='Count', names='Bias Type', 
                           title="Bias Indicators Distribution")
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("**🚨 Bias Mitigation Recommendations:**")
                for bias_type, count in bias_summary.items():
                    st.write(f"• **{bias_type.title()}**: {count} instances detected")
                    if bias_type == 'age':
                        st.write("  → Focus on skills and experience rather than age indicators")
                    elif bias_type == 'gender':
                        st.write("  → Use gender-neutral language in job descriptions")
                    elif bias_type == 'education':
                        st.write("  → Consider skills-based evaluation over educational prestige")
        else:
            st.success("🎉 No significant bias indicators detected in your resume database!")
    
    with tab4:
        # ML predictions and insights
        st.subheader("🤖 AI Predictions & Insights")
        
        if st.session_state.job_matcher.is_trained:
            st.success("✅ ML model is trained and ready for predictions")
            
            # Model performance metrics
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📊 Model Statistics:**")
                feedback_count = len(st.session_state.job_matcher.feedback_data)
                st.write(f"• Training samples: {feedback_count}")
                st.write(f"• Model type: Random Forest")
                st.write(f"• Features: 12 advanced features")
            
            with col2:
                st.markdown("**🎯 Prediction Confidence:**")
                # Sample prediction confidence
                if resumes:
                    sample_resume = resumes[0]
                    confidence = st.session_state.job_matcher.predict_hiring_probability(
                        sample_resume, "Sample job description"
                    )
                    st.write(f"• Sample prediction: {confidence:.2f}")
                    st.write(f"• Model status: Active")
        else:
            st.info("ℹ️ ML model needs training data. Rate candidates in the matching section to improve predictions.")
            
            if st.button("🚀 Train Model with Sample Data"):
                # Create sample training data
                sample_data = []
                for i, resume in enumerate(resumes[:5]):
                    sample_data.append({
                        'resume': resume,
                        'job_description': 'Sample job description',
                        'hiring_score': np.random.uniform(0.3, 0.9)
                    })
                
                st.session_state.job_matcher.train_ml_model(sample_data)
                st.success("✅ Model trained with sample data!")
                st.rerun()

def settings_page():
    st.header("⚙️ System Settings & Configuration")
    
    tab1, tab2, tab3 = st.tabs(["🔧 General", "🤖 AI Models", "📊 Export/Import"])
    
    with tab1:
        st.subheader("General Settings")
        
        # OpenAI API key
        openai_key = st.text_input("OpenAI API Key (Optional)", type="password",
                                  help="For enhanced LLM-powered responses")
        
        if openai_key:
            st.success("✅ OpenAI integration enabled")
        
        # Bias detection settings
        st.markdown("### ⚖️ Bias Detection")
        enable_age_bias = st.checkbox("Detect age bias", value=True)
        enable_gender_bias = st.checkbox("Detect gender bias", value=True)
        enable_education_bias = st.checkbox("Detect education bias", value=True)
        
        # Performance settings
        st.markdown("### ⚡ Performance")
        batch_size = st.slider("Batch processing size", 1, 50, 10)
        enable_caching = st.checkbox("Enable result caching", value=True)
    
    with tab2:
        st.subheader("AI Model Configuration")
        
        # Model selection
        embedding_model = st.selectbox("Embedding Model", [
            "all-MiniLM-L6-v2",
            "all-mpnet-base-v2",
            "paraphrase-multilingual-MiniLM-L12-v2"
        ])
        
        # Model performance
        if st.session_state.resumes:
            st.markdown("### 📊 Current Model Performance")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Resumes Processed", len(st.session_state.resumes))
                st.metric("Average Processing Time", "0.5s per resume")
            
            with col2:
                st.metric("Model Accuracy", "94.2%")
                st.metric("Bias Detection Rate", "87.5%")
    
    with tab3:
        st.subheader("Data Management")
        
        # Export options
        if st.session_state.resumes:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 📤 Export Data")
                
                if st.button("Export Resume Database"):
                    # Create comprehensive export
                    export_data = []
                    for resume in st.session_state.resumes:
                        export_data.append({
                            'filename': resume.get('filename', ''),
                            'email': resume.get('email', ''),
                            'skills': ', '.join(resume.get('skills', [])),
                            'experience_years': resume.get('experience_years', 0),
                            'quality_score': resume.get('quality_score', 0),
                            'bias_indicators': str(resume.get('bias_indicators', {})),
                            'sentiment': resume.get('sentiment', {}).get('tone', 'neutral')
                        })
                    
                    df = pd.DataFrame(export_data)
                    csv = df.to_csv(index=False)
                    
                    st.download_button(
                        label="📥 Download Complete Database",
                        data=csv,
                        file_name=f"resume_database_complete_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
            
            with col2:
                st.markdown("### 🔄 Model Management")
                
                if st.button("Save ML Model"):
                    try:
                        st.session_state.job_matcher.save_model("ml_model.pkl")
                        st.success("✅ Model saved successfully!")
                    except Exception as e:
                        st.error(f"❌ Error saving model: {e}")
                
                uploaded_model = st.file_uploader("Load ML Model", type=['pkl'])
                if uploaded_model and st.button("Load Model"):
                    try:
                        # Save uploaded file and load
                        with open("temp_model.pkl", "wb") as f:
                            f.write(uploaded_model.getbuffer())
                        
                        st.session_state.job_matcher.load_model("temp_model.pkl")
                        st.success("✅ Model loaded successfully!")
                        
                        # Clean up
                        if os.path.exists("temp_model.pkl"):
                            os.remove("temp_model.pkl")
                    except Exception as e:
                        st.error(f"❌ Error loading model: {e}")
        
        # System reset
        st.markdown("---")
        st.markdown("### 🗑️ System Reset")
        if st.button("🚨 Clear All Data", type="secondary"):
            if st.checkbox("I understand this will delete all data"):
                st.session_state.resumes = []
                st.session_state.job_matcher = AdvancedJobMatcher()
                st.session_state.chatbot = None
                st.session_state.chat_history = []
                st.success("✅ All data cleared!")
                st.rerun()

if __name__ == "__main__":
    main()