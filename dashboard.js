// Dashboard JavaScript
class ResumeScreeningDashboard {
    constructor() {
        this.resumes = [];
        this.currentSection = 'dashboard';
        this.charts = {};
        this.init();
    }

    init() {
        this.loadSampleData();
        this.initEventListeners();
        this.initCharts();
        this.updateMetrics();
        this.showSection('dashboard');
    }

    // Sample data for demonstration
    loadSampleData() {
        this.resumes = [
            {
                name: "John Doe",
                email: "john@example.com",
                skills: ["Python", "Machine Learning", "TensorFlow", "AWS"],
                experience_years: 5,
                quality_score: 0.89,
                bias_indicators: {},
                sentiment: { tone: "positive" }
            },
            {
                name: "Jane Smith",
                email: "jane@example.com",
                skills: ["JavaScript", "React", "Node.js", "MongoDB"],
                experience_years: 3,
                quality_score: 0.76,
                bias_indicators: { age: ["young"] },
                sentiment: { tone: "neutral" }
            },
            {
                name: "Mike Johnson",
                email: "mike@example.com",
                skills: ["Java", "Spring", "SQL", "Docker"],
                experience_years: 7,
                quality_score: 0.92,
                bias_indicators: {},
                sentiment: { tone: "positive" }
            },
            {
                name: "Sarah Wilson",
                email: "sarah@example.com",
                skills: ["Python", "Data Science", "Pandas", "Scikit-learn"],
                experience_years: 4,
                quality_score: 0.83,
                bias_indicators: { education: ["ivy league"] },
                sentiment: { tone: "positive" }
            },
            {
                name: "David Brown",
                email: "david@example.com",
                skills: ["C++", "Algorithms", "System Design", "Linux"],
                experience_years: 8,
                quality_score: 0.87,
                bias_indicators: {},
                sentiment: { tone: "neutral" }
            }
        ];
    }

