# 🔍 AI Resume Screener — Setup Guide

## 📁 Folder Structure
```
resume-screener/
│
├── app.py                  ← Flask backend (main logic)
├── requirements.txt        ← Python packages to install
├── README.md               ← This file
│
├── templates/
│   └── index.html          ← Frontend (UI)
│
└── uploads/                ← Temp folder (auto created)
```

---

## ✅ STEP 1 — Install Python
- Download Python 3.10+ from https://python.org/downloads
- During install: ✅ CHECK "Add Python to PATH"
- Verify: open Command Prompt → type `python --version`

---

## ✅ STEP 2 — Open Project Folder
- Extract/copy the resume-screener folder anywhere (e.g., Desktop)
- Open Command Prompt (Windows) or Terminal (Mac/Linux)
- Type: `cd Desktop/resume-screener`

---

## ✅ STEP 3 — Create Virtual Environment
```bash
python -m venv venv
```
Then activate it:
- Windows:  `venv\Scripts\activate`
- Mac/Linux: `source venv/bin/activate`

You'll see (venv) appear in your terminal — that means it worked.

---

## ✅ STEP 4 — Install Libraries
```bash
pip install -r requirements.txt
```
This installs Flask, pdfplumber, python-docx, scikit-learn, and spacy.

---

## ✅ STEP 5 — Download spaCy Language Model
```bash
python -m spacy download en_core_web_sm
```
This downloads the English NLP model (required for keyword extraction).

---

## ✅ STEP 6 — Run the App
```bash
python app.py
```
You should see:
```
* Running on http://127.0.0.1:5000
```

---

## ✅ STEP 7 — Open in Browser
- Open any browser
- Go to: http://127.0.0.1:5000
- Upload your resume (PDF/DOCX/TXT)
- Paste a job description
- Click "Analyze Match"
- See your score, keywords, and suggestions!

---

## 🛑 To Stop the App
Press `Ctrl + C` in terminal

## 🔁 To Run Again Later
```bash
cd Desktop/resume-screener
venv\Scripts\activate       ← (Windows) or: source venv/bin/activate
python app.py
```

---

## ⚠️ Common Errors & Fixes

| Error | Fix |
|-------|-----|
| `python not found` | Re-install Python, check "Add to PATH" |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| `spacy model not found` | Run `python -m spacy download en_core_web_sm` |
| `Port already in use` | Change port in app.py: `app.run(port=5001)` |
| Resume shows 0 words | Use PDF with selectable text, not scanned image |
