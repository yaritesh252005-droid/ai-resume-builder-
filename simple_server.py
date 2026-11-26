from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
from datetime import datetime
from simple_parser import SimpleResumeParser
from simple_matcher import SimpleJobMatcher
from simple_chatbot import SimpleChatbot

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Initialize components
parser = SimpleResumeParser()
matcher = SimpleJobMatcher()
chatbot = None
resumes_data = []

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def dashboard():
    return send_from_directory('.', 'dashboard.html')

@app.route('/dashboard.css')
def css():
    return send_from_directory('.', 'dashboard.css')

@app.route('/dashboard.js')
def js():
    return send_from_directory('.', 'dashboard.js')

@app.route('/api/upload', methods=['POST'])
def upload_resumes():
    global resumes_data, matcher, chatbot
    
    if 'files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400
    
    files = request.files.getlist('files')
    parsed_resumes = []
    
    for file in files:
        if file.filename == '':
            continue
            
        # Only accept TXT files
        if not file.filename.lower().endswith('.txt'):
            continue
            
        # Save uploaded file
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Parse resume
            resume_data = parser.parse_resume(filepath)
            if 'error' not in resume_data:
                resume_data['upload_date'] = datetime.now().isoformat()
                parsed_resumes.append(resume_data)
            
            # Clean up uploaded file
            os.remove(filepath)
            
        except Exception as e:
            return jsonify({'error': f'Error parsing {filename}: {str(e)}'}), 500
    
    # Update global data
    resumes_data.extend(parsed_resumes)
    matcher.add_resumes(resumes_data)
    chatbot = SimpleChatbot(resumes_data)
    
    return jsonify({
        'success': True,
        'parsed_count': len(parsed_resumes),
        'total_resumes': len([r for r in resumes_data if 'error' not in r])
    })

@app.route('/api/match', methods=['POST'])
def match_job():
    global matcher
    
    data = request.json
    job_description = data.get('job_description', '')
    required_skills_str = data.get('required_skills', '')
    top_k = data.get('top_k', 10)
    
    if not job_description:
        return jsonify({'error': 'Job description is required'}), 400
    
    # Parse required skills
    required_skills = [s.strip() for s in required_skills_str.split(',') if s.strip()] if required_skills_str else []
    
    try:
        # Get ranked candidates
        ranked_candidates = matcher.rank_candidates(job_description, required_skills)
        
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
                    'quality_score': resume.get('quality_score', 0)
                },
                'scores': {
                    'combined_score': candidate['combined_score'],
                    'text_similarity': candidate['text_similarity'],
                    'skill_score': candidate['skill_score'],
                    'experience_bonus': candidate['experience_bonus'],
                    'quality_bonus': candidate['quality_bonus']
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
    global chatbot
    
    if not chatbot:
        return jsonify({'error': 'No resumes loaded for chat'}), 400
    
    data = request.json
    query = data.get('query', '')
    
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        response = chatbot.process_query(query)
        return jsonify({
            'success': True,
            'response': response
        })
    except Exception as e:
        return jsonify({'error': f'Error processing query: {str(e)}'}), 500

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    global resumes_data
    
    valid_resumes = [r for r in resumes_data if 'error' not in r]
    
    if not valid_resumes:
        return jsonify({'error': 'No data available'}), 400
    
    try:
        # Calculate metrics
        total_resumes = len(valid_resumes)
        avg_quality = sum(r.get('quality_score', 0) for r in valid_resumes) / total_resumes
        high_quality = sum(1 for r in valid_resumes if r.get('quality_score', 0) > 0.7)
        
        # Skills analysis
        all_skills = []
        for resume in valid_resumes:
            all_skills.extend(resume.get('skills', []))
        
        skill_counts = {}
        for skill in all_skills:
            skill_counts[skill] = skill_counts.get(skill, 0) + 1
        
        top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Quality distribution
        quality_scores = [r.get('quality_score', 0) for r in valid_resumes]
        quality_ranges = {
            '0.0-0.3': sum(1 for q in quality_scores if 0 <= q < 0.3),
            '0.3-0.6': sum(1 for q in quality_scores if 0.3 <= q < 0.6),
            '0.6-0.8': sum(1 for q in quality_scores if 0.6 <= q < 0.8),
            '0.8-1.0': sum(1 for q in quality_scores if 0.8 <= q <= 1.0)
        }
        
        return jsonify({
            'success': True,
            'metrics': {
                'total_resumes': total_resumes,
                'avg_quality': round(avg_quality, 2),
                'high_quality': high_quality
            },
            'skills': {
                'top_skills': top_skills,
                'skill_counts': skill_counts
            },
            'quality': {
                'distribution': quality_ranges,
                'scores': quality_scores
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'Error generating analytics: {str(e)}'}), 500

@app.route('/api/candidates', methods=['GET'])
def get_candidates():
    global resumes_data
    
    search_term = request.args.get('search', '').lower()
    valid_resumes = [r for r in resumes_data if 'error' not in r]
    
    candidates = []
    for resume in valid_resumes:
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
            'upload_date': resume.get('upload_date', '')
        })
    
    return jsonify({
        'success': True,
        'candidates': candidates,
        'total': len(candidates)
    })

@app.route('/api/status', methods=['GET'])
def get_status():
    valid_resumes = [r for r in resumes_data if 'error' not in r]
    return jsonify({
        'success': True,
        'status': {
            'total_resumes': len(valid_resumes),
            'chat_available': chatbot is not None,
            'server_time': datetime.now().isoformat(),
            'supported_formats': ['TXT']
        }
    })

if __name__ == '__main__':
    print("🚀 Simple AI Resume Screening Dashboard")
    print("📊 Dashboard: http://localhost:5000")
    print("📄 Supports: TXT files only")
    print("🚀 No heavy dependencies required!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)