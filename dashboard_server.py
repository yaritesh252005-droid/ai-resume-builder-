from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
from datetime import datetime
from advanced_resume_parser import AdvancedResumeParser
from advanced_job_matcher import AdvancedJobMatcher
from advanced_resume_chatbot import AdvancedResumeChatbot

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Initialize components
parser = AdvancedResumeParser()
matcher = AdvancedJobMatcher()
chatbot = None
resumes_data = []

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def dashboard():
    """Serve the main dashboard"""
    return send_from_directory('.', 'dashboard.html')

@app.route('/dashboard.css')
def css():
    """Serve CSS file"""
    return send_from_directory('.', 'dashboard.css')

@app.route('/dashboard.js')
def js():
    """Serve JavaScript file"""
    return send_from_directory('.', 'dashboard.js')

@app.route('/api/upload', methods=['POST'])
def upload_resumes():
    """Handle resume file uploads"""
    global resumes_data, matcher, chatbot
    
    if 'files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400
    
    files = request.files.getlist('files')
    parsed_resumes = []
    
    for file in files:
        if file.filename == '':
            continue
            
        # Save uploaded file
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Parse resume
            resume_data = parser.parse_resume_advanced(filepath)
            resume_data['filename'] = filename
            resume_data['upload_date'] = datetime.now().isoformat()
            
            parsed_resumes.append(resume_data)
            
            # Clean up uploaded file
            os.remove(filepath)
            
        except Exception as e:
            return jsonify({'error': f'Error parsing {filename}: {str(e)}'}), 500
    
    # Update global data
    resumes_data.extend(parsed_resumes)
    matcher.add_resumes(resumes_data)
    chatbot = AdvancedResumeChatbot(resumes_data)
    
    return jsonify({
        'success': True,
        'parsed_count': len(parsed_resumes),
        'total_resumes': len(resumes_data)
    })

@app.route('/api/match', methods=['POST'])
def match_job():
    """Handle job matching requests"""
    global matcher
    
    data = request.json
    job_description = data.get('job_description', '')
    required_skills = data.get('required_skills', [])
    top_k = data.get('top_k', 10)
    diversity_weight = data.get('diversity_weight', 0.1)
    
    if not job_description:
        return jsonify({'error': 'Job description is required'}), 400
    
    try:
        # Get ranked candidates
        ranked_candidates = matcher.rank_candidates_advanced(
            job_description, required_skills, diversity_weight
        )
        
        # Format response
        results = []
        for candidate in ranked_candidates[:top_k]:
            resume = candidate['resume']
            results.append({
                'resume': {
                    'email': resume.get('email', ''),
                    'filename': resume.get('filename', ''),
                    'skills': resume.get('skills', []),
                    'experience_years': resume.get('experience_years', 0),
                    'quality_score': resume.get('quality_score', 0),
                    'bias_indicators': resume.get('bias_indicators', {}),
                    'sentiment': resume.get('sentiment', {})
                },
                'scores': {
                    'combined_score': candidate['combined_score'],
                    'semantic_score': candidate['semantic_score'],
                    'skill_score': candidate['skill_score'],
                    'ml_score': candidate.get('ml_score', 0),
                    'quality_score': candidate.get('quality_score', 0)
                }
            })
        
        return jsonify({
            'success': True,
            'results': results,
            'total_candidates': len(ranked_candidates)
        })
        
    except Exception as e:
        return jsonify({'error': f'Error in job matching: {str(e)}'}), 500

