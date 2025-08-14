# Legal Document Analysis System

A comprehensive AI-powered legal document analysis tool built with Streamlit, featuring document parsing, clause simplification, risk assessment, and timeline visualization.

## Features

- **Document Upload**: Support for PDF, DOCX, and TXT files
- **AI-Powered Analysis**: 
  - Clause simplification using IBM Granite Models
  - Named Entity Recognition (NER) for parties, dates, amounts
  - Risk level classification (Low, Medium, High)
  - Obligation tracking and timeline generation
- **Interactive Interface**: Clean Streamlit UI with visualizations
- **Multi-Document Comparison**: Compare clauses across multiple contracts
- **AI Suggestions**: Next step recommendations based on analysis
- **Export Functionality**: Download results in JSON, Excel, or CSV formats

## Architecture

### Frontend (Streamlit)
- User interface for file upload and interaction
- Results display with visualizations
- Download functionality for analysis results

### Middle Layer (AI Processing)
- Document parsing and text preprocessing
- AI model integration (IBM Granite, Hugging Face Transformers)
- Risk assessment and entity extraction
- Timeline and visualization data generation

### Backend (Python)
- File storage and management
- API endpoints for processing
- Structured JSON result formatting

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up environment variables (see `.env.example`)
4. Run the application:
   ```bash
   streamlit run app.py
   ```

## Usage

1. Upload legal documents (PDF, DOCX, TXT)
2. Click "Analyze" to process documents
3. View simplified clauses, risk assessments, and timelines
4. Compare multiple documents if needed
5. Export analysis results in JSON, Excel, or CSV format

## Export Functionality

The system provides comprehensive export capabilities for analysis results:

### Supported Formats

- **JSON Export**: Complete analysis results in structured JSON format
  - Includes all clauses, entities, risk assessments, and metadata
  - Perfect for data integration and API consumption
  - Preserves all analysis details and relationships

- **Excel Export**: Multi-sheet Excel workbook with organized data
  - **Clauses Sheet**: Original and simplified text, types, complexity scores
  - **Risk Assessment Sheet**: Risk levels, scores, and classifications
  - **Entities Sheet**: Parties, dates, amounts, obligations, locations
  - **Timeline Sheet**: Important dates and events
  - **Summary Sheet**: Overall statistics and metrics

- **CSV Export**: Combined data in CSV format with section identifiers
  - Single file with all analysis data
  - Section headers for easy data filtering
  - Compatible with most data analysis tools

### Export Contents

Each export includes:
- **Document Information**: Filename, type, upload timestamp
- **Simplified Clauses**: Original and AI-simplified text
- **Risk Assessment**: Overall risk score and per-clause analysis
- **Extracted Entities**: Parties, dates, amounts, obligations
- **Timeline Events**: Important dates and deadlines
- **AI Recommendations**: Next step suggestions
- **Analysis Metadata**: Processing timestamp and settings

## Project Structure

```
├── app.py                 # Main Streamlit application
├── backend/
│   ├── document_parser.py # Document parsing utilities
│   ├── ai_processor.py    # AI model integration
│   └── data_processor.py  # Data processing and formatting
├── frontend/
│   ├── components.py      # UI components
│   └── visualizations.py  # Chart and timeline components
├── models/
│   └── nlp_models.py      # NLP model configurations
├── utils/
│   ├── text_processing.py # Text preprocessing utilities
│   └── risk_assessment.py # Risk scoring algorithms
├── test_export.py         # Export functionality tests
└── requirements.txt       # Python dependencies
``` 