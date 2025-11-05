# AI-Powered ATS (Applicant Tracking System)

A sophisticated Flask-based Applicant Tracking System that uses Natural Language Processing (NLP) to analyze and rank job candidates based on their CVs/resumes against job descriptions.

## Features

### 🤖 AI-Powered Analysis
- **Content Similarity**: Uses TF-IDF vectorization and cosine similarity to match CV content with job descriptions
- **Skills Extraction**: Automatically identifies technical and soft skills from both job descriptions and CVs
- **Experience Analysis**: Extracts and evaluates years of experience mentioned in documents
- **Multi-format Support**: Handles PDF, DOC, DOCX, and TXT files

### 📊 Comprehensive Scoring
- **Overall Match Score**: Weighted combination of similarity, skills, and experience scores
- **Detailed Breakdown**: Individual scores for content similarity, skills match, and experience
- **Skills Analysis**: Shows matched skills, missing skills, and skill gaps
- **Recommendations**: AI-generated recommendations for each candidate

### 🎯 Smart Ranking
- Candidates are automatically ranked from best to worst match
- Color-coded scoring system (Excellent/Good/Fair/Poor)
- Detailed analysis explaining why each candidate scored as they did

## Installation & Setup

### Quick Setup
Run the automated setup script:
```bash
python setup.py
```

### Manual Setup
1. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download NLTK Data**
   ```python
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
   ```

## Usage

### Starting the Application
```bash
# Activate virtual environment first
python app.py
```

The application will be available at `http://localhost:5000`

### Web Interface
1. **Upload Job Description**: Either upload a file or paste text directly
2. **Upload CVs**: Select multiple CV files to analyze
3. **Get Results**: View ranked candidates with detailed analysis

### API Usage
You can also use the REST API endpoint:

```python
import requests

# Prepare data
data = {
    "job_description": "Python developer with 3+ years experience...",
    "cvs": [
        {"name": "candidate1.pdf", "content": "CV content here..."},
        {"name": "candidate2.pdf", "content": "CV content here..."}
    ]
}

# Make request
response = requests.post("http://localhost:5000/api/analyze", json=data)
results = response.json()
```

## How It Works

### 1. Text Extraction
- **PDF Files**: Uses PyPDF2 to extract text from PDF documents
- **Word Documents**: Uses python-docx for DOC/DOCX files
- **Text Files**: Direct text reading with encoding handling

### 2. Text Processing
- Converts text to lowercase and removes special characters
- Removes stop words and normalizes whitespace
- Creates TF-IDF vectors for similarity analysis

### 3. Skills Detection
The system recognizes skills in multiple categories:
- **Programming**: Python, Java, JavaScript, C++, etc.
- **Web Technologies**: React, Angular, Node.js, Django, etc.
- **Databases**: SQL, MongoDB, PostgreSQL, etc.
- **Cloud**: AWS, Azure, Docker, Kubernetes, etc.
- **Data Science**: Pandas, NumPy, TensorFlow, etc.
- **Soft Skills**: Leadership, communication, teamwork, etc.

### 4. Scoring Algorithm
```
Overall Score = (Content Similarity × 0.4) + (Skills Match × 0.4) + (Experience Match × 0.2)
```

- **Content Similarity**: Cosine similarity between TF-IDF vectors
- **Skills Match**: Percentage of required skills found in CV
- **Experience Match**: Normalized experience years vs. requirements

### 5. Ranking & Recommendations
- Candidates sorted by overall score (highest first)
- Recommendations based on score thresholds:
  - 80%+: Excellent Match - Highly Recommended
  - 60-79%: Good Match - Recommended  
  - 40-59%: Fair Match - Consider with reservations
  - <40%: Poor Match - Not recommended

## File Structure
```
ats-system/
├── app.py                 # Main Flask application
├── ats_engine.py         # Core ATS logic and NLP processing
├── requirements.txt      # Python dependencies
├── setup.py             # Automated setup script
├── templates/           # HTML templates
│   ├── base.html        # Base template
│   ├── index.html       # Upload interface
│   └── results.html     # Results display
└── uploads/             # File upload directory
    └── cvs/            # CV storage
```

## Customization

### Adding New Skills
Edit the `_load_skills_database()` method in `ats_engine.py`:

```python
def _load_skills_database(self):
    return {
        'programming': ['python', 'java', 'your_skill'],
        'your_category': ['skill1', 'skill2'],
        # Add more categories and skills
    }
```

### Adjusting Scoring Weights
Modify the scoring formula in `rank_candidates()`:

```python
overall_score = (
    similarity_score * 0.4 +    # Content similarity weight
    skills_match * 0.4 +        # Skills match weight  
    experience_score * 0.2      # Experience weight
)
```

### Custom File Formats
Add support for new file types in `extract_text()` method.

## Troubleshooting

### Common Issues

1. **NLTK Data Missing**
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
   ```

2. **File Upload Errors**
   - Check file size (max 16MB)
   - Ensure supported formats (PDF, DOC, DOCX, TXT)
   - Verify file permissions

3. **PDF Reading Issues**
   - Some PDFs may have text as images (OCR needed)
   - Try converting to text format first

4. **Memory Issues with Large Files**
   - Reduce file sizes or implement chunking
   - Increase system memory allocation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Future Enhancements

- [ ] OCR support for image-based PDFs
- [ ] Machine learning model training on historical data
- [ ] Integration with job boards and HR systems
- [ ] Advanced analytics and reporting
- [ ] Multi-language support
- [ ] Real-time collaboration features