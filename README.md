# AI CV Analyzer

An intelligent resume screening tool that analyzes CVs against job descriptions using semantic similarity and skill matching. Built with Streamlit, Sentence Transformers, and Plotly.

## Features

- **Semantic Analysis**: Compares CV and JD using advanced NLP embeddings.
- **Skill Matching**: Identifies matched and missing skills from a predefined database.
- **Customizable Scoring**: Adjust weights for semantic vs. skill components.
- **Visual Dashboard**: Interactive charts and metrics for easy interpretation.
- **File Validation**: Enforces 2MB file size and 20-page limits for security.
- **Responsive UI**: Sidebar inputs, reset functionality, and mobile-friendly design.

## Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd cv-analyzer
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   If pip fails for Plotly, install manually:
   ```bash
   pip install plotly
   ```

## Running Locally

1. **Run the app**:
   ```bash
   streamlit run app.py
   ```

2. **Open in browser**: Navigate to `http://localhost:8501`.

3. **Usage**:
   - Paste a job description in the sidebar.
   - Upload a PDF CV.
   - Adjust scoring weights if needed.
   - View the ATS score, breakdown, and skill analysis.

## Deployment

### Streamlit Cloud (Recommended)
1. Push your code to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io).
3. Connect your GitHub repo and deploy.

### Heroku
1. Create a `Procfile`:
   ```
   web: streamlit run app.py --server.port $PORT --server.headless true
   ```

2. Add `requirements.txt` (already present).
3. Deploy via Heroku CLI:
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## Project Structure

```
cv-analyzer/
├── app.py                 # Main Streamlit app
├── requirements.txt       # Python dependencies
├── data/
│   └── top_skills.csv     # Skills database
├── .streamlit/
│   └── config.toml        # Streamlit config (upload limits)
└── README.md              # This file
```

## Contributing

Feel free to submit issues or pull requests for improvements.

## License

MIT License