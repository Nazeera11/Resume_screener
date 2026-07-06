from flask import Flask, request, jsonify, render_template
import os
import re
import pdfplumber
import docx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import spacy

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max

# Load spaCy English model
nlp = spacy.load("en_core_web_sm")

# ─────────────────────────────────────────────
# TEXT EXTRACTION
# ─────────────────────────────────────────────

def extract_text_from_pdf(filepath):
    text = ""
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def extract_text_from_docx(filepath):
    doc = docx.Document(filepath)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_text(filepath):
    ext = filepath.rsplit('.', 1)[-1].lower()
    if ext == 'pdf':
        return extract_text_from_pdf(filepath)
    elif ext == 'docx':
        return extract_text_from_docx(filepath)
    elif ext == 'txt':
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    return ""

# ─────────────────────────────────────────────
# NLP ANALYSIS
# ─────────────────────────────────────────────

def extract_keywords(text):
    doc = nlp(text.lower())
    keywords = set()
    for token in doc:
        if not token.is_stop and not token.is_punct and len(token.text) > 2:
            keywords.add(token.lemma_)
    return keywords

def calculate_match_score(resume_text, jd_text):
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
    score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return round(score * 100, 2)

def find_matched_keywords(resume_text, jd_text):
    resume_kw = extract_keywords(resume_text)
    jd_kw = extract_keywords(jd_text)
    matched = resume_kw & jd_kw
    missing = jd_kw - resume_kw
    return list(matched)[:20], list(missing)[:20]

def extract_skills(text):
    skill_list = [
        "python", "java", "javascript", "c++", "c", "sql", "mysql", "html", "css",
        "react", "node", "flask", "django", "machine learning", "deep learning",
        "nlp", "data analysis", "pandas", "numpy", "scikit-learn", "tensorflow",
        "keras", "aws", "azure", "docker", "git", "linux", "excel", "power bi",
        "tableau", "communication", "teamwork", "leadership", "problem solving"
    ]
    found = []
    text_lower = text.lower()
    for skill in skill_list:
        if skill in text_lower:
            found.append(skill.title())
    return found

def extract_contact(text):
    email = re.findall(r'[\w.-]+@[\w.-]+\.\w+', text)
    phone = re.findall(r'[\+\d][\d\s\-]{9,14}', text)
    return {
        "email": email[0] if email else "Not found",
        "phone": phone[0].strip() if phone else "Not found"
    }

def get_rating(score):
    if score >= 75:
        return "Excellent Match ✅", "#22c55e"
    elif score >= 50:
        return "Good Match 👍", "#f59e0b"
    elif score >= 30:
        return "Moderate Match ⚠️", "#f97316"
    else:
        return "Low Match ❌", "#ef4444"

def generate_suggestions(missing_keywords, score):
    tips = []
    if score < 50:
        tips.append("Your resume needs more alignment with the job description.")
    if missing_keywords:
        tips.append(f"Add these missing keywords: {', '.join(missing_keywords[:8])}")
    tips.append("Use more action verbs: Developed, Implemented, Collaborated, Designed.")
    tips.append("Quantify achievements (e.g., 'Reduced errors by 30%').")
    if score < 30:
        tips.append("Consider rewriting your summary to match the job role.")
    return tips

# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return jsonify({'error': 'No resume file uploaded'}), 400

    resume_file = request.files['resume']
    jd_text = request.form.get('jd_text', '').strip()

    if not jd_text:
        return jsonify({'error': 'Job description is required'}), 400

    filename = resume_file.filename
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    resume_file.save(filepath)

    resume_text = extract_text(filepath)
    os.remove(filepath)  # Clean up after reading

    if not resume_text:
        return jsonify({'error': 'Could not read resume. Use PDF, DOCX, or TXT.'}), 400

    score = calculate_match_score(resume_text, jd_text)
    matched_kw, missing_kw = find_matched_keywords(resume_text, jd_text)
    skills = extract_skills(resume_text)
    contact = extract_contact(resume_text)
    rating_text, rating_color = get_rating(score)
    suggestions = generate_suggestions(missing_kw, score)

    return jsonify({
        'score': score,
        'rating': rating_text,
        'rating_color': rating_color,
        'matched_keywords': matched_kw,
        'missing_keywords': missing_kw,
        'skills_found': skills,
        'contact': contact,
        'suggestions': suggestions,
        'resume_length': len(resume_text.split())
    })

if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    app.run(debug=True)