    initEventListeners() {
        // File upload
        const fileInput = document.getElementById('fileInput');
        if (fileInput) {
            fileInput.addEventListener('change', (e) => this.handleFileUpload(e));
        }

        // Drag and drop
        const uploadArea = document.getElementById('uploadArea');
        if (uploadArea) {
            uploadArea.addEventListener('dragover', (e) => {
                e.preventDefault();
                uploadArea.style.borderColor = 'var(--primary-color)';
            });

            uploadArea.addEventListener('dragleave', (e) => {
                e.preventDefault();
                uploadArea.style.borderColor = 'var(--border-color)';
            });

            uploadArea.addEventListener('drop', (e) => {
                e.preventDefault();
                uploadArea.style.borderColor = 'var(--border-color)';
                this.handleFileUpload(e);
            });
        }

        // Diversity slider
        const diversitySlider = document.getElementById('diversitySlider');
        if (diversitySlider) {
            diversitySlider.addEventListener('input', (e) => {
                document.getElementById('diversityValue').textContent = e.target.value + '%';
            });
        }

        // Chat input
        const chatInput = document.getElementById('chatInput');
        if (chatInput) {
            chatInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.sendChatMessage();
                }
            });
        }

        // Candidate search
        const candidateSearch = document.getElementById('candidateSearch');
        if (candidateSearch) {
            candidateSearch.addEventListener('input', (e) => {
                this.filterCandidates(e.target.value);
            });
        }
    }

    initCharts() {
        // Skills Distribution Chart
        const skillsCtx = document.getElementById('skillsChart');
        if (skillsCtx) {
            const skillCounts = this.getSkillCounts();
            this.charts.skills = new Chart(skillsCtx, {
                type: 'doughnut',
                data: {
                    labels: Object.keys(skillCounts).slice(0, 6),
                    datasets: [{
                        data: Object.values(skillCounts).slice(0, 6),
                        backgroundColor: [
                            '#667eea', '#764ba2', '#f093fb', '#4CAF50', '#ff9800', '#2196F3'
                        ],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: { color: '#ffffff' }
                        }
                    }
                }
            });
        }

        // Quality Trends Chart
        const qualityCtx = document.getElementById('qualityChart');
        if (qualityCtx) {
            this.charts.quality = new Chart(qualityCtx, {
                type: 'line',
                data: {
                    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                    datasets: [{
                        label: 'Average Quality Score',
                        data: [0.72, 0.75, 0.78, 0.81, 0.84, 0.87],
                        borderColor: '#667eea',
                        backgroundColor: 'rgba(102, 126, 234, 0.1)',
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 1,
                            ticks: { color: '#ffffff' }
                        },
                        x: {
                            ticks: { color: '#ffffff' }
                        }
                    },
                    plugins: {
                        legend: {
                            labels: { color: '#ffffff' }
                        }
                    }
                }
            });
        }
    }

    getSkillCounts() {
        const skillCounts = {};
        this.resumes.forEach(resume => {
            resume.skills.forEach(skill => {
                skillCounts[skill] = (skillCounts[skill] || 0) + 1;
            });
        });
        return Object.fromEntries(
            Object.entries(skillCounts).sort(([,a], [,b]) => b - a)
        );
    }

    updateMetrics() {
        const totalResumes = this.resumes.length;
        const avgQuality = this.resumes.reduce((sum, r) => sum + r.quality_score, 0) / totalResumes;
        const biasAlerts = this.resumes.filter(r => Object.keys(r.bias_indicators).length > 0).length;
        const mlReady = this.resumes.filter(r => r.quality_score > 0.7).length;

        document.getElementById('totalResumes').textContent = totalResumes;
        document.getElementById('avgQuality').textContent = avgQuality.toFixed(2);
        document.getElementById('biasAlerts').textContent = biasAlerts;
        document.getElementById('mlReady').textContent = mlReady;
    }

    showSection(sectionId) {
        // Hide all sections
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.remove('active');
        });

        // Show selected section
        const targetSection = document.getElementById(sectionId);
        if (targetSection) {
            targetSection.classList.add('active');
        }

        // Update navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });

        const activeNavItem = document.querySelector(`[onclick="showSection('${sectionId}')"]`);
        if (activeNavItem) {
            activeNavItem.classList.add('active');
        }

        this.currentSection = sectionId;

        // Load section-specific data
        if (sectionId === 'candidates') {
            this.loadCandidatesTable();
        }
    }

    selectFiles() {
        document.getElementById('fileInput').click();
    }

    handleFileUpload(event) {
        const files = event.target?.files || event.dataTransfer?.files;
        if (!files || files.length === 0) return;

        this.showLoading();
        this.simulateFileProcessing(files);
    }

    simulateFileProcessing(files) {
        const progressSection = document.getElementById('progressSection');
        const progressFill = document.getElementById('progressFill');
        const progressText = document.getElementById('progressText');

        progressSection.style.display = 'block';

        let progress = 0;
        const interval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress >= 100) {
                progress = 100;
                clearInterval(interval);
                
                setTimeout(() => {
                    this.hideLoading();
                    progressSection.style.display = 'none';
                    this.showNotification('✅ Successfully parsed ' + files.length + ' resumes!', 'success');
                    this.addActivity('success', `${files.length} resumes parsed successfully`);
                    
                    // Add sample resumes
                    for (let i = 0; i < files.length; i++) {
                        this.resumes.push({
                            name: `Candidate ${this.resumes.length + 1}`,
                            email: `candidate${this.resumes.length + 1}@example.com`,
                            skills: this.getRandomSkills(),
                            experience_years: Math.floor(Math.random() * 10) + 1,
                            quality_score: Math.random() * 0.4 + 0.6,
                            bias_indicators: Math.random() > 0.7 ? { age: ['young'] } : {},
                            sentiment: { tone: Math.random() > 0.5 ? 'positive' : 'neutral' }
                        });
                    }
                    
                    this.updateMetrics();
                    this.updateCharts();
                }, 1000);
            }

            progressFill.style.width = progress + '%';
            progressText.textContent = Math.round(progress) + '% Complete';
        }, 200);
    }

    getRandomSkills() {
        const allSkills = ['Python', 'JavaScript', 'Java', 'React', 'Node.js', 'SQL', 'MongoDB', 
                          'Machine Learning', 'AWS', 'Docker', 'TensorFlow', 'Angular', 'Vue.js'];
        const numSkills = Math.floor(Math.random() * 6) + 3;
        const shuffled = allSkills.sort(() => 0.5 - Math.random());
        return shuffled.slice(0, numSkills);
    }

    findCandidates() {
        const jobDescription = document.getElementById('jobDescription').value;
        const requiredSkills = document.getElementById('requiredSkills').value;
        const topCandidates = parseInt(document.getElementById('topCandidates').value);

        if (!jobDescription.trim()) {
            this.showNotification('❌ Please enter a job description', 'error');
            return;
        }

        this.showLoading();

        // Simulate AI processing
        setTimeout(() => {
            this.hideLoading();
            
            const results = this.simulateJobMatching(jobDescription, requiredSkills, topCandidates);
            this.displayMatchingResults(results);
            
            this.addActivity('info', `Job matching completed for ${topCandidates} candidates`);
        }, 2000);
    }

    simulateJobMatching(jobDescription, requiredSkills, topK) {
        const skills = requiredSkills.split(',').map(s => s.trim().toLowerCase()).filter(s => s);
        
        return this.resumes.map(resume => {
            // Simulate scoring
            let score = Math.random() * 0.4 + 0.6;
            
            // Boost score if skills match
            if (skills.length > 0) {
                const matchingSkills = resume.skills.filter(skill => 
                    skills.some(reqSkill => skill.toLowerCase().includes(reqSkill))
                );
                score += (matchingSkills.length / skills.length) * 0.2;
            }
            
            return {
                resume,
                combined_score: Math.min(score, 1),
                semantic_score: Math.random() * 0.3 + 0.7,
                skill_score: skills.length > 0 ? Math.random() * 0.5 + 0.5 : 0,
                ml_score: Math.random() * 0.3 + 0.7
            };
        }).sort((a, b) => b.combined_score - a.combined_score).slice(0, topK);
    }

    displayMatchingResults(results) {
        const resultsSection = document.getElementById('resultsSection');
        const candidatesList = document.getElementById('candidatesList');

        let html = '';
        results.forEach((candidate, index) => {
            const resume = candidate.resume;
            const biasWarning = Object.keys(resume.bias_indicators).length > 0 ? 
                `<span class="bias-warning">⚠️ Bias detected: ${Object.keys(resume.bias_indicators).join(', ')}</span>` : 
                '<span class="bias-ok">✅ No bias detected</span>';

            html += `
                <div class="candidate-card">
                    <div class="candidate-header">
                        <h4>#${index + 1} - ${resume.name}</h4>
                        <span class="score-badge">${candidate.combined_score.toFixed(3)}</span>
                    </div>
                    <div class="candidate-details">
                        <div class="detail-group">
                            <strong>📧 Email:</strong> ${resume.email}<br>
                            <strong>💼 Experience:</strong> ${resume.experience_years} years<br>
                            <strong>📊 Quality:</strong> ${resume.quality_score.toFixed(2)}
                        </div>
                        <div class="detail-group">
                            <strong>🎯 Scores:</strong><br>
                            Semantic: ${candidate.semantic_score.toFixed(3)}<br>
                            Skill Match: ${candidate.skill_score.toFixed(3)}<br>
                            ML Prediction: ${candidate.ml_score.toFixed(3)}
                        </div>
                        <div class="detail-group">
                            <strong>🛠️ Skills:</strong><br>
                            ${resume.skills.slice(0, 6).join(', ')}
                            ${resume.skills.length > 6 ? `... +${resume.skills.length - 6} more` : ''}
                        </div>
                    </div>
                    <div class="candidate-footer">
                        ${biasWarning}
                        <div class="candidate-actions">
                            <button class="btn-action" onclick="contactCandidate('${resume.email}')">📧 Contact</button>
                            <button class="btn-action" onclick="shortlistCandidate('${resume.email}')">⭐ Shortlist</button>
                        </div>
                    </div>
                </div>
            `;
        });

        candidatesList.innerHTML = html;
        resultsSection.style.display = 'block';
    }

    sendQuery(query) {
        document.getElementById('chatInput').value = query;
        this.sendChatMessage();
    }

    sendChatMessage() {
        const input = document.getElementById('chatInput');
        const message = input.value.trim();
        
        if (!message) return;

        this.addChatMessage(message, 'user');
        input.value = '';

        // Simulate AI response
        setTimeout(() => {
            const response = this.generateChatResponse(message);
            this.addChatMessage(response, 'bot');
        }, 1000);
    }

    addChatMessage(message, sender) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;

        messageDiv.innerHTML = `
            <div class="message-avatar">
                <i class="fas fa-${sender === 'user' ? 'user' : 'robot'}"></i>
            </div>
            <div class="message-content">
                <p>${message}</p>
            </div>
        `;

        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    generateChatResponse(query) {
        const queryLower = query.toLowerCase();
        
        if (queryLower.includes('python') && queryLower.includes('ml')) {
            const pythonDevs = this.resumes.filter(r => 
                r.skills.some(s => s.toLowerCase().includes('python')) &&
                r.skills.some(s => s.toLowerCase().includes('machine learning'))
            );
            return `🎯 Found ${pythonDevs.length} Python developers with ML experience:\n\n${pythonDevs.slice(0, 3).map((r, i) => `${i+1}. ${r.name} (${r.email}) - ${r.experience_years} years exp`).join('\n')}`;
        }
        
        if (queryLower.includes('experience') && queryLower.includes('5')) {
            const experienced = this.resumes.filter(r => r.experience_years >= 5);
            return `📈 Found ${experienced.length} candidates with 5+ years experience:\n\n${experienced.slice(0, 3).map((r, i) => `${i+1}. ${r.name} - ${r.experience_years} years`).join('\n')}`;
        }
        
        if (queryLower.includes('popular') && queryLower.includes('skill')) {
            const skillCounts = this.getSkillCounts();
            const topSkills = Object.entries(skillCounts).slice(0, 5);
            return `🔥 Most popular skills:\n\n${topSkills.map(([skill, count], i) => `${i+1}. ${skill}: ${count} candidates`).join('\n')}`;
        }
        
        if (queryLower.includes('bias')) {
            const biasCount = this.resumes.filter(r => Object.keys(r.bias_indicators).length > 0).length;
            return `⚖️ Bias Analysis:\n\n• Total resumes with bias indicators: ${biasCount}\n• Bias-free resumes: ${this.resumes.length - biasCount}\n• Most common bias types: age, education`;
        }
        
        return `I found information related to your query. Here are some insights from your resume database of ${this.resumes.length} candidates. Try asking about specific skills, experience levels, or bias analysis for more detailed results.`;
    }

    showAnalyticsTab(tabName) {
        // Hide all tabs
        document.querySelectorAll('.analytics-tab').forEach(tab => {
            tab.classList.remove('active');
        });
        
        // Show selected tab
        document.getElementById(tabName + 'Analytics').classList.add('active');
        
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        
        event.target.classList.add('active');
    }

    loadCandidatesTable() {
        const tbody = document.getElementById('candidatesTableBody');
        let html = '';
        
        this.resumes.forEach(resume => {
            const status = resume.quality_score > 0.8 ? 'High Quality' : 
                          resume.quality_score > 0.6 ? 'Good' : 'Needs Review';
            const statusClass = resume.quality_score > 0.8 ? 'success' : 
                               resume.quality_score > 0.6 ? 'info' : 'warning';
            
            html += `
                <tr>
                    <td>${resume.name}</td>
                    <td>${resume.email}</td>
                    <td>${resume.skills.slice(0, 3).join(', ')}${resume.skills.length > 3 ? '...' : ''}</td>
                    <td>${resume.experience_years} years</td>
                    <td>${resume.quality_score.toFixed(2)}</td>
                    <td><span class="status-badge ${statusClass}">${status}</span></td>
                    <td>
                        <button class="btn-small" onclick="viewCandidate('${resume.email}')">View</button>
                        <button class="btn-small" onclick="contactCandidate('${resume.email}')">Contact</button>
                    </td>
                </tr>
            `;
        });
        
        tbody.innerHTML = html;
    }

    filterCandidates(searchTerm) {
        const rows = document.querySelectorAll('#candidatesTableBody tr');
        
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            const matches = text.includes(searchTerm.toLowerCase());
            row.style.display = matches ? '' : 'none';
        });
    }

    updateCharts() {
        if (this.charts.skills) {
            const skillCounts = this.getSkillCounts();
            this.charts.skills.data.labels = Object.keys(skillCounts).slice(0, 6);
            this.charts.skills.data.datasets[0].data = Object.values(skillCounts).slice(0, 6);
            this.charts.skills.update();
        }
    }

    addActivity(type, message) {
        const activityList = document.getElementById('activityList');
        const activityItem = document.createElement('div');
        activityItem.className = 'activity-item';
        
        const iconClass = type === 'success' ? 'fa-check' : 
                         type === 'info' ? 'fa-search' : 'fa-exclamation-triangle';
        
        activityItem.innerHTML = `
            <div class="activity-icon ${type}">
                <i class="fas ${iconClass}"></i>
            </div>
            <div class="activity-content">
                <p><strong>${message}</strong></p>
                <span class="activity-time">Just now</span>
            </div>
        `;
        
        activityList.insertBefore(activityItem, activityList.firstChild);
        
        // Keep only last 5 activities
        while (activityList.children.length > 5) {
            activityList.removeChild(activityList.lastChild);
        }
    }

    showLoading() {
        document.getElementById('loadingOverlay').style.display = 'flex';
    }

    hideLoading() {
        document.getElementById('loadingOverlay').style.display = 'none';
    }

    showNotification(message, type) {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 100px;
            right: 20px;
            padding: 1rem 2rem;
            background: var(--${type === 'success' ? 'success' : type === 'error' ? 'error' : 'info'}-color);
            color: white;
            border-radius: 8px;
            z-index: 10000;
            animation: slideIn 0.3s ease;
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }

    refreshData() {
        this.showLoading();
        setTimeout(() => {
            this.hideLoading();
            this.updateMetrics();
            this.updateCharts();
            this.showNotification('✅ Data refreshed successfully!', 'success');
        }, 1000);
    }
}

// Global functions
function showSection(sectionId) {
    dashboard.showSection(sectionId);
}

function uploadResumes() {
    dashboard.selectFiles();
}

function findCandidates() {
    dashboard.findCandidates();
}

function sendQuery(query) {
    dashboard.sendQuery(query);
}

function sendChatMessage() {
    dashboard.sendChatMessage();
}

function handleChatEnter(event) {
    if (event.key === 'Enter') {
        dashboard.sendChatMessage();
    }
}

function showAnalyticsTab(tabName) {
    dashboard.showAnalyticsTab(tabName);
}

function refreshData() {
    dashboard.refreshData();
}

function contactCandidate(email) {
    dashboard.showNotification(`📧 Contact initiated with ${email}`, 'info');
}

function shortlistCandidate(email) {
    dashboard.showNotification(`⭐ ${email} added to shortlist`, 'success');
}

function viewCandidate(email) {
    dashboard.showNotification(`👁️ Viewing profile for ${email}`, 'info');
}

// Initialize dashboard when page loads
let dashboard;
document.addEventListener('DOMContentLoaded', () => {
    dashboard = new ResumeScreeningDashboard();
});

// Add some additional CSS for dynamic elements
const additionalCSS = `
.candidate-card {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 15px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.3s ease;
}

.candidate-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
}

.candidate-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
}

.score-badge {
    background: var(--gradient);
    color: white;
    padding: 0.5rem 1rem;
    border-radius: 20px;
    font-weight: 600;
}

.candidate-details {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1rem;
    margin-bottom: 1rem;
}

.detail-group {
    background: rgba(255, 255, 255, 0.05);
    padding: 1rem;
    border-radius: 8px;
}

.candidate-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 1rem;
    border-top: 1px solid var(--border-color);
}

.bias-warning {
    color: var(--warning-color);
    font-size: 0.9rem;
}

.bias-ok {
    color: var(--success-color);
    font-size: 0.9rem;
}

.candidate-actions {
    display: flex;
    gap: 0.5rem;
}

.btn-action {
    padding: 0.5rem 1rem;
    background: var(--primary-color);
    color: white;
    border: none;
    border-radius: 20px;
    cursor: pointer;
    font-size: 0.9rem;
    transition: all 0.3s ease;
}

.btn-action:hover {
    background: var(--secondary-color);
    transform: translateY(-1px);
}

.btn-small {
    padding: 0.25rem 0.75rem;
    background: var(--primary-color);
    color: white;
    border: none;
    border-radius: 15px;
    cursor: pointer;
    font-size: 0.8rem;
    margin-right: 0.5rem;
}

.status-badge {
    padding: 0.25rem 0.75rem;
    border-radius: 15px;
    font-size: 0.8rem;
    font-weight: 600;
}

.status-badge.success {
    background: rgba(76, 175, 80, 0.2);
    color: var(--success-color);
}

.status-badge.info {
    background: rgba(33, 150, 243, 0.2);
    color: var(--info-color);
}

.status-badge.warning {
    background: rgba(255, 152, 0, 0.2);
    color: var(--warning-color);
}
`;

// Inject additional CSS
const style = document.createElement('style');
style.textContent = additionalCSS;
document.head.appendChild(style);