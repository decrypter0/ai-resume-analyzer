"""
AI Resume Analyzer - Core Resume Analysis Engine
Analyzes resumes and extracts key information using NLP and regex patterns
"""
import re
from collections import Counter
from typing import Dict, List, Tuple, Any
import json

class ResumeAnalyzer:
    """Main resume analyzer class"""
    
    # Common skills database
    SKILLS_DB = {
        'programming': ['python', 'javascript', 'java', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'kotlin'],
        'web': ['html', 'css', 'react', 'vue', 'angular', 'node.js', 'express', 'django', 'flask', 'fastapi'],
        'database': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'dynamodb'],
        'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins'],
        'data': ['pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'spark', 'hadoop'],
        'tools': ['git', 'linux', 'unix', 'jira', 'confluence', 'slack', 'figma', 'postman'],
    }
    
    # Common job titles
    JOB_TITLES = {
        'developer': ['developer', 'engineer', 'programmer', 'coder'],
        'data_scientist': ['data scientist', 'data analyst', 'ml engineer', 'machine learning'],
        'devops': ['devops', 'sre', 'infrastructure'],
        'designer': ['designer', 'ux', 'ui', 'graphic'],
        'manager': ['manager', 'lead', 'senior', 'director', 'head'],
    }
    
    def __init__(self, resume_text: str):
        """Initialize with resume text"""
        self.resume_text = resume_text.lower()
        self.resume_lines = resume_text.split('\n')
    
    def analyze(self) -> Dict[str, Any]:
        """Perform complete resume analysis"""
        return {
            'contact_info': self._extract_contact_info(),
            'summary': self._extract_summary(),
            'skills': self._extract_skills(),
            'experience': self._extract_experience(),
            'education': self._extract_education(),
            'metrics': self._calculate_metrics(),
            'score': self._calculate_score(),
        }
    
    def _extract_contact_info(self) -> Dict[str, str]:
        """Extract email, phone, location"""
        contact = {}
        
        # Email regex
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(email_pattern, self.resume_text)
        contact['email'] = emails[0] if emails else None
        
        # Phone regex (various formats)
        phone_pattern = r'(?:\+?1[-.]?)?(?:\(?[0-9]{3}\)?[-.]?)?[0-9]{3}[-.]?[0-9]{4}'
        phones = re.findall(phone_pattern, self.resume_text)
        contact['phone'] = phones[0] if phones else None
        
        # LinkedIn
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        linkedin = re.findall(linkedin_pattern, self.resume_text)
        contact['linkedin'] = linkedin[0] if linkedin else None
        
        # GitHub
        github_pattern = r'github\.com/[\w-]+'
        github = re.findall(github_pattern, self.resume_text)
        contact['github'] = github[0] if github else None
        
        return contact
    
    def _extract_summary(self) -> str:
        """Extract professional summary"""
        summary_keywords = ['summary', 'objective', 'about', 'profile']
        
        for i, line in enumerate(self.resume_lines):
            if any(keyword in line.lower() for keyword in summary_keywords):
                # Get next 3 lines as summary
                summary_lines = self.resume_lines[i+1:i+4]
                summary = ' '.join([l.strip() for l in summary_lines if l.strip()])
                return summary[:200] if summary else None
        
        return None
    
    def _extract_skills(self) -> Dict[str, List[str]]:
        """Extract technical skills"""
        found_skills = {}
        
        for category, skills in self.SKILLS_DB.items():
            found = []
            for skill in skills:
                # Count occurrences of skill
                if re.search(r'\b' + skill + r'\b', self.resume_text):
                    found.append(skill)
            
            if found:
                found_skills[category] = found
        
        # Calculate skill proficiency based on mentions
        total_mentions = sum(len(v) for v in found_skills.values())
        proficiency = 'beginner' if total_mentions < 5 else 'intermediate' if total_mentions < 15 else 'advanced'
        
        found_skills['proficiency_level'] = proficiency
        found_skills['total_skills'] = sum(len(v) for v in found_skills.values() if v != 'proficiency_level')
        
        return found_skills
    
    def _extract_experience(self) -> Dict[str, Any]:
        """Extract work experience"""
        exp_keywords = ['experience', 'work history', 'employment']
        years_pattern = r'(\d{1,2})\+?\s*(?:years?|yrs?)'
        
        total_years = 0
        companies = []
        positions = []
        
        # Find years of experience
        years_matches = re.findall(years_pattern, self.resume_text)
        if years_matches:
            total_years = max(int(y) for y in years_matches)
        
        # Look for job titles
        for title_category, titles in self.JOB_TITLES.items():
            for title in titles:
                if re.search(r'\b' + title + r'\b', self.resume_text):
                    positions.append(title_category)
        
        # Look for company names (capitalized words)
        company_pattern = r'(?:at|company|worked at)\s+([A-Z][a-zA-Z\s&]+)'
        companies = re.findall(company_pattern, self.resume_text)
        
        return {
            'total_years': total_years,
            'companies': list(set(companies))[:5],  # Top 5
            'positions': list(set(positions)),
            'job_count': len(companies),
        }
    
    def _extract_education(self) -> Dict[str, Any]:
        """Extract education information"""
        edu_keywords = ['degree', 'bachelor', 'master', 'phd', 'diploma', 'certificate', 'university', 'college']
        degrees = []
        
        for line in self.resume_lines:
            if any(keyword in line.lower() for keyword in edu_keywords):
                degrees.append(line.strip())
        
        degree_level = 'unknown'
        if any(word in self.resume_text for word in ['phd', 'doctorate']):
            degree_level = 'phd'
        elif any(word in self.resume_text for word in ['master', 'mba', 'msc']):
            degree_level = 'master'
        elif any(word in self.resume_text for word in ['bachelor', 'b.s', 'b.a']):
            degree_level = 'bachelor'
        elif any(word in self.resume_text for word in ['diploma', 'certificate']):
            degree_level = 'diploma'
        
        return {
            'degree_level': degree_level,
            'institutions': degrees[:3],
            'degree_count': len(degrees),
        }
    
    def _calculate_metrics(self) -> Dict[str, Any]:
        """Calculate resume metrics"""
        word_count = len(self.resume_text.split())
        line_count = len(self.resume_lines)
        
        # Check for common sections
        sections = ['experience', 'education', 'skills', 'projects', 'achievements', 'certifications']
        found_sections = sum(1 for section in sections if section in self.resume_text)
        
        return {
            'word_count': word_count,
            'line_count': line_count,
            'sections_found': found_sections,
            'sections_total': len(sections),
            'avg_section_length': word_count // max(found_sections, 1),
        }
    
    def _calculate_score(self) -> Dict[str, Any]:
        """Calculate overall resume score (0-100)"""
        score = 0
        details = {}
        
        # Contact info (15 points)
        contact = self._extract_contact_info()
        contact_score = sum(1 for v in contact.values() if v) * 4
        score += min(contact_score, 15)
        details['contact_completeness'] = contact_score
        
        # Skills (20 points)
        skills = self._extract_skills()
        skill_score = min(skills.get('total_skills', 0) * 2, 20)
        score += skill_score
        details['technical_skills'] = skill_score
        
        # Experience (25 points)
        experience = self._extract_experience()
        exp_score = min(experience.get('total_years', 0) * 3 + experience.get('job_count', 0) * 2, 25)
        score += exp_score
        details['experience'] = exp_score
        
        # Education (15 points)
        education = self._extract_education()
        edu_score = 0
        if education['degree_level'] == 'phd':
            edu_score = 15
        elif education['degree_level'] == 'master':
            edu_score = 12
        elif education['degree_level'] == 'bachelor':
            edu_score = 10
        elif education['degree_level'] == 'diploma':
            edu_score = 5
        score += edu_score
        details['education'] = edu_score
        
        # Formatting & Metrics (15 points)
        metrics = self._calculate_metrics()
        format_score = 0
        if 300 < metrics['word_count'] < 1000:
            format_score += 5
        if metrics['sections_found'] >= 4:
            format_score += 5
        if metrics['avg_section_length'] > 50:
            format_score += 5
        score += format_score
        details['formatting'] = format_score
        
        # Summary (10 points)
        summary = self._extract_summary()
        if summary:
            score += 10
        details['summary_present'] = 10 if summary else 0
        
        return {
            'total_score': min(score, 100),
            'breakdown': details,
            'grade': self._score_to_grade(score),
            'feedback': self._generate_feedback(score, experience, skills, education),
        }
    
    def _score_to_grade(self, score: int) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _generate_feedback(self, score: int, exp: Dict, skills: Dict, edu: Dict) -> List[str]:
        """Generate actionable feedback"""
        feedback = []
        
        if score < 60:
            feedback.append("Consider adding a professional summary or objective statement.")
        
        if exp.get('total_years', 0) < 1:
            feedback.append("Include any internships, projects, or volunteer experience.")
        
        if skills.get('total_skills', 0) < 5:
            feedback.append("Add more technical skills relevant to your target position.")
        
        if edu['degree_level'] == 'unknown':
            feedback.append("Clearly list your educational background and degrees.")
        
        if not feedback:
            feedback.append("Great resume! Continue to update it with recent achievements.")
        
        return feedback


def score_resume(resume_text: str) -> Dict[str, Any]:
    """Convenience function to score a resume"""
    analyzer = ResumeAnalyzer(resume_text)
    return analyzer.analyze()
