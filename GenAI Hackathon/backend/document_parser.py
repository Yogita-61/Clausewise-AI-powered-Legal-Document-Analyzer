import PyPDF2
import docx
import re
import os
from typing import List, Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentParser:
    """Handles parsing of different document formats (PDF, DOCX, TXT)"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt']
    
    def parse_document(self, file_path: str) -> Dict[str, Any]:
        """
        Parse document based on file extension
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Dictionary containing parsed text and metadata
        """
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        try:
            if file_extension == '.pdf':
                return self._parse_pdf(file_path)
            elif file_extension == '.docx':
                return self._parse_docx(file_path)
            elif file_extension == '.txt':
                return self._parse_txt(file_path)
        except Exception as e:
            logger.error(f"Error parsing document {file_path}: {str(e)}")
            raise
    
    def _parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """Parse PDF document using PyPDF2"""
        text = ""
        metadata = {}
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract metadata
                if pdf_reader.metadata:
                    metadata = {
                        'title': pdf_reader.metadata.get('/Title', ''),
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'subject': pdf_reader.metadata.get('/Subject', ''),
                        'creator': pdf_reader.metadata.get('/Creator', ''),
                        'producer': pdf_reader.metadata.get('/Producer', ''),
                        'pages': len(pdf_reader.pages)
                    }
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
                        
        except Exception as e:
            logger.error(f"Error parsing PDF {file_path}: {str(e)}")
            raise
        
        return {
            'text': text,
            'metadata': metadata,
            'file_type': 'pdf',
            'file_path': file_path
        }
    
    def _parse_docx(self, file_path: str) -> Dict[str, Any]:
        """Parse DOCX document using python-docx"""
        text = ""
        metadata = {}
        
        try:
            doc = docx.Document(file_path)
            
            # Extract metadata
            core_props = doc.core_properties
            metadata = {
                'title': core_props.title or '',
                'author': core_props.author or '',
                'subject': core_props.subject or '',
                'creator': core_props.creator or '',
                'pages': len(doc.paragraphs)
            }
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join([cell.text for cell in row.cells])
                    if row_text.strip():
                        text += row_text + "\n"
                        
        except Exception as e:
            logger.error(f"Error parsing DOCX {file_path}: {str(e)}")
            raise
        
        return {
            'text': text,
            'metadata': metadata,
            'file_type': 'docx',
            'file_path': file_path
        }
    
    def _parse_txt(self, file_path: str) -> Dict[str, Any]:
        """Parse TXT document"""
        text = ""
        metadata = {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
                
            # Basic metadata
            metadata = {
                'title': os.path.basename(file_path),
                'lines': len(text.split('\n')),
                'characters': len(text)
            }
            
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    text = file.read()
                metadata = {
                    'title': os.path.basename(file_path),
                    'lines': len(text.split('\n')),
                    'characters': len(text)
                }
            except Exception as e:
                logger.error(f"Error parsing TXT {file_path}: {str(e)}")
                raise
        except Exception as e:
            logger.error(f"Error parsing TXT {file_path}: {str(e)}")
            raise
        
        return {
            'text': text,
            'metadata': metadata,
            'file_type': 'txt',
            'file_path': file_path
        }
    
    def extract_clauses(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract clauses from legal document text
        
        Args:
            text: Raw document text
            
        Returns:
            List of clause dictionaries with text and metadata
        """
        clauses = []
        
        # Common clause patterns
        clause_patterns = [
            r'(?:^|\n)(\d+\.\s*[A-Z][^.]*\.)',  # Numbered clauses
            r'(?:^|\n)([A-Z][A-Z\s]+:.*?)(?=\n[A-Z]|$)',  # ALL CAPS headers
            r'(?:^|\n)((?:Section|Article|Clause|Paragraph)\s+\d+[^.]*\.)',  # Section headers
            r'(?:^|\n)((?:WHEREAS|NOW, THEREFORE|IN WITNESS WHEREOF)[^.]*\.)',  # Legal boilerplate
        ]
        
        # Split text into potential clauses
        lines = text.split('\n')
        current_clause = ""
        clause_number = 1
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line starts a new clause
            is_new_clause = False
            for pattern in clause_patterns:
                if re.match(pattern, line, re.IGNORECASE):
                    is_new_clause = True
                    break
            
            # Also check for common legal section indicators
            legal_indicators = [
                'TERM', 'TERMINATION', 'PAYMENT', 'LIABILITY', 'INDEMNIFICATION',
                'CONFIDENTIALITY', 'NON-COMPETE', 'FORCE MAJEURE', 'GOVERNING LAW',
                'DISPUTE RESOLUTION', 'AMENDMENT', 'ASSIGNMENT', 'NOTICES'
            ]
            
            if any(indicator in line.upper() for indicator in legal_indicators):
                is_new_clause = True
            
            if is_new_clause and current_clause:
                # Save previous clause
                clauses.append({
                    'id': clause_number,
                    'text': current_clause.strip(),
                    'type': self._classify_clause_type(current_clause),
                    'start_line': clause_number
                })
                clause_number += 1
                current_clause = line
            else:
                current_clause += " " + line if current_clause else line
        
        # Add the last clause
        if current_clause.strip():
            clauses.append({
                'id': clause_number,
                'text': current_clause.strip(),
                'type': self._classify_clause_type(current_clause),
                'start_line': clause_number
            })
        
        return clauses
    
    def _classify_clause_type(self, clause_text: str) -> str:
        """Classify clause type based on content"""
        text_upper = clause_text.upper()
        
        if any(word in text_upper for word in ['PAYMENT', 'COMPENSATION', 'FEE', 'PRICE']):
            return 'Payment'
        elif any(word in text_upper for word in ['TERM', 'DURATION', 'EXPIRATION']):
            return 'Term'
        elif any(word in text_upper for word in ['LIABILITY', 'INDEMNIFICATION', 'DAMAGES']):
            return 'Liability'
        elif any(word in text_upper for word in ['CONFIDENTIALITY', 'NON-DISCLOSURE']):
            return 'Confidentiality'
        elif any(word in text_upper for word in ['NON-COMPETE', 'NON-SOLICITATION']):
            return 'Non-Compete'
        elif any(word in text_upper for word in ['TERMINATION', 'CANCELLATION']):
            return 'Termination'
        elif any(word in text_upper for word in ['FORCE MAJEURE', 'ACT OF GOD']):
            return 'Force Majeure'
        elif any(word in text_upper for word in ['GOVERNING LAW', 'JURISDICTION']):
            return 'Governing Law'
        elif any(word in text_upper for word in ['DISPUTE', 'ARBITRATION', 'LITIGATION']):
            return 'Dispute Resolution'
        elif any(word in text_upper for word in ['AMENDMENT', 'MODIFICATION']):
            return 'Amendment'
        elif any(word in text_upper for word in ['ASSIGNMENT', 'TRANSFER']):
            return 'Assignment'
        elif any(word in text_upper for word in ['NOTICE', 'NOTIFICATION']):
            return 'Notices'
        else:
            return 'General'
    
    def clean_text(self, text: str) -> str:
        """
        Clean and preprocess document text
        
        Args:
            text: Raw document text
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove page numbers and headers
        text = re.sub(r'Page \d+ of \d+', '', text)
        text = re.sub(r'^\d+$', '', text, flags=re.MULTILINE)
        
        # Remove common document artifacts
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]\{\}\"\']', '', text)
        
        # Normalize quotes and dashes
        text = text.replace('"', '"').replace('"', '"')
        text = text.replace('–', '-').replace('—', '-')
        
        # Remove excessive line breaks
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        
        return text.strip() 