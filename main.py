#!/usr/bin/env python3
import os
import json
from pathlib import Path
from advanced_resume_parser import AdvancedResumeParser
from advanced_job_matcher import AdvancedJobMatcher
from advanced_resume_chatbot import AdvancedResumeChatbot

class ResumeScreeningCLI:
    def __init__(self):
        self.parser = AdvancedResumeParser()
        self.matcher = AdvancedJobMatcher()
        self.chatbot = None
        self.resumes = []
        self.data_file = "resume_database.json"
        
        # Load existing data
        self.load_data()
    
    def load_data(self):
        """Load existing resume data"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    self.resumes = json.load(f)
                
                if self.resumes:
                    self.matcher.add_resumes(self.resumes)
                    self.chatbot = AdvancedResumeChatbot(self.resumes)
                    print(f"✅ Loaded {len(self.resumes)} resumes from database")
            except:
                print("⚠️ Could not load existing data")
    
    def save_data(self):
        """Save resume data"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.resumes, f, indent=2)
            print(f"💾 Saved {len(self.resumes)} resumes to database")
        except Exception as e:
            print(f"❌ Error saving data: {e}")
    
    def parse_resumes(self):
        """Parse resumes from a directory"""
        folder_path = input("📁 Enter folder path containing resumes: ").strip()
        
        if not os.path.exists(folder_path):
            print("❌ Folder not found!")
            return
        
        resume_files = []
        for ext in ['*.pdf', '*.docx']:
            resume_files.extend(Path(folder_path).glob(ext))
        
        if not resume_files:
            print("❌ No PDF or DOCX files found!")
            return
        
        print(f"🔍 Found {len(resume_files)} resume files")
        
        parsed_count = 0
        for file_path in resume_files:
            try:
                print(f"📄 Parsing {file_path.name}...")
                resume_data = self.parser.parse_resume_advanced(str(file_path))
                resume_data['filename'] = file_path.name
                
                self.resumes.append(resume_data)
                parsed_count += 1
                
                # Show key info
                quality = resume_data.get('quality_score', 0)
                skills_count = len(resume_data.get('skills', []))
                bias_count = len(resume_data.get('bias_indicators', {}))
                
                print(f"  ✅ Quality: {quality:.2f} | Skills: {skills_count} | Bias: {bias_count}")
                
            except Exception as e:
                print(f"  ❌ Error: {e}")
        
        if parsed_count > 0:
            self.matcher.add_resumes(self.resumes)
            self.chatbot = AdvancedResumeChatbot(self.resumes)
            self.save_data()
            print(f"\n🎉 Successfully parsed {parsed_count} resumes!")
        
    def match_job(self):
        """Match resumes to job description"""
        if not self.resumes:
            print("❌ No resumes loaded! Parse resumes first.")
            return
        
        print("\n📋 Enter job description (press Enter twice to finish):")
        job_desc_lines = []
        while True:
            line = input()
            if line == "" and job_desc_lines:
                break
            job_desc_lines.append(line)
        
        job_description = '\n'.join(job_desc_lines)
        
        if not job_description.strip():
            print("❌ Job description cannot be empty!")
            return
        
        # Get required skills
        skills_input = input("\n🔧 Enter required skills (comma-separated, optional): ").strip()
        required_skills = [s.strip() for s in skills_input.split(',') if s.strip()] if skills_input else []
        
        # Get number of candidates
        try:
            top_k = int(input("🔢 Number of top candidates (default 5): ") or "5")
        except:
            top_k = 5
        
        print(f"\n🤖 Analyzing {len(self.resumes)} resumes...")
        
        # Get ranked candidates
        ranked_candidates = self.matcher.rank_candidates_advanced(
            job_description, required_skills, diversity_weight=0.1
        )
        
        print(f"\n🏆 TOP {min(top_k, len(ranked_candidates))} CANDIDATES:")
        print("=" * 80)
        
        for i, candidate in enumerate(ranked_candidates[:top_k], 1):
            resume = candidate['resume']
            
            print(f"\n#{i} - {resume.get('email', 'Unknown')} (Score: {candidate['combined_score']:.3f})")
            print(f"📧 Email: {resume.get('email', 'N/A')}")
            print(f"📞 Phone: {resume.get('phone', 'N/A')}")
            print(f"💼 Experience: {resume.get('experience_years', 0)} years")
            print(f"🎯 Skills: {', '.join(resume.get('skills', [])[:8])}")
            print(f"📊 Quality: {resume.get('quality_score', 0):.2f}")
            
            # Show bias indicators if any
            bias_indicators = resume.get('bias_indicators', {})
            if bias_indicators:
                print(f"⚠️  Bias detected: {list(bias_indicators.keys())}")
            else:
                print("✅ No bias detected")
            
            print("-" * 60)
    
    def chat_with_resumes(self):
        """Interactive chat with resume database"""
        if not self.chatbot:
            print("❌ No resumes loaded! Parse resumes first.")
            return
        
        print("\n💬 RESUME CHAT - Ask questions about your candidates")
        print("Examples:")
        print("  • 'Find Python developers with ML experience'")
        print("  • 'Who has 5+ years experience?'")
        print("  • 'What are the most popular skills?'")
        print("  • Type 'quit' to exit")
        print("-" * 60)
        
        while True:
            query = input("\n🤔 Your question: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                break
            
            if not query:
                continue
            
            print("\n🤖 AI Response:")
            response = self.chatbot.process_advanced_query(query)
            print(response)
            print("-" * 60)
    
    def show_analytics(self):
        """Show basic analytics"""
        if not self.resumes:
            print("❌ No resumes loaded!")
            return
        
        print(f"\n📊 RESUME DATABASE ANALYTICS")
        print("=" * 50)
        
        # Basic stats
        total_resumes = len(self.resumes)
        avg_quality = sum(r.get('quality_score', 0) for r in self.resumes) / total_resumes
        avg_experience = sum(r.get('experience_years', 0) for r in self.resumes) / total_resumes
        
        print(f"📈 Total Resumes: {total_resumes}")
        print(f"📈 Average Quality Score: {avg_quality:.2f}")
        print(f"📈 Average Experience: {avg_experience:.1f} years")
        
        # Bias analysis
        bias_count = sum(1 for r in self.resumes if r.get('bias_indicators', {}))
        print(f"⚖️  Resumes with bias indicators: {bias_count} ({bias_count/total_resumes*100:.1f}%)")
        
        # Top skills
        all_skills = []
        for resume in self.resumes:
            all_skills.extend(resume.get('skills', []))
        
        if all_skills:
            skill_counts = {}
            for skill in all_skills:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
            
            top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            
            print(f"\n🔥 TOP SKILLS:")
            for i, (skill, count) in enumerate(top_skills, 1):
                percentage = (count / total_resumes) * 100
                print(f"  {i}. {skill}: {count} candidates ({percentage:.1f}%)")
    
    def show_menu(self):
        """Show main menu"""
        print("\n" + "="*60)
        print("🤖 AI RESUME SCREENING SYSTEM")
        print("="*60)
        print("1. 📁 Parse Resumes from Folder")
        print("2. 🎯 Match Job Description")
        print("3. 💬 Chat with Resume Database")
        print("4. 📊 Show Analytics")
        print("5. 🗑️  Clear Database")
        print("6. ❌ Exit")
        print("-"*60)
    
    def clear_database(self):
        """Clear all resume data"""
        confirm = input("⚠️ Are you sure you want to clear all data? (yes/no): ").lower()
        if confirm == 'yes':
            self.resumes = []
            self.chatbot = None
            if os.path.exists(self.data_file):
                os.remove(self.data_file)
            print("✅ Database cleared!")
        else:
            print("❌ Operation cancelled")
    
    def run(self):
        """Main application loop"""
        print("🚀 Welcome to Advanced AI Resume Screening System!")
        
        while True:
            self.show_menu()
            
            try:
                choice = input("Choose an option (1-6): ").strip()
                
                if choice == '1':
                    self.parse_resumes()
                elif choice == '2':
                    self.match_job()
                elif choice == '3':
                    self.chat_with_resumes()
                elif choice == '4':
                    self.show_analytics()
                elif choice == '5':
                    self.clear_database()
                elif choice == '6':
                    print("👋 Goodbye!")
                    break
                else:
                    print("❌ Invalid choice! Please select 1-6.")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

if __name__ == "__main__":
    app = ResumeScreeningCLI()
    app.run()