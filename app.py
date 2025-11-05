from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file, make_response
import os
from werkzeug.utils import secure_filename
from ats_engine import ATSEngine
import json
import pandas as pd
from datetime import datetime
import io

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'cvs'), exist_ok=True)

# Initialize ATS Engine
ats = ATSEngine()

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    try:
        # Handle job description
        job_desc = None
        if 'job_description' in request.files:
            job_file = request.files['job_description']
            if job_file and allowed_file(job_file.filename):
                filename = secure_filename(job_file.filename)
                job_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                job_file.save(job_path)
                job_desc = ats.extract_text(job_path)
        
        # Handle job description text input
        if not job_desc and 'job_text' in request.form:
            job_desc = request.form['job_text']
        
        if not job_desc:
            return jsonify({'error': 'No job description provided'}), 400
        
        # Handle CVs
        cv_files = request.files.getlist('cvs')
        if not cv_files or cv_files[0].filename == '':
            return jsonify({'error': 'No CV files uploaded'}), 400
        
        cv_data = []
        for cv_file in cv_files:
            if cv_file and allowed_file(cv_file.filename):
                filename = secure_filename(cv_file.filename)
                cv_path = os.path.join(app.config['UPLOAD_FOLDER'], 'cvs', filename)
                cv_file.save(cv_path)
                
                cv_text = ats.extract_text(cv_path)
                cv_data.append({
                    'filename': filename,
                    'text': cv_text,
                    'path': cv_path
                })
        
        if not cv_data:
            return jsonify({'error': 'No valid CV files processed'}), 400
        
        # Process and rank CVs
        results = ats.rank_candidates(job_desc, cv_data)
        
        # Store results in session for export functionality
        import json
        from flask import session
        app.secret_key = 'ats_secret_key_2024'  # Add secret key for sessions
        session['last_results'] = results
        session['last_job_desc'] = job_desc
        
        return render_template('results.html', results=results, job_description=job_desc[:500] + '...')
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for programmatic access"""
    try:
        data = request.get_json()
        job_desc = data.get('job_description')
        cvs = data.get('cvs', [])  # List of {'name': str, 'content': str}
        
        if not job_desc or not cvs:
            return jsonify({'error': 'Missing job_description or cvs'}), 400
        
        cv_data = [{'filename': cv['name'], 'text': cv['content']} for cv in cvs]
        results = ats.rank_candidates(job_desc, cv_data)
        
        return jsonify({'results': results})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/export/excel')
def export_excel():
    """Export results to Excel file"""
    try:
        from flask import session
        if 'last_results' not in session:
            return jsonify({'error': 'No results to export'}), 400
        
        results = session['last_results']
        job_desc = session.get('last_job_desc', 'N/A')
        
        # Create Excel file
        output = io.BytesIO()
        
        # Create DataFrame
        df_data = []
        for result in results:
            df_data.append({
                'Rank': result['rank'],
                'Candidate Name': result['filename'],
                'Overall Score (%)': result['overall_score'],
                'Content Similarity (%)': result['similarity_score'],
                'Skills Match (%)': result['skills_match_percentage'],
                'Experience Score (%)': result['experience_score'],
                'Experience Years': result['experience_years'],
                'Required Experience': result['required_experience'],
                'Total Skills Found': result['total_skills_found'],
                'Matched Skills': ', '.join(result['matched_skills']),
                'Missing Skills': ', '.join(result['missing_skills']),
                'Recommendation': result['recommendation'],
                'Detailed Analysis': result['detailed_analysis']
            })
        
        df = pd.DataFrame(df_data)
        
        # Create Excel writer with multiple sheets
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            # Main results sheet
            df.to_excel(writer, sheet_name='Candidate Rankings', index=False)
            
            # Get workbook and worksheet objects
            workbook = writer.book
            worksheet = writer.sheets['Candidate Rankings']
            
            # Add formats
            header_format = workbook.add_format({
                'bold': True,
                'text_wrap': True,
                'valign': 'top',
                'fg_color': '#D7E4BC',
                'border': 1
            })
            
            # Format headers
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)
            
            # Auto-adjust column widths
            for i, col in enumerate(df.columns):
                max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                worksheet.set_column(i, i, min(max_len, 50))
            
            # Add conditional formatting for scores
            worksheet.conditional_format('C2:C1000', {
                'type': '3_color_scale',
                'min_color': '#F8696B',
                'mid_color': '#FFEB9C', 
                'max_color': '#63BE7B'
            })
            
            # Add job description sheet
            job_df = pd.DataFrame({
                'Job Description': [job_desc],
                'Analysis Date': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                'Total Candidates': [len(results)],
                'Excellent Matches (80%+)': [len([r for r in results if r['overall_score'] >= 80])],
                'Good Matches (60-79%)': [len([r for r in results if 60 <= r['overall_score'] < 80])],
                'Fair Matches (40-59%)': [len([r for r in results if 40 <= r['overall_score'] < 60])],
                'Poor Matches (<40%)': [len([r for r in results if r['overall_score'] < 40])]
            })
            job_df.to_excel(writer, sheet_name='Job Analysis', index=False)
        
        output.seek(0)
        
        # Create response
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'ATS_Candidate_Rankings_{timestamp}.xlsx'
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/export/csv')
def export_csv():
    """Export results to CSV file"""
    try:
        from flask import session
        if 'last_results' not in session:
            return jsonify({'error': 'No results to export'}), 400
        
        results = session['last_results']
        
        # Create CSV data
        output = io.StringIO()
        
        # Create DataFrame
        df_data = []
        for result in results:
            df_data.append({
                'Rank': result['rank'],
                'Candidate_Name': result['filename'],
                'Overall_Score_Percent': result['overall_score'],
                'Content_Similarity_Percent': result['similarity_score'],
                'Skills_Match_Percent': result['skills_match_percentage'],
                'Experience_Score_Percent': result['experience_score'],
                'Experience_Years': result['experience_years'],
                'Required_Experience': result['required_experience'],
                'Total_Skills_Found': result['total_skills_found'],
                'Matched_Skills': '; '.join(result['matched_skills']),
                'Missing_Skills': '; '.join(result['missing_skills']),
                'Recommendation': result['recommendation'],
                'Detailed_Analysis': result['detailed_analysis']
            })
        
        df = pd.DataFrame(df_data)
        df.to_csv(output, index=False)
        
        # Create response
        response = make_response(output.getvalue())
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'ATS_Candidate_Rankings_{timestamp}.csv'
        
        response.headers['Content-Disposition'] = f'attachment; filename={filename}'
        response.headers['Content-Type'] = 'text/csv'
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/export/summary')
def export_summary():
    """Export summary statistics to Excel"""
    try:
        from flask import session
        if 'last_results' not in session:
            return jsonify({'error': 'No results to export'}), 400
        
        results = session['last_results']
        job_desc = session.get('last_job_desc', 'N/A')
        
        output = io.BytesIO()
        
        # Create summary statistics
        scores = [r['overall_score'] for r in results]
        skills_matches = [r['skills_match_percentage'] for r in results]
        experience_scores = [r['experience_score'] for r in results]
        
        summary_data = {
            'Metric': [
                'Total Candidates',
                'Average Overall Score',
                'Highest Score',
                'Lowest Score',
                'Average Skills Match',
                'Average Experience Score',
                'Excellent Matches (80%+)',
                'Good Matches (60-79%)',
                'Fair Matches (40-59%)',
                'Poor Matches (<40%)',
                'Analysis Date'
            ],
            'Value': [
                len(results),
                f"{sum(scores)/len(scores):.2f}%",
                f"{max(scores):.2f}%",
                f"{min(scores):.2f}%",
                f"{sum(skills_matches)/len(skills_matches):.2f}%",
                f"{sum(experience_scores)/len(experience_scores):.2f}%",
                len([r for r in results if r['overall_score'] >= 80]),
                len([r for r in results if 60 <= r['overall_score'] < 80]),
                len([r for r in results if 40 <= r['overall_score'] < 60]),
                len([r for r in results if r['overall_score'] < 40]),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ]
        }
        
        summary_df = pd.DataFrame(summary_data)
        
        # Top candidates summary
        top_candidates = results[:5]  # Top 5
        top_data = []
        for i, candidate in enumerate(top_candidates, 1):
            top_data.append({
                'Rank': i,
                'Name': candidate['filename'],
                'Score': f"{candidate['overall_score']:.2f}%",
                'Skills Match': f"{candidate['skills_match_percentage']:.2f}%",
                'Recommendation': candidate['recommendation']
            })
        
        top_df = pd.DataFrame(top_data)
        
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            summary_df.to_excel(writer, sheet_name='Summary Statistics', index=False)
            top_df.to_excel(writer, sheet_name='Top Candidates', index=False)
            
            # Format the sheets
            workbook = writer.book
            
            # Summary sheet formatting
            summary_sheet = writer.sheets['Summary Statistics']
            header_format = workbook.add_format({'bold': True, 'fg_color': '#D7E4BC'})
            
            for col_num, value in enumerate(summary_df.columns.values):
                summary_sheet.write(0, col_num, value, header_format)
                summary_sheet.set_column(col_num, col_num, 25)
            
            # Top candidates sheet formatting
            top_sheet = writer.sheets['Top Candidates']
            for col_num, value in enumerate(top_df.columns.values):
                top_sheet.write(0, col_num, value, header_format)
                top_sheet.set_column(col_num, col_num, 20)
        
        output.seek(0)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'ATS_Summary_Report_{timestamp}.xlsx'
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.secret_key = 'ats_secret_key_2024'  # Required for sessions
    app.run(debug=True, host='0.0.0.0', port=5000)