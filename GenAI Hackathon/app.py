import streamlit as st
import os
import sys
from typing import List, Dict, Any, Optional
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import backend modules
from backend.document_parser import DocumentParser
from backend.ai_processor import AIProcessor
from backend.data_processor import DataProcessor

# Import frontend components
from frontend.components import StreamlitComponents

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LegalDocumentAnalyzer:
    """Main application class for legal document analysis"""
    
    def __init__(self):
        self.document_parser = DocumentParser()
        self.ai_processor = AIProcessor()
        self.data_processor = DataProcessor()
        self.components = StreamlitComponents()
        
        # Initialize session state
        if 'document_results' not in st.session_state:
            st.session_state.document_results = []
        if 'current_analysis' not in st.session_state:
            st.session_state.current_analysis = None
    
    def run(self):
        """Main application run method"""
        try:
            # Render header
            self.components.render_header()
            
            # Render sidebar and get settings
            settings = self.components.render_sidebar()
            
            # Main content area
            self._render_main_content(settings)
            
        except Exception as e:
            logger.error(f"Application error: {str(e)}")
            st.error(f"Application error: {str(e)}")
    
    def _render_main_content(self, settings: Dict[str, Any]):
        """Render main content area"""
        
        # File upload section
        uploaded_file = self.components.render_file_upload()
        
        # Analysis button
        analyze_button = self.components.render_analysis_button()
        
        # Handle file analysis
        if uploaded_file is not None and analyze_button:
            self._handle_document_analysis(uploaded_file, settings)
        
        # Display results if available
        if st.session_state.current_analysis:
            self._display_analysis_results(st.session_state.current_analysis, settings)
        
        # Display comparison mode if multiple documents
        if len(st.session_state.document_results) > 1:
            self._display_comparison_mode()
    
    def _handle_document_analysis(self, uploaded_file, settings: Dict[str, Any]):
        """Handle document analysis workflow"""
        try:
            # Show loading spinner
            self.components.render_loading_spinner()
            
            # Save uploaded file
            file_path = self.data_processor.save_uploaded_file(uploaded_file, uploaded_file.name)
            
            # Parse document
            document_data = self.document_parser.parse_document(file_path)
            
            # Clean text
            document_data['text'] = self.document_parser.clean_text(document_data['text'])
            
            # Extract clauses
            document_data['clauses'] = self.document_parser.extract_clauses(document_data['text'])
            
            # Perform AI analysis
            analysis_results = self.ai_processor.analyze_document(document_data)
            
            # Process and structure results
            structured_results = self.data_processor.process_analysis_results(
                document_data, analysis_results
            )
            
            # Store results in session state
            st.session_state.current_analysis = structured_results
            st.session_state.document_results.append(structured_results)
            
            # Show success message
            self.components.render_success_message()
            
            # Rerun to display results
            st.rerun()
            
        except Exception as e:
            logger.error(f"Analysis error: {str(e)}")
            self.components.render_error_message(str(e))
    
    def _display_analysis_results(self, structured_results: Dict[str, Any], settings: Dict[str, Any]):
        """Display analysis results"""
        try:
            # Get analysis components
            analysis_results = structured_results.get('analysis_results', {})
            summary = structured_results.get('summary', {})
            
            # Render summary section
            self.components.render_summary_section(summary)
            
            # Render risk assessment if enabled
            if settings.get('enable_risk_assessment', True):
                risk_assessment = analysis_results.get('risk_assessment', {})
                if risk_assessment:
                    self.components.render_risk_assessment(risk_assessment)
            
            # Render simplified clauses
            simplified_clauses = analysis_results.get('simplified_clauses', [])
            if simplified_clauses:
                # Limit display based on settings
                max_clauses = settings.get('max_clauses_display', 20)
                display_clauses = simplified_clauses[:max_clauses]
                self.components.render_simplified_clauses(display_clauses)
            
            # Render entities if NER is enabled
            if settings.get('enable_ner', True):
                entities = analysis_results.get('entities', {})
                if entities:
                    self.components.render_entities(entities)
            
            # Render timeline if enabled
            if settings.get('enable_timeline', True):
                timeline_events = analysis_results.get('timeline_events', [])
                if timeline_events:
                    self.components.render_timeline(timeline_events)
            
            # Render next steps
            next_steps = analysis_results.get('next_steps', [])
            if next_steps:
                self.components.render_next_steps(next_steps)
            
            # Render export section
            self.components.render_export_section(structured_results)
            
        except Exception as e:
            logger.error(f"Error displaying results: {str(e)}")
            st.error(f"Error displaying results: {str(e)}")
    
    def _display_comparison_mode(self):
        """Display document comparison mode"""
        try:
            self.components.render_comparison_mode(st.session_state.document_results)
        except Exception as e:
            logger.error(f"Error displaying comparison: {str(e)}")
            st.error(f"Error displaying comparison: {str(e)}")

def main():
    """Main entry point"""
    try:
        # Create and run application
        app = LegalDocumentAnalyzer()
        app.run()
        
    except Exception as e:
        logger.error(f"Application startup error: {str(e)}")
        st.error(f"Application startup error: {str(e)}")
        st.info("Please check the logs for more details.")

if __name__ == "__main__":
    main() 