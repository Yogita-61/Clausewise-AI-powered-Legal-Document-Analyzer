import json
import os
import tempfile
import shutil
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataProcessor:
    """Handles data processing, storage, and formatting for analysis results"""
    
    def __init__(self, storage_dir: Optional[str] = None):
        self.storage_dir = storage_dir or os.path.join(os.getcwd(), 'uploads')
        self._ensure_storage_dir()
    
    def _ensure_storage_dir(self):
        """Ensure storage directory exists"""
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)
            logger.info(f"Created storage directory: {self.storage_dir}")
    
    def save_uploaded_file(self, uploaded_file, filename: str) -> str:
        """
        Save uploaded file to storage
        
        Args:
            uploaded_file: Streamlit uploaded file object
            filename: Name of the file
            
        Returns:
            Path to saved file
        """
        try:
            file_path = os.path.join(self.storage_dir, filename)
            
            with open(file_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            logger.info(f"Saved uploaded file: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error saving uploaded file: {str(e)}")
            raise
    
    def process_analysis_results(self, document_data: Dict[str, Any], 
                               analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process and structure analysis results for frontend display
        
        Args:
            document_data: Original document data
            analysis_results: AI analysis results
            
        Returns:
            Structured results for frontend
        """
        try:
            # Combine document and analysis data
            structured_results = {
                'document_info': {
                    'filename': os.path.basename(document_data.get('file_path', '')),
                    'file_type': document_data.get('file_type', ''),
                    'metadata': document_data.get('metadata', {}),
                    'upload_timestamp': datetime.now().isoformat()
                },
                'analysis_results': analysis_results,
                'summary': self._generate_summary(analysis_results),
                'visualization_data': self._prepare_visualization_data(analysis_results)
            }
            
            return structured_results
            
        except Exception as e:
            logger.error(f"Error processing analysis results: {str(e)}")
            raise
    
    def _generate_summary(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics for the analysis"""
        try:
            simplified_clauses = analysis_results.get('simplified_clauses', [])
            risk_assessment = analysis_results.get('risk_assessment', {})
            entities = analysis_results.get('entities', {})
            timeline_events = analysis_results.get('timeline_events', [])
            
            summary = {
                'total_clauses': len(simplified_clauses),
                'overall_risk': risk_assessment.get('overall_risk', 'low'),
                'risk_score': risk_assessment.get('risk_score', 0.0),
                'high_risk_clauses': len(risk_assessment.get('high_risk_clauses', [])),
                'medium_risk_clauses': len(risk_assessment.get('medium_risk_clauses', [])),
                'low_risk_clauses': len(risk_assessment.get('low_risk_clauses', [])),
                'parties_identified': len(entities.get('parties', [])),
                'dates_identified': len(entities.get('dates', [])),
                'amounts_identified': len(entities.get('amounts', [])),
                'obligations_identified': len(entities.get('obligations', [])),
                'timeline_events': len(timeline_events),
                'next_steps_count': len(analysis_results.get('next_steps', []))
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return {}
    
    def _prepare_visualization_data(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare data for visualizations"""
        try:
            viz_data = {
                'risk_distribution': self._prepare_risk_distribution(analysis_results),
                'clause_types': self._prepare_clause_types(analysis_results),
                'timeline_data': self._prepare_timeline_data(analysis_results),
                'entity_counts': self._prepare_entity_counts(analysis_results)
            }
            
            return viz_data
            
        except Exception as e:
            logger.error(f"Error preparing visualization data: {str(e)}")
            return {}
    
    def _prepare_risk_distribution(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare risk distribution data for charts"""
        risk_assessment = analysis_results.get('risk_assessment', {})
        
        return {
            'labels': ['High Risk', 'Medium Risk', 'Low Risk'],
            'values': [
                len(risk_assessment.get('high_risk_clauses', [])),
                len(risk_assessment.get('medium_risk_clauses', [])),
                len(risk_assessment.get('low_risk_clauses', []))
            ],
            'colors': ['#ff4444', '#ffaa00', '#44ff44']
        }
    
    def _prepare_clause_types(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare clause type distribution data"""
        simplified_clauses = analysis_results.get('simplified_clauses', [])
        
        type_counts = {}
        for clause in simplified_clauses:
            clause_type = clause.get('type', 'General')
            type_counts[clause_type] = type_counts.get(clause_type, 0) + 1
        
        return {
            'labels': list(type_counts.keys()),
            'values': list(type_counts.values())
        }
    
    def _prepare_timeline_data(self, analysis_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prepare timeline data for visualization"""
        timeline_events = analysis_results.get('timeline_events', [])
        
        timeline_data = []
        for event in timeline_events:
            timeline_data.append({
                'date': event.get('date', ''),
                'date_str': event.get('date_str', ''),
                'event_type': event.get('event_type', 'deadline'),
                'description': event.get('description', ''),
                'context': event.get('context', '')
            })
        
        return timeline_data
    
    def _prepare_entity_counts(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare entity count data"""
        entities = analysis_results.get('entities', {})
        
        return {
            'labels': ['Parties', 'Dates', 'Amounts', 'Obligations', 'Locations'],
            'values': [
                len(entities.get('parties', [])),
                len(entities.get('dates', [])),
                len(entities.get('amounts', [])),
                len(entities.get('obligations', [])),
                len(entities.get('locations', []))
            ]
        }
    
    def export_results(self, structured_results: Dict[str, Any], 
                      export_format: str = 'json') -> str:
        """
        Export analysis results to file
        
        Args:
            structured_results: Structured analysis results
            export_format: Export format ('json', 'csv', 'excel')
            
        Returns:
            Path to exported file
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"legal_analysis_{timestamp}"
            
            if export_format == 'json':
                file_path = os.path.join(self.storage_dir, f"{filename}.json")
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(structured_results, f, indent=2, ensure_ascii=False)
            
            elif export_format == 'csv':
                file_path = os.path.join(self.storage_dir, f"{filename}.csv")
                self._export_to_csv(structured_results, file_path)
            
            elif export_format == 'excel':
                file_path = os.path.join(self.storage_dir, f"{filename}.xlsx")
                self._export_to_excel(structured_results, file_path)
            
            else:
                raise ValueError(f"Unsupported export format: {export_format}")
            
            logger.info(f"Exported results to: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error exporting results: {str(e)}")
            raise
    
    def _export_to_csv(self, structured_results: Dict[str, Any], file_path: str):
        """Export results to CSV format"""
        # Create DataFrames for different sections
        dfs = {}
        
        # Clauses DataFrame
        clauses_data = []
        for clause in structured_results['analysis_results'].get('simplified_clauses', []):
            clauses_data.append({
                'Clause ID': clause.get('id', ''),
                'Type': clause.get('type', ''),
                'Original Text': clause.get('original_text', ''),
                'Simplified Text': clause.get('simplified_text', ''),
                'Complexity Score': clause.get('complexity_score', 0.0)
            })
        
        if clauses_data:
            dfs['Clauses'] = pd.DataFrame(clauses_data)
        
        # Risk Assessment DataFrame
        risk_data = []
        for risk in structured_results['analysis_results'].get('risk_assessment', {}).get('clause_risks', []):
            risk_data.append({
                'Clause ID': risk.get('clause_id', ''),
                'Risk Level': risk.get('risk_level', ''),
                'Risk Score': risk.get('risk_score', 0.0),
                'Clause Type': risk.get('clause_type', '')
            })
        
        if risk_data:
            dfs['Risk_Assessment'] = pd.DataFrame(risk_data)
        
        # Entities DataFrame
        entities = structured_results['analysis_results'].get('entities', {})
        entity_data = []
        for entity_type, values in entities.items():
            for value in values:
                entity_data.append({
                    'Entity Type': entity_type.title(),
                    'Value': value
                })
        
        if entity_data:
            dfs['Entities'] = pd.DataFrame(entity_data)
        
        # Timeline DataFrame
        timeline_data = []
        for event in structured_results['analysis_results'].get('timeline_events', []):
            timeline_data.append({
                'Date': event.get('date_str', ''),
                'Event Type': event.get('event_type', ''),
                'Description': event.get('description', ''),
                'Context': event.get('context', '')
            })
        
        if timeline_data:
            dfs['Timeline'] = pd.DataFrame(timeline_data)
        
        # For CSV, we'll combine all data into one file with a section identifier
        all_data = []
        for section_name, df in dfs.items():
            # Add section header
            all_data.append({'Section': section_name, 'Field': 'HEADER', 'Value': ''})
            # Add data rows
            for _, row in df.iterrows():
                for col, val in row.items():
                    all_data.append({'Section': section_name, 'Field': col, 'Value': str(val)})
            all_data.append({'Section': section_name, 'Field': 'END', 'Value': ''})
        
        if all_data:
            combined_df = pd.DataFrame(all_data)
            combined_df.to_csv(file_path, index=False, encoding='utf-8')
        else:
            # Create empty CSV with headers
            pd.DataFrame(columns=['Section', 'Field', 'Value']).to_csv(file_path, index=False)
    
    def _export_to_excel(self, structured_results: Dict[str, Any], file_path: str):
        """Export results to Excel format"""
        # Create DataFrames for different sections
        dfs = {}
        
        # Clauses DataFrame
        clauses_data = []
        for clause in structured_results['analysis_results'].get('simplified_clauses', []):
            clauses_data.append({
                'Clause ID': clause.get('id', ''),
                'Type': clause.get('type', ''),
                'Original Text': clause.get('original_text', ''),
                'Simplified Text': clause.get('simplified_text', ''),
                'Complexity Score': clause.get('complexity_score', 0.0)
            })
        
        if clauses_data:
            dfs['Clauses'] = pd.DataFrame(clauses_data)
        
        # Risk Assessment DataFrame
        risk_data = []
        for risk in structured_results['analysis_results'].get('risk_assessment', {}).get('clause_risks', []):
            risk_data.append({
                'Clause ID': risk.get('clause_id', ''),
                'Risk Level': risk.get('risk_level', ''),
                'Risk Score': risk.get('risk_score', 0.0),
                'Clause Type': risk.get('clause_type', '')
            })
        
        if risk_data:
            dfs['Risk_Assessment'] = pd.DataFrame(risk_data)
        
        # Entities DataFrame
        entities = structured_results['analysis_results'].get('entities', {})
        entity_data = []
        for entity_type, values in entities.items():
            for value in values:
                entity_data.append({
                    'Entity Type': entity_type.title(),
                    'Value': value
                })
        
        if entity_data:
            dfs['Entities'] = pd.DataFrame(entity_data)
        
        # Timeline DataFrame
        timeline_data = []
        for event in structured_results['analysis_results'].get('timeline_events', []):
            timeline_data.append({
                'Date': event.get('date_str', ''),
                'Event Type': event.get('event_type', ''),
                'Description': event.get('description', ''),
                'Context': event.get('context', '')
            })
        
        if timeline_data:
            dfs['Timeline'] = pd.DataFrame(timeline_data)
        
        # Summary DataFrame
        summary = structured_results.get('summary', {})
        if summary:
            summary_data = [{'Metric': k, 'Value': v} for k, v in summary.items()]
            dfs['Summary'] = pd.DataFrame(summary_data)
        
        # Write to Excel with multiple sheets
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            for sheet_name, df in dfs.items():
                # Truncate sheet name if too long (Excel limit is 31 characters)
                sheet_name = sheet_name[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    def compare_documents(self, document_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compare multiple documents and generate comparison analysis
        
        Args:
            document_results: List of document analysis results
            
        Returns:
            Comparison analysis results
        """
        try:
            if len(document_results) < 2:
                return {'error': 'Need at least 2 documents for comparison'}
            
            comparison = {
                'document_count': len(document_results),
                'risk_comparison': self._compare_risks(document_results),
                'clause_comparison': self._compare_clauses(document_results),
                'entity_comparison': self._compare_entities(document_results),
                'timeline_comparison': self._compare_timelines(document_results)
            }
            
            return comparison
            
        except Exception as e:
            logger.error(f"Error comparing documents: {str(e)}")
            raise
    
    def _compare_risks(self, document_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compare risk levels across documents"""
        risk_data = []
        
        for i, doc_result in enumerate(document_results):
            risk_assessment = doc_result['analysis_results'].get('risk_assessment', {})
            risk_data.append({
                'document': f"Document {i+1}",
                'overall_risk': risk_assessment.get('overall_risk', 'low'),
                'risk_score': risk_assessment.get('risk_score', 0.0),
                'high_risk_count': len(risk_assessment.get('high_risk_clauses', [])),
                'medium_risk_count': len(risk_assessment.get('medium_risk_clauses', [])),
                'low_risk_count': len(risk_assessment.get('low_risk_clauses', []))
            })
        
        return {
            'risk_data': risk_data,
            'highest_risk_doc': max(risk_data, key=lambda x: x['risk_score']),
            'lowest_risk_doc': min(risk_data, key=lambda x: x['risk_score'])
        }
    
    def _compare_clauses(self, document_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compare clause types across documents"""
        clause_types = {}
        
        for i, doc_result in enumerate(document_results):
            clauses = doc_result['analysis_results'].get('simplified_clauses', [])
            doc_clause_types = {}
            
            for clause in clauses:
                clause_type = clause.get('type', 'General')
                doc_clause_types[clause_type] = doc_clause_types.get(clause_type, 0) + 1
            
            clause_types[f"Document {i+1}"] = doc_clause_types
        
        return clause_types
    
    def _compare_entities(self, document_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compare entities across documents"""
        entity_comparison = {
            'parties': set(),
            'dates': set(),
            'amounts': set(),
            'obligations': set()
        }
        
        for doc_result in document_results:
            entities = doc_result['analysis_results'].get('entities', {})
            
            for entity_type in entity_comparison:
                if entity_type in entities:
                    entity_comparison[entity_type].update(entities[entity_type])
        
        # Convert sets to lists for JSON serialization
        return {k: list(v) for k, v in entity_comparison.items()}
    
    def _compare_timelines(self, document_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compare timeline events across documents"""
        all_events = []
        
        for i, doc_result in enumerate(document_results):
            events = doc_result['analysis_results'].get('timeline_events', [])
            
            for event in events:
                all_events.append({
                    'document': f"Document {i+1}",
                    'date': event.get('date', ''),
                    'date_str': event.get('date_str', ''),
                    'event_type': event.get('event_type', ''),
                    'description': event.get('description', '')
                })
        
        # Sort by date
        all_events.sort(key=lambda x: x['date'])
        
        return {
            'all_events': all_events,
            'event_count': len(all_events)
        } 