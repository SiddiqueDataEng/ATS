import re
import os
import PyPDF2
import docx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
import numpy as np
from collections import Counter
import json

class ATSEngine:
    def __init__(self):
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
        
        from nltk.corpus import stopwords
        from nltk.tokenize import word_tokenize
        
        self.stop_words = set(stopwords.words('english'))
        self.skills_keywords = self._load_skills_database()
    
    def _load_skills_database(self):
        """Load common technical skills and keywords"""
        return {
            'programming': ['python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift'],
            'web': ['html', 'css', 'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'spring'],
            'database': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'oracle', 'sqlite'],
            'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform'],
            'data': ['pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'tableau', 'power bi'],
            'tools': ['git', 'jenkins', 'jira', 'confluence', 'slack', 'trello'],
            'soft_skills': ['leadership', 'communication', 'teamwork', 'problem solving', 'analytical', 'creative']
        }
    
    def extract_text(self, file_path):
        """Extract text from various file formats"""
        try:
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension == '.pdf':
                return self._extract_pdf_text(file_path)
            elif file_extension in ['.doc', '.docx']:
                return self._extract_docx_text(file_path)
            elif file_extension == '.txt':
                with open(file_path, 'r', encoding='utf-8') as file:
                    return file.read()
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
        
        except Exception as e:
            print(f"Error extracting text from {file_path}: {str(e)}")
            return ""
    
    def _extract_pdf_text(self, file_path):
        """Extract text from PDF files"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error reading PDF: {str(e)}")
        return text
    
    def _extract_docx_text(self, file_path):
        """Extract text from DOCX files"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error reading DOCX: {str(e)}")
            return ""
    
    def preprocess_text(self, text):
        """Clean and preprocess text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-zA-Z0-9\s\+\#\.]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def extract_skills(self, text):
        """Extract skills from text"""
        text_lower = text.lower()
        found_skills = []
        
        for category, skills in self.skills_keywords.items():
            for skill in skills:
                if skill.lower() in text_lower:
                    found_skills.append(skill)
        
        return found_skills
    
    def extract_experience_years(self, text):
        """Enhanced experience extraction with better patterns and entity recognition"""
        text_lower = text.lower()
        
        # Comprehensive experience patterns
        experience_patterns = [
            # Direct experience statements
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?(?:total\s*)?experience',
            r'(\d+(?:\.\d+)?)\+?\s*yrs?\s*(?:of\s*)?(?:total\s*)?experience',
            r'experience\s*(?:of\s*)?(\d+(?:\.\d+)?)\+?\s*years?',
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?(?:work\s*)?experience',
            
            # Professional experience
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?professional\s*experience',
            r'professional\s*experience\s*(?:of\s*)?(\d+(?:\.\d+)?)\+?\s*years?',
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*in\s*(?:the\s*)?(?:software\s*)?(?:industry|field)',
            
            # Career/working experience
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?(?:working|career)\s*experience',
            r'(?:working|career)\s*experience\s*(?:of\s*)?(\d+(?:\.\d+)?)\+?\s*years?',
            
            # Industry specific
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*in\s*(?:software|development|programming|it|tech)',
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:as\s*)?(?:a\s*)?(?:software\s*)?(?:developer|engineer|programmer)',
            
            # Experience with technologies
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?(?:hands-on\s*)?experience\s*(?:with|in|using)',
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?(?:practical\s*)?experience',
            
            # Work history patterns
            r'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?work\s*(?:history|background)',
            r'over\s*(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?experience',
            r'more\s*than\s*(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?experience',
            
            # Range patterns (take the higher number)
            r'(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*years?\s*(?:of\s*)?experience',
            r'between\s*(\d+(?:\.\d+)?)\s*(?:and|to)\s*(\d+(?:\.\d+)?)\s*years?',
        ]
        
        all_years = []
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if isinstance(match, tuple):
                    # Handle range patterns - take the maximum
                    years_in_match = [float(y) for y in match if y]
                    if years_in_match:
                        all_years.append(max(years_in_match))
                else:
                    try:
                        all_years.append(float(match))
                    except ValueError:
                        continue
        
        return max(all_years) if all_years else 0
    
    def extract_relevant_experience(self, text, job_skills):
        """Extract experience relevant to specific skills/technologies"""
        text_lower = text.lower()
        relevant_experiences = {}
        
        # Create skill-specific experience patterns
        for skill in job_skills:
            skill_lower = skill.lower()
            skill_patterns = [
                rf'(\d+(?:\.\d+)?)\+?\s*years?\s*(?:of\s*)?(?:experience\s*)?(?:with|in|using|of)\s*{re.escape(skill_lower)}',
                rf'{re.escape(skill_lower)}\s*(?:for|since|\()\s*(\d+(?:\.\d+)?)\+?\s*years?',
                rf'(\d+(?:\.\d+)?)\+?\s*years?\s*{re.escape(skill_lower)}',
                rf'{re.escape(skill_lower)}\s*.*?(\d+(?:\.\d+)?)\+?\s*years?',
                rf'(\d+(?:\.\d+)?)\+?\s*years?\s*.*?{re.escape(skill_lower)}',
            ]
            
            skill_years = []
            for pattern in skill_patterns:
                matches = re.findall(pattern, text_lower)
                for match in matches:
                    try:
                        skill_years.append(float(match))
                    except (ValueError, TypeError):
                        continue
            
            if skill_years:
                relevant_experiences[skill] = max(skill_years)
        
        return relevant_experiences
    
    def extract_work_history_dates(self, text):
        """Extract work history and calculate total experience from dates"""
        text_lower = text.lower()
        
        # Date patterns for work history
        date_patterns = [
            # Month Year - Month Year format
            r'(\w+)\s*(\d{4})\s*[-–—]\s*(\w+)\s*(\d{4})',
            r'(\d{1,2})/(\d{4})\s*[-–—]\s*(\d{1,2})/(\d{4})',
            r'(\d{4})\s*[-–—]\s*(\d{4})',
            # Present/Current patterns
            r'(\w+)\s*(\d{4})\s*[-–—]\s*(?:present|current|now)',
            r'(\d{4})\s*[-–—]\s*(?:present|current|now)',
        ]
        
        work_periods = []
        current_year = 2024  # Update this as needed
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                try:
                    if len(match) == 4:  # Month Year - Month Year
                        start_year = int(match[1])
                        end_year = int(match[3]) if match[3].isdigit() else current_year
                    elif len(match) == 2:  # Year - Year or Year - Present
                        start_year = int(match[0])
                        end_year = int(match[1]) if match[1].isdigit() else current_year
                    else:
                        continue
                    
                    if start_year <= end_year and start_year >= 1990:  # Reasonable year range
                        work_periods.append(end_year - start_year)
                except (ValueError, IndexError):
                    continue
        
        return sum(work_periods) if work_periods else 0
    
    def calculate_similarity_score(self, job_desc, cv_text):
        """Calculate similarity between job description and CV using TF-IDF"""
        # Preprocess texts
        job_processed = self.preprocess_text(job_desc)
        cv_processed = self.preprocess_text(cv_text)
        
        # Create TF-IDF vectors
        vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        try:
            tfidf_matrix = vectorizer.fit_transform([job_processed, cv_processed])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return similarity
        except:
            return 0.0
    
    def calculate_skills_match(self, job_skills, cv_skills):
        """Calculate skills matching percentage"""
        if not job_skills:
            return 0.0
        
        job_skills_set = set([skill.lower() for skill in job_skills])
        cv_skills_set = set([skill.lower() for skill in cv_skills])
        
        matched_skills = job_skills_set.intersection(cv_skills_set)
        return len(matched_skills) / len(job_skills_set) if job_skills_set else 0.0
    
    def rank_candidates(self, job_description, cv_data):
        """Main function to rank candidates"""
        job_skills = self.extract_skills(job_description)
        job_experience = self.extract_experience_years(job_description)
        
        results = []
        
        for cv in cv_data:
            cv_text = cv['text']
            cv_skills = self.extract_skills(cv_text)
            
            # Enhanced experience extraction
            cv_total_experience = self.extract_experience_years(cv_text)
            cv_work_history_experience = self.extract_work_history_dates(cv_text)
            cv_relevant_experience = self.extract_relevant_experience(cv_text, job_skills)
            
            # Use the maximum of different experience extraction methods
            cv_experience = max(cv_total_experience, cv_work_history_experience)
            
            # Calculate relevant experience score
            relevant_exp_years = 0
            if cv_relevant_experience:
                relevant_exp_years = max(cv_relevant_experience.values())
                # If we have relevant experience, use it as a bonus
                cv_experience = max(cv_experience, relevant_exp_years)
            
            # Calculate various scores
            similarity_score = self.calculate_similarity_score(job_description, cv_text)
            skills_match = self.calculate_skills_match(job_skills, cv_skills)
            
            # Enhanced experience scoring
            if job_experience > 0:
                experience_score = min(cv_experience / job_experience, 1.0)
                # Bonus for relevant experience
                if relevant_exp_years > 0:
                    relevant_bonus = min(relevant_exp_years / job_experience * 0.2, 0.2)
                    experience_score = min(experience_score + relevant_bonus, 1.0)
            else:
                experience_score = 0.6 if cv_experience > 0 else 0.3
            
            # Calculate overall score (weighted average)
            overall_score = (
                similarity_score * 0.4 +
                skills_match * 0.4 +
                experience_score * 0.2
            )
            
            # Create detailed analysis
            matched_skills = list(set([skill.lower() for skill in job_skills]).intersection(
                set([skill.lower() for skill in cv_skills])
            ))
            
            missing_skills = list(set([skill.lower() for skill in job_skills]) - 
                                set([skill.lower() for skill in cv_skills]))
            
            result = {
                'filename': cv['filename'],
                'overall_score': round(overall_score * 100, 2),
                'similarity_score': round(similarity_score * 100, 2),
                'skills_match_percentage': round(skills_match * 100, 2),
                'experience_years': cv_experience,
                'total_experience': cv_total_experience,
                'work_history_experience': cv_work_history_experience,
                'relevant_experience': cv_relevant_experience,
                'relevant_experience_years': relevant_exp_years,
                'required_experience': job_experience,
                'experience_score': round(experience_score * 100, 2),
                'matched_skills': matched_skills,
                'missing_skills': missing_skills,
                'total_skills_found': len(cv_skills),
                'recommendation': self._get_recommendation(overall_score),
                'detailed_analysis': self._generate_detailed_analysis(
                    similarity_score, skills_match, experience_score, 
                    matched_skills, missing_skills, cv_experience, job_experience,
                    cv_relevant_experience
                )
            }
            
            results.append(result)
        
        # Sort by overall score (descending)
        results.sort(key=lambda x: x['overall_score'], reverse=True)
        
        # Add ranking
        for i, result in enumerate(results):
            result['rank'] = i + 1
        
        return results
    
    def _get_recommendation(self, score):
        """Get recommendation based on score"""
        if score >= 0.8:
            return "Excellent Match - Highly Recommended"
        elif score >= 0.6:
            return "Good Match - Recommended"
        elif score >= 0.4:
            return "Fair Match - Consider with reservations"
        else:
            return "Poor Match - Not recommended"
    
    def _generate_detailed_analysis(self, similarity, skills_match, experience, 
                                  matched_skills, missing_skills, cv_exp, job_exp):
        """Generate detailed analysis text"""
        analysis = []
        
        # Similarity analysis
        if similarity >= 0.7:
            analysis.append("Strong content alignment with job requirements.")
        elif similarity >= 0.4:
            analysis.append("Moderate content alignment with job requirements.")
        else:
            analysis.append("Limited content alignment with job requirements.")
        
        # Skills analysis
        if skills_match >= 0.8:
            analysis.append("Excellent skills match.")
        elif skills_match >= 0.5:
            analysis.append("Good skills coverage.")
        else:
            analysis.append("Limited relevant skills identified.")
        
        # Experience analysis
        if cv_exp >= job_exp:
            analysis.append(f"Meets experience requirements ({cv_exp} years).")
        elif cv_exp > 0:
            analysis.append(f"Has {cv_exp} years experience, may need additional training.")
        else:
            analysis.append("Experience level unclear from CV.")
        
        # Skills details
        if matched_skills:
            analysis.append(f"Key matching skills: {', '.join(matched_skills[:5])}.")
        
        if missing_skills:
            analysis.append(f"Missing skills: {', '.join(missing_skills[:3])}.")
        
        return " ".join(analysis)