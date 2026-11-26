import streamlit as st
import pandas as pd
import os
from resume_parser import ResumeParser
from job_matcher import JobMatcher
from resume_chatbot import ResumeChatbot

# Page config
st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="📄",
    layout="wide"
)

# Initialize session state
if 'resumes' not in st.session_state:
    st.session_state.resumes = []
if 'job_matcher' not in st.session_state:
    st.session_state.job_matcher = JobMatcher()
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = None

def main():
    st.title("🤖 AI Resume Screening System")
    st.markdown("**Automated resume parsing, ranking, and intelligent candidate search**")
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", 
                               ["Upload Resumes", "Job Matching", "Resume Chat", "Analytics"])
    
    if page == "Upload Resumes":
        upload_resumes_page()
    elif page == "Job Matching":
        job_matching_page()
    elif page == "Resume Chat":
        resume_chat_page()
    elif page == "Analytics":
        analytics_page()

def upload_resumes_page():
    st.header("📁 Upload & Parse Resumes")
    
    uploaded_files = st.file_uploader(
        "Upload resume files (PDF/DOCX)", 
        type=['pdf', 'docx'], 
        accept_multiple_files=True
    )
    
    if uploaded_files:
        if st.button("Parse Resumes"):
            parser = ResumeParser()
            parsed_resumes = []
            
            progress_bar = st.progress(0)
            for i, uploaded_file in enumerate(uploaded_files):
                # Save uploaded file temporarily
                temp_path = f"temp_{uploaded_file.name}"
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                # Parse resume
                try:
                    resume_data = parser.parse_resume(temp_path)
                    resume_data['filename'] = uploaded_file.name
                    parsed_resumes.append(resume_data)
                    st.success(f"✅ Parsed: {uploaded_file.name}")
                except Exception as e:
                    st.error(f"❌ Error parsing {uploaded_file.name}: {str(e)}")
                
                # Clean up temp file
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                
                progress_bar.progress((i + 1) / len(uploaded_files))
            
            # Store in session state
            st.session_state.resumes = parsed_resumes
            st.session_state.job_matcher.add_resumes(parsed_resumes)
            st.session_state.chatbot = ResumeChatbot(parsed_resumes)
            
            st.success(f"🎉 Successfully parsed {len(parsed_resumes)} resumes!")
    
    # Display parsed resumes
    if st.session_state.resumes:
        st.subheader("📊 Parsed Resumes Summary")
        
        df_data = []
        for resume in st.session_state.resumes:
            df_data.append({
                'Filename': resume['filename'],
                'Email': resume['email'],
                'Phone': resume['phone'],
                'Skills Count': len(resume['skills']),
                'Top Skills': ', '.join(resume['skills'][:3]),
                'Experience (Years)': resume['experience_years']
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True)

def job_matching_page():
    st.header("🎯 Job Description Matching")
    
    if not st.session_state.resumes:
        st.warning("⚠️ Please upload and parse resumes first!")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        job_description = st.text_area(
            "Job Description", 
            height=200,
            placeholder="Paste the job description here..."
        )
    
    with col2:
        st.subheader("Required Skills (Optional)")
        required_skills_input = st.text_area(
            "Enter skills (one per line)",
            height=200,
            placeholder="Python\nMachine Learning\nSQL\nAWS"
        )
        
        required_skills = [skill.strip() for skill in required_skills_input.split('\n') if skill.strip()]
        
        top_k = st.slider("Number of top candidates", 1, min(20, len(st.session_state.resumes)), 10)
    
    if st.button("🔍 Find Best Candidates") and job_description:
        with st.spinner("Analyzing resumes..."):
            ranked_candidates = st.session_state.job_matcher.rank_candidates(
                job_description, required_skills
            )
        
        st.subheader("🏆 Top Candidates")
        
        for i, candidate in enumerate(ranked_candidates[:top_k], 1):
            resume = candidate['resume']
            
            with st.expander(f"#{i} - {resume['email']} (Score: {candidate['combined_score']:.3f})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Email:** {resume['email']}")
                    st.write(f"**Phone:** {resume['phone']}")
                    st.write(f"**Experience:** {resume['experience_years']} years")
                
                with col2:
                    st.write(f"**Semantic Score:** {candidate['semantic_score']:.3f}")
                    st.write(f"**Skill Match Score:** {candidate['skill_score']:.3f}")
                    st.write(f"**Combined Score:** {candidate['combined_score']:.3f}")
                
                st.write(f"**Skills:** {', '.join(resume['skills'])}")

def resume_chat_page():
    st.header("💬 Chat with Resumes")
    
    if not st.session_state.resumes:
        st.warning("⚠️ Please upload and parse resumes first!")
        return
    
    st.markdown("Ask questions about your candidate database:")
    
    # Sample queries
    st.subheader("💡 Sample Queries")
    sample_queries = [
        "Which candidates know Python and Machine Learning?",
        "Find candidates with 5+ years experience",
        "Who has AWS experience?",
        "How many total resumes do we have?",
        "Show me React developers"
    ]
    
    for query in sample_queries:
        if st.button(f"📝 {query}"):
            response = st.session_state.chatbot.process_query(query)
            st.write("**Answer:**")
            st.write(response)
    
    # Custom query input
    st.subheader("🔍 Ask Your Own Question")
    user_query = st.text_input("Enter your question:")
    
    if st.button("Get Answer") and user_query:
        response = st.session_state.chatbot.process_query(user_query)
        st.write("**Answer:**")
        st.write(response)

def analytics_page():
    st.header("📈 Resume Analytics")
    
    if not st.session_state.resumes:
        st.warning("⚠️ Please upload and parse resumes first!")
        return
    
    resumes = st.session_state.resumes
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Resumes", len(resumes))
    
    with col2:
        avg_skills = sum(len(r['skills']) for r in resumes) / len(resumes)
        st.metric("Avg Skills per Resume", f"{avg_skills:.1f}")
    
    with col3:
        avg_exp = sum(r['experience_years'] for r in resumes) / len(resumes)
        st.metric("Avg Experience (Years)", f"{avg_exp:.1f}")
    
    # Skills distribution
    st.subheader("🔧 Most Common Skills")
    all_skills = []
    for resume in resumes:
        all_skills.extend(resume['skills'])
    
    skill_counts = {}
    for skill in all_skills:
        skill_counts[skill] = skill_counts.get(skill, 0) + 1
    
    top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    if top_skills:
        skills_df = pd.DataFrame(top_skills, columns=['Skill', 'Count'])
        st.bar_chart(skills_df.set_index('Skill'))

if __name__ == "__main__":
    main()