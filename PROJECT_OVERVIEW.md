# Resume Screening System - Project Overview

## 🎯 Project Goals

This project implements a **production-ready Resume Screening System** that automates the initial candidate filtering process using machine learning. The system ranks candidates based on their relevance to a given job description using TF-IDF vectorization and cosine similarity.

## 🏗️ Architecture

### System Components

```
User Interface (Streamlit)
       ↓
  Input Module
  (Resumes + Job Desc)
       ↓
  Parser Module
  (Extract Text)
       ↓
  Preprocessing Module
  (Clean & Normalize)
       ↓
  Feature Engineering Module
  (TF-IDF Vectorization)
       ↓
  Ranking Engine
  (Cosine Similarity)
       ↓
  Visualization Module
  (Charts & Export)
       ↓
  User Interface (Results)
```

## 📚 Module Descriptions

### 1. **Parser Module** (`src/parser.py`)
- **Purpose**: Extract text from multiple file formats
- **Supports**: PDF, DOCX, DOC, TXT
- **Key Functions**:
  - `extract_from_pdf()`: Uses PyPDF2 to extract text from PDFs
  - `extract_from_docx()`: Uses python-docx for DOCX files
  - `extract_from_txt()`: Standard file reading
  - `parse_resumes_from_folder()`: Batch processing
- **Validation**: File size and format checks

### 2. **Preprocessing Module** (`src/preprocessing.py`)
- **Purpose**: Clean and normalize text data
- **Operations**:
  - Lowercase conversion
  - URL removal
  - Email removal
  - Phone number removal
  - Special character removal
  - Extra whitespace normalization
  - Stopword removal
- **Configuration**: Customizable stopword list in config.py

### 3. **Feature Engineering Module** (`src/feature_engineering.py`)
- **Purpose**: Convert text to numerical vectors
- **Algorithm**: TF-IDF (Term Frequency-Inverse Document Frequency)
- **Configuration**:
  - Max features: 5000
  - N-gram range: (1, 2) - unigrams and bigrams
  - Min DF: 1
  - Max DF: 0.95
- **Key Methods**:
  - `fit_transform()`: Vectorize job description and resumes
  - `get_top_features()`: Extract important keywords
  - `get_feature_contribution()`: Calculate keyword importance
  - `extract_snippets()`: Find text containing keywords
  - `get_matched_keywords()`: Count keyword occurrences

### 4. **Ranking Engine** (`src/ranking.py`)
- **Purpose**: Calculate similarity scores and rank candidates
- **Algorithm**: Cosine Similarity
- **Process**:
  1. Convert vectors to dense format if needed
  2. Calculate cosine similarity between job and resumes
  3. Sort by score (descending)
  4. Apply minimum threshold filtering
  5. Assign ranks
- **Output**: (Rank, Name, Score) tuples

### 5. **Orchestration Model** (`src/model.py`)
- **Purpose**: Coordinate entire pipeline
- **Class**: `ResumeScraper`
- **Workflow**:
  1. Load resumes (folder or dict)
  2. Load job description (file or text)
  3. Preprocess both
  4. Vectorize features
  5. Calculate scores
  6. Rank results
  7. Extract detailed info
- **Methods**:
  - `screen_resumes()`: Main pipeline
  - `get_top_k_results()`: Get top K
  - `get_detailed_result()`: Get full info for resume
  - `get_statistics()`: Score statistics

### 6. **Visualization & Export** (`src/visualization.py`)
- **Purpose**: Create charts and export results
- **Visualizations**:
  - Histogram: Score distribution
  - Bar chart: Top candidates
  - Line chart: Score trend
- **Export**:
  - CSV format with timestamp
  - Includes all ranking metrics
  - Saved to `outputs/` folder
- **Formatting**:
  - Score to percentage conversion
  - Keyword highlighting
  - Resume preview truncation

### 7. **Web Interface** (`app/web.py`)
- **Purpose**: User-facing Streamlit dashboard
- **Features**:
  - Dual mode selection (Preset/Custom)
  - Sidebar configuration
  - Results tabs (Rankings, Visualizations, Details, Export)
  - Interactive charts with Plotly
  - File upload handling
  - Session state management
- **UI**: Professional blue gradient theme

## 🔄 Processing Pipeline

```
INPUT PHASE:
├─ Load Resumes (Folder or Upload)
├─ Load Job Description (File or Text)
└─ Validate inputs

PREPROCESSING PHASE:
├─ Parse text from files
├─ Clean and normalize
├─ Remove stopwords
└─ Prepare for vectorization

FEATURE EXTRACTION:
├─ Initialize TF-IDF vectorizer
├─ Fit on all texts
├─ Transform job description
├─ Transform resumes
└─ Extract feature names

RANKING PHASE:
├─ Calculate cosine similarity
├─ Score each resume
├─ Sort by score
├─ Apply threshold filter
└─ Generate rankings

OUTPUT PHASE:
├─ Calculate statistics
├─ Extract detailed info
├─ Generate visualizations
├─ Export to CSV
└─ Display in UI
```

## 📊 Scoring Formula

**Cosine Similarity Score:**

```
similarity = (A · B) / (||A|| × ||B||)

Where:
  A = TF-IDF vector of job description
  B = TF-IDF vector of resume
  · = dot product
  || || = Euclidean norm
```

**Range**: 0 to 1 (0 = no similarity, 1 = perfect match)

## 🎯 Key Metrics

### Displayed Metrics:
1. **Match Score (%)**: Cosine similarity × 100
2. **Matched Keywords**: Keywords from job found in resume
3. **Keyword Count**: Number of matched keywords
4. **Total Occurrences**: Sum of keyword frequencies
5. **Rank**: Position in ranking

### Statistical Metrics:
- **Min Score**: Lowest similarity score
- **Max Score**: Highest (top candidate)
- **Mean Score**: Average across all resumes
- **Median Score**: Middle value
- **Std Dev**: Score distribution spread
- **Top 5 Average**: Average of top 5 candidates

## 💾 Data Flow

```
RESUME INPUT
    ↓
[Parser] → Extract Text
    ↓
[Preprocessor] → Clean Text
    ↓
[Feature Engineer] → TF-IDF Vector
    ↓
[Ranking Engine] → Cosine Similarity
    ↓
RANKED RESULTS
```

## 🔧 Configuration System

All settings in `src/config.py`:

```python
# Path Configuration
DEFAULT_RESUME_FOLDER = Path("resumes")
DEFAULT_JOB_DESCRIPTION_FOLDER = Path("job_descriptions")
OUTPUT_DIR = Path("outputs")

# Processing Configuration
SUPPORTED_RESUME_FORMATS = [".pdf", ".docx", ".doc", ".txt"]
MAX_FILE_SIZE_MB = 10
TFIDF_MAX_FEATURES = 5000

# UI Configuration
DEFAULT_TOP_K = 10
MAX_TOP_K = 50
PRIMARY_COLOR = "#1d5fa8"
```

## 🎨 UI/UX Design

### Color Scheme:
- **Primary**: #1d5fa8 (Dark Blue)
- **Secondary**: #0f2d5c (Darker Blue)
- **Accent**: #2c7be5 (Bright Blue)
- **Success**: #10b981 (Green)
- **Warning**: #f59e0b (Orange)
- **Error**: #ef4444 (Red)

### Layout:
- **Sidebar**: Configuration and status
- **Main Area**: Results and interactions
- **Tabs**: Different result views
- **Responsive**: Adapts to screen size

## 📈 Performance Characteristics

- **Time Complexity**:
  - Parsing: O(n) where n = file size
  - Vectorization: O(n × m) where n = docs, m = features
  - Similarity: O(n × d) where n = resumes, d = dimensions
  - Overall: O(n × m)

- **Space Complexity**: O(n × m) for TF-IDF matrix

- **Scalability**:
  - Handles 100+ resumes efficiently
  - Real-time processing for 1-50 candidates
  - Batch processing for larger datasets

## 🚀 Deployment Considerations

### Local Execution:
```bash
streamlit run app/web.py
```

### Production Deployment:
- Use Streamlit Cloud for hosting
- Implement user authentication
- Add database for result storage
- Configure for load balancing
- Set up monitoring and logging

## 🔐 Security & Privacy

✅ **Implemented:**
- Input validation
- File size limits
- Safe file handling
- No external data transmission

⚠️ **Recommendations:**
- Add HTTPS for web deployment
- Implement user authentication
- Encrypt stored data
- Add audit logging

## 📝 Logging & Debugging

All modules include logging:
```python
logger = logging.getLogger(__name__)
logger.info("Processing...")
logger.error("Error occurred")
```

Enable debug mode in config:
```python
DEBUG_MODE = True
VERBOSE_LOGGING = True
```

## 🧪 Testing

Unit tests in `tests/`:
- `test_parser.py`: Parser functionality
- `test_preprocessing.py`: Text cleaning
- `test_ranking.py`: Similarity scoring

Run tests:
```bash
pytest tests/ -v
```

## 📊 Example Output

**CSV Export:**
```
Rank,Resume Name,Score (%),Matched Keywords,Keyword Count,Total Occurrences
1,Data_Scientist_Resume.txt,89.50,"Python, Machine Learning, SQL, Statistics, TensorFlow",5,12
2,Data_Analyst_Resume.txt,67.30,"Python, SQL, Statistics",3,8
3,Software_Engineer_Resume.txt,45.20,"Python",1,2
```

**Web Display:**
- Ranked table with interactive sorting
- Color-coded scores (Green = high, Red = low)
- Expandable detail view
- Downloadable results

## 🔮 Future Enhancements

1. **NLP Features**:
   - Named Entity Recognition (NER)
   - Semantic similarity (Word2Vec, BERT)
   - Job title normalization

2. **Advanced Filtering**:
   - Required skills vs nice-to-have
   - Experience level matching
   - Salary range filtering

3. **User Features**:
   - Resume improvement suggestions
   - Skill gap analysis
   - Candidate scoring history

4. **Integration**:
   - Database storage
   - Email notifications
   - Calendar integration
   - ATS system integration

5. **Analytics**:
   - Hiring funnel analysis
   - Time-to-hire metrics
   - Candidate quality scores

## 📚 References

- **TF-IDF**: Scikit-learn documentation
- **Cosine Similarity**: Wikipedia - Cosine Similarity
- **Streamlit**: Official documentation
- **NLP**: NLTK, Spacy documentation

## 📞 Support & Maintenance

- Regular updates for package compatibility
- Bug fixes and performance improvements
- Feature additions based on feedback
- Documentation maintenance

---

**Version**: 1.0.0  
**Last Updated**: June 2024  
**Status**: Production Ready ✅