@app.route('/api/chat', methods=['POST'])
def chat_query():
    """Handle chat queries"""
    global chatbot
    
    if not chatbot:
        return jsonify({'error': 'No resumes loaded for chat'}), 400
    
    data = request.json
    query = data.get('query', '')
    
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        response = chatbot.process_advanced_query(query)
        return jsonify({
            'success': True,
            'response': response
        })
    except Exception as e:
        return jsonify({'error': f'Error processing query: {str(e)}'}), 500

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get analytics data"""
    global resumes_data
    
    if not resumes_data:
        return jsonify({'error': 'No data available'}), 400
    
    try:
        # Calculate metrics
        total_resumes = len(resumes_data)
        avg_quality = sum(r.get('quality_score', 0) for r in resumes_data) / total_resumes
        bias_alerts = sum(1 for r in resumes_data if r.get('bias_indicators', {}))
        ml_ready = sum(1 for r in resumes_data if r.get('quality_score', 0) > 0.7)
        
        # Skills analysis
        all_skills = []
        for resume in resumes_data:
            all_skills.extend(resume.get('skills', []))
        
        skill_counts = {}
        for skill in all_skills:
            skill_counts[skill] = skill_counts.get(skill, 0) + 1
        
        top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Quality distribution
        quality_scores = [r.get('quality_score', 0) for r in resumes_data]
        quality_ranges = {
            '0.0-0.5': sum(1 for q in quality_scores if 0 <= q < 0.5),
            '0.5-0.7': sum(1 for q in quality_scores if 0.5 <= q < 0.7),
            '0.7-0.9': sum(1 for q in quality_scores if 0.7 <= q < 0.9),
            '0.9-1.0': sum(1 for q in quality_scores if 0.9 <= q <= 1.0)
        }
        
        # Bias analysis
        bias_summary = {}
        for resume in resumes_data:
            for bias_type, indicators in resume.get('bias_indicators', {}).items():
                bias_summary[bias_type] = bias_summary.get(bias_type, 0) + len(indicators)
        
        return jsonify({
            'success': True,
            'metrics': {
                'total_resumes': total_resumes,
                'avg_quality': round(avg_quality, 2),
                'bias_alerts': bias_alerts,
                'ml_ready': ml_ready
            },
            'skills': {
                'top_skills': top_skills,
                'skill_counts': skill_counts
            },
            'quality': {
                'distribution': quality_ranges,
                'scores': quality_scores
            },
            'bias': {
                'summary': bias_summary,
                'total_biased': bias_alerts
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'Error generating analytics: {str(e)}'}), 500

@app.route('/api/candidates', methods=['GET'])
def get_candidates():
    """Get candidates list"""
    global resumes_data
    
    search_term = request.args.get('search', '').lower()
    
    candidates = []
    for resume in resumes_data:
        # Apply search filter
        if search_term:
            searchable_text = f"{resume.get('email', '')} {' '.join(resume.get('skills', []))}".lower()
            if search_term not in searchable_text:
                continue
        
        candidates.append({
            'email': resume.get('email', ''),
            'filename': resume.get('filename', ''),
            'skills': resume.get('skills', []),
            'experience_years': resume.get('experience_years', 0),
            'quality_score': resume.get('quality_score', 0),
            'bias_indicators': resume.get('bias_indicators', {}),
            'sentiment': resume.get('sentiment', {}),
            'upload_date': resume.get('upload_date', '')
        })
    
    return jsonify({
        'success': True,
        'candidates': candidates,
        'total': len(candidates)
    })

@app.route('/api/feedback', methods=['POST'])
def add_feedback():
    """Add feedback for ML learning"""
    global matcher
    
    data = request.json
    resume_email = data.get('resume_email', '')
    job_description = data.get('job_description', '')
    rating = data.get('rating', 0)
    hired = data.get('hired', False)
    
    # Find resume by email
    resume = None
    for r in resumes_data:
        if r.get('email') == resume_email:
            resume = r
            break
    
    if not resume:
        return jsonify({'error': 'Resume not found'}), 404
    
    try:
        matcher.add_feedback(resume, job_description, hired, rating)
        return jsonify({'success': True, 'message': 'Feedback added successfully'})
    except Exception as e:
        return jsonify({'error': f'Error adding feedback: {str(e)}'}), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get system status"""
    return jsonify({
        'success': True,
        'status': {
            'total_resumes': len(resumes_data),
            'ml_model_trained': matcher.is_trained if matcher else False,
            'chat_available': chatbot is not None,
            'server_time': datetime.now().isoformat()
        }
    })

if __name__ == '__main__':
    print("🚀 Starting AI Resume Screening Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:5000")
    print("🤖 Advanced AI features enabled!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)