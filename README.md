# 🎯 AI Resume Analyzer

An intelligent resume analyzer powered by **Mistral AI** that reads your resume (PDF or DOCX), provides detailed feedback, compares it with job descriptions, and suggests matching career opportunities.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 **PDF & DOCX Support** | Reads and extracts text from PDF and Word documents |
| 🔍 **Smart Structuring** | AI parses your resume into clean, organized sections |
| 📊 **Deep Analysis** | Scores your resume and gives actionable improvement tips |
| 🎯 **Job Matching** | Compare your resume against any job description |
| 💼 **Career Suggestions** | Get personalized job title and career path recommendations |
| 💾 **Save Reports** | Export results as JSON and Markdown reports |
| 🎨 **Beautiful Terminal UI** | Rich, colorful, interactive terminal interface |

---

## 🚀 Quick Start

### 1. Clone or Download the Project

```bash
# Navigate to the project folder
cd resume_analyzer
```

### 2. Set Up Virtual Environment

```bash
# Run the setup script (Linux/Mac)
chmod +x setup.sh
./setup.sh

# OR manually:
python3 -m venv venv
source venv/bin/activate          # Linux/Mac
# venv\Scripts\activate           # Windows
pip install -r requirements.txt
```

### 3. Configure API Key

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your Mistral API key
# Get your key from: https://console.mistral.ai
nano .env
```

Your `.env` file should look like:
```
MISTRAL_API_KEY=your_actual_api_key_here
```

### 4. Run the Analyzer

```bash
# Make sure venv is activated
source venv/bin/activate

# Start the application
python main.py
```

---

## 📖 Usage Guide

When you launch the app, you'll be guided through:

### Step 1: Load Your Resume
Enter the path to your PDF or DOCX resume file:
```
Path: /home/user/documents/my_resume.pdf
```

### Step 2: AI Structuring
The app automatically extracts and organizes your resume into sections:
- Contact Information
- Professional Summary
- Work Experience
- Education
- Skills (Technical, Soft, Tools)
- Certifications & Projects

### Step 3: Choose Your Analysis

```
═══ WHAT WOULD YOU LIKE TO DO? ═══
[1] 📊 Full Resume Analysis (Feedback + Improvements)
[2] 🎯 Compare with a Job Description
[3] 💼 Get Matching Job Suggestions
[4] 🚀 Do Everything (Analysis + Job Comparison + Suggestions)
[5] 🔄 Analyze a Different Resume
[6] 💾 Save Results to File
[7] ❌ Exit
```

#### Option 1 - Full Resume Analysis
Get a comprehensive review including:
- Overall score (out of 100)
- Strengths and weaknesses
- Specific improvement recommendations
- Content quality assessment
- Format and presentation tips
- Missing elements

#### Option 2 - Job Description Comparison
Paste any job description to get:
- Match score (out of 100)
- Matching qualifications
- Missing requirements
- Keyword analysis (ATS optimization)
- How to tailor your resume
- Interview preparation tips

#### Option 3 - Job Suggestions
Based on your resume, get:
- Top matching job titles
- Best industries for you
- Career level assessment
- Short/mid/long-term career paths
- Salary range estimates
- Skills to develop

---

## 📁 Project Structure

```
resume_analyzer/
├── main.py              # Main application entry point
├── resume_parser.py     # PDF and DOCX text extraction
├── ai_analyzer.py       # All Mistral AI interactions
├── display.py           # Terminal UI (Rich library)
├── requirements.txt     # Python dependencies
├── setup.sh             # Setup script
├── .env.example         # Environment variables template
├── .env                 # Your API key (create this!)
└── README.md            # This file
```

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `mistralai` | Mistral AI API client |
| `pdfplumber` | Primary PDF text extraction |
| `PyPDF2` | Fallback PDF text extraction |
| `python-docx` | DOCX file reading |
| `rich` | Beautiful terminal UI |
| `python-dotenv` | Environment variable loading |

---

## ⚠️ Troubleshooting

### "MISTRAL_API_KEY not found"
- Make sure you created `.env` from `.env.example`
- Verify your API key is correct
- Get your key at: https://console.mistral.ai

### "Could not extract text from PDF"
- The PDF might be image-based (scanned document)
- Try converting to a text-based PDF using Word or Google Docs
- Or copy the content into a DOCX file

### "File not found"
- Use the full absolute path to your file
- On Windows, use forward slashes: `C:/Users/name/resume.pdf`
- Or drag and drop the file into the terminal to paste its path

---

## 🔒 Privacy

- Your resume is sent to Mistral AI's API for analysis
- Review Mistral's privacy policy at: https://mistral.ai/privacy
- No data is stored locally beyond what you explicitly save

---

## 💡 Tips for Best Results

1. **Use text-based PDFs** - Scanned images won't extract well
2. **Standard formatting** - Avoid heavy tables or graphics in your resume
3. **Paste the full job description** - Include all requirements for best matching
4. **Save your reports** - Use option 6 to keep records of your analysis

---

## 📄 License

This project is open source. Feel free to modify and distribute.
