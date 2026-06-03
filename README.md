# Resume Screening System

## 📋 Overview

A complete, production-ready Resume Screening System built with Streamlit. The application automatically screens resumes against job descriptions using advanced machine learning techniques including TF-IDF vectorization and cosine similarity scoring.

### Features

✅ **Dual Input Modes:**
- **Preset Mode**: Automatically screen resumes from project folders
- **Custom Upload**: Upload your own resumes and job descriptions

✅ **Intelligent Ranking:**
- TF-IDF vectorization for feature extraction
- Cosine similarity scoring
- Ranked results by relevance

✅ **Detailed Analytics:**
- Matched keywords with frequency counts
- Text snippet extraction showing keyword context
- Resume preview with highlighting
- Comprehensive statistics

✅ **Professional Visualizations:**
- Score distribution histogram
- Top candidates bar chart
- Score trend line chart
- Interactive Plotly charts

✅ **Export & Reporting:**
- Download results as CSV
- Automatic timestamped exports
- Detailed result breakdown

✅ **Modern UI/UX:**
- Professional blue gradient design
- Responsive layout
- Smooth animations
- Card-based results display

## 🚀 Quick Start

### 1. Installation

```bash
# Navigate to project directory
cd d:\Ali\ BSCS\forth\ semester\AI\project

# Activate virtual environment (if not already activated)
venv\Scripts\activate

# Install requirements (if not already done)
pip install -r requirements.txt
```

### 2. Run the Application

#### Option A: Using run.py
```bash
python run.py
```

#### Option B: Direct Streamlit Command
```bash
streamlit run app/web.py
```

The app will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
resume-screener-system/
├── app/
│   ├── __init__.py
│   └── web.py                 # Main Streamlit application
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration settings
│   ├── parser.py              # Resume text extraction
│   ├── preprocessing.py       # Text cleaning
│   ├── feature_engineering.py # TF-IDF vectorization
│   ├── ranking.py             # Cosine similarity ranking
│   ├── model.py               # Orchestration layer
│   └── visualization.py       # Charts and exports
├── resumes/                   # Sample resumes folder
│   ├── Data_Scientist_Resume.txt
│   ├── Software_Engineer_Resume.txt
│   ├── Data_Analyst_Resume.txt
│   └── Project_Manager_Resume.txt
├── job_descriptions/          # Sample job descriptions
│   └── job.txt
├── outputs/                   # Generated results
├── tests/                     # Unit tests
│   ├── test_parser.py
│   ├── test_preprocessing.py
│   └── test_ranking.py
├── requirements.txt
├── run.py
├── README.md
└── PROJECT_OVERVIEW.md
```

## 💻 How to Use

### Mode 1: Preset Screening (Default)

1. Click **"Start Screening"** button
2. The system automatically loads resumes from `resumes/` folder
3. Uses job description from `job_descriptions/job.txt`
4. Results display immediately with rankings

### Mode 2: Custom Upload

1. Select **"Custom Upload"** in sidebar
2. Upload multiple resume files (PDF, DOCX, TXT)
3. Choose job description input:
   - **Upload File**: Upload job description PDF/DOCX/TXT
   - **Paste Text**: Paste job description directly
4. Click **"Start Screening"**
5. View results in tabs

## 📊 Results Display

### Rankings Tab
- Ranked table with top candidates
- Score percentage, matched keywords, text snippets
- Sortable and searchable results

### Visualizations Tab
- Score distribution histogram
- Top candidates bar chart
- Score trend line graph
- Interactive charts with hover details

### Details Tab
- Select individual resume for deep dive
- View matched keywords and frequency
- See contributing features
- Read text snippets with context
- Preview full resume text

### Export Tab
- Download results as CSV file
- CSV preview with all metrics
- Timestamped filename

## ⚙️ Configuration

Edit `src/config.py` to customize:

```python
# Paths
DEFAULT_RESUME_FOLDER = "resumes"
DEFAULT_JOB_DESCRIPTION_FOLDER = "job_descriptions"

# Processing
TFIDF_MAX_FEATURES = 5000
TFIDF_NGRAM_RANGE = (1, 2)

# UI
DEFAULT_TOP_K = 10
MAX_TOP_K = 50
PRIMARY_COLOR = "#1d5fa8"
```

## 📝 Sample Data

The project includes 4 sample resumes:

1. **Data_Scientist_Resume.txt** - 5+ years ML/Data Science
2. **Software_Engineer_Resume.txt** - 6+ years backend/full-stack
3. **Data_Analyst_Resume.txt** - 4 years analytics/BI
4. **Project_Manager_Resume.txt** - 7 years PM/Scrum

Sample job description: **Data Scientist position** requiring Python, ML, SQL, Statistics

## 🔧 Technical Details

### Algorithm

1. **Text Extraction**: Parse PDF/DOCX/TXT files
2. **Preprocessing**: 
   - Lowercase conversion
   - Special character removal
   - URL/email extraction
   - Stopword removal
3. **Vectorization**: TF-IDF with:
   - Max 5000 features
   - Unigrams & bigrams
   - Min/max document frequency filtering
4. **Ranking**: Cosine similarity between vectors
5. **Results**: Top K ranked with matching keywords

### Key Libraries

- **Streamlit** - Web interface
- **scikit-learn** - TF-IDF & cosine similarity
- **PyPDF2** - PDF extraction
- **python-docx** - DOCX parsing
- **Plotly** - Interactive visualizations
- **Pandas** - Data manipulation
- **NumPy** - Numerical computing

## 📈 Performance

- Processes 100+ resumes in seconds
- Handles files up to 10MB
- Real-time filtering and visualization
- Cached operations for speed

## 🎨 UI/UX Highlights

✨ **Professional Design:**
- Gradient blue theme (#1d5fa8, #0f2d5c, #2c7be5)
- Modern card-based layout
- Responsive sidebar navigation
- Smooth transitions

📱 **Responsive:**
- Works on desktop and tablet
- Adaptive columns
- Touch-friendly controls

⚡ **Interactive:**
- Live filtering and sorting
- Expandable sections
- Hover details
- Real-time statistics

## 🧪 Testing

Run tests:
```bash
pytest tests/
```

Test coverage includes:
- Parser module (text extraction)
- Preprocessing module (text cleaning)
- Ranking module (similarity scoring)

## 📦 Requirements

All packages pre-installed in virtual environment:
- streamlit
- pandas
- numpy
- scikit-learn
- python-docx
- PyPDF2
- nltk
- matplotlib
- plotly

## 🐛 Troubleshooting

### App won't start
```bash
streamlit run app/web.py
```

### No resumes found
- Check `resumes/` folder exists
- Ensure files are PDF, DOCX, or TXT format

### Job description not loading
- Check `job_descriptions/` folder
- Ensure `job.txt` exists

### CSV export issues
- Check `outputs/` folder has write permissions
- Verify disk space available

## 📊 Output Files

Generated CSV includes:
- Rank
- Resume name
- Match score (%)
- Matched keywords
- Keyword count
- Total occurrences

Example: `resume_screening_results_20240602_143025.csv`

## 🔐 Privacy & Security

- No data stored externally
- Files processed in memory
- Local CSV export only
- No telemetry or tracking

## 📄 License

This project is for educational purposes.

## 👤 Author

Resume Screening System v1.0
AI Project 2024

## 💡 Future Enhancements

- Named entity recognition (NER)
- Custom similarity thresholds per role
- Resume improvement suggestions
- Bulk screening mode
- Database integration
- Multi-language support
- ML model training interface

## ✉️ Support

For issues or questions, check:
1. Configuration in `src/config.py`
2. Sample data in `resumes/` and `job_descriptions/`
3. Output logs in `outputs/`

---

**Ready to start screening resumes?** Run `python run.py` or `streamlit run app/web.py` and begin! 🚀
