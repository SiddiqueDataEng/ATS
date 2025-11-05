#!/usr/bin/env python3
"""
Test script for ATS system
Tests the core functionality with sample data
"""

from ats_engine import ATSEngine
import os

def test_ats_engine():
    """Test the ATS engine with sample data"""
    print("🧪 Testing ATS Engine")
    print("=" * 40)
    
    # Initialize ATS engine
    ats = ATSEngine()
    
    # Sample job description
    job_description = """
    We are looking for a Senior Python Developer with 5+ years of experience.
    
    Required Skills:
    - Python programming
    - Django or Flask framework
    - SQL databases (PostgreSQL, MySQL)
    - REST API development
    - Git version control
    - AWS cloud services
    - Docker containerization
    
    Preferred Skills:
    - React.js frontend development
    - Machine learning experience
    - Agile methodology
    - Leadership experience
    
    The candidate should have strong problem-solving skills and excellent communication abilities.
    Experience with microservices architecture is a plus.
    """
    
    # Sample CVs
    sample_cvs = [
        {
            'filename': 'john_doe.txt',
            'text': """
            John Doe
            Senior Software Engineer
            
            Experience: 6 years in software development
            
            Technical Skills:
            - Python (5 years)
            - Django framework (4 years)
            - PostgreSQL database
            - REST API development
            - Git, GitHub
            - AWS (EC2, S3, RDS)
            - Docker and Kubernetes
            - React.js (2 years)
            
            Professional Experience:
            - Led a team of 4 developers
            - Built microservices architecture
            - Developed machine learning models
            - Strong communication and leadership skills
            
            Education: BS Computer Science
            """
        },
        {
            'filename': 'jane_smith.txt', 
            'text': """
            Jane Smith
            Python Developer
            
            Experience: 3 years in web development
            
            Skills:
            - Python programming
            - Flask framework
            - MySQL database
            - HTML, CSS, JavaScript
            - Git version control
            - Basic AWS knowledge
            
            Experience:
            - Developed web applications using Flask
            - Created REST APIs
            - Database design and optimization
            - Team collaboration
            
            Education: BS Information Technology
            """
        },
        {
            'filename': 'mike_johnson.txt',
            'text': """
            Mike Johnson
            Full Stack Developer
            
            Experience: 2 years
            
            Technical Skills:
            - JavaScript, Node.js
            - React.js, Angular
            - MongoDB, Firebase
            - HTML, CSS, Bootstrap
            - Git, GitHub
            
            Experience:
            - Frontend development with React
            - Backend APIs with Node.js
            - Database management
            - Agile development
            
            Education: Bootcamp Graduate
            """
        }
    ]
    
    print("📋 Job Description:")
    print(job_description[:200] + "...")
    print(f"\n👥 Analyzing {len(sample_cvs)} candidates...")
    
    # Analyze candidates
    results = ats.rank_candidates(job_description, sample_cvs)
    
    print("\n🏆 RESULTS:")
    print("=" * 60)
    
    for i, result in enumerate(results, 1):
        print(f"\n#{i} - {result['filename']}")
        print(f"Overall Score: {result['overall_score']}%")
        print(f"Content Similarity: {result['similarity_score']}%")
        print(f"Skills Match: {result['skills_match_percentage']}%")
        print(f"Experience: {result['experience_years']} years (Score: {result['experience_score']}%)")
        print(f"Recommendation: {result['recommendation']}")
        
        if result['matched_skills']:
            print(f"Matched Skills: {', '.join(result['matched_skills'][:5])}")
        
        if result['missing_skills']:
            print(f"Missing Skills: {', '.join(result['missing_skills'][:3])}")
        
        print(f"Analysis: {result['detailed_analysis'][:100]}...")
        print("-" * 60)
    
    return results

def test_file_extraction():
    """Test file extraction capabilities"""
    print("\n📄 Testing File Extraction")
    print("=" * 40)
    
    ats = ATSEngine()
    
    # Test with existing files in the workspace
    test_files = []
    
    # Check for existing PDF files
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.pdf'):
                test_files.append(os.path.join(root, file))
                if len(test_files) >= 2:  # Test with first 2 PDFs found
                    break
        if len(test_files) >= 2:
            break
    
    if test_files:
        print(f"Found {len(test_files)} PDF files to test:")
        for file_path in test_files:
            print(f"📁 Testing: {file_path}")
            try:
                text = ats.extract_text(file_path)
                if text:
                    print(f"✓ Extracted {len(text)} characters")
                    print(f"Preview: {text[:100]}...")
                else:
                    print("⚠️ No text extracted")
            except Exception as e:
                print(f"✗ Error: {str(e)}")
            print()
    else:
        print("No PDF files found in workspace for testing")
    
    # Test skills extraction
    print("\n🔍 Testing Skills Extraction")
    sample_text = "I have 5 years experience with Python, Django, PostgreSQL, AWS, and Docker. I also know React.js and machine learning."
    skills = ats.extract_skills(sample_text)
    print(f"Sample text: {sample_text}")
    print(f"Extracted skills: {skills}")
    
    # Test experience extraction
    experience = ats.extract_experience_years(sample_text)
    print(f"Extracted experience: {experience} years")

def main():
    """Run all tests"""
    print("🚀 ATS System Test Suite")
    print("=" * 50)
    
    try:
        # Test core engine
        results = test_ats_engine()
        
        # Test file extraction
        test_file_extraction()
        
        print("\n✅ All tests completed successfully!")
        print(f"Best candidate: {results[0]['filename']} ({results[0]['overall_score']}%)")
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()