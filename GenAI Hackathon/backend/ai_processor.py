import os
import json
import logging
from typing import List, Dict, Any, Optional
import re
from datetime import datetime, timedelta
import requests
from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
import torch
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIProcessor:
    """Handles AI-powered analysis of legal documents"""
    
    def __init__(self, ibm_api_key: Optional[str] = None, ibm_url: Optional[str] = None):
        self.ibm_api_key = ibm_api_key or os.getenv('IBM_API_KEY')
        self.ibm_url = ibm_url or os.getenv('IBM_URL')
        
        # Initialize NER pipeline
        self.ner_pipeline = None
        self._initialize_ner()
        
        # Risk keywords for classification
        self.risk_keywords = {
            'high': [
                'unlimited liability', 'indemnification', 'penalties', 'breach',
                'termination for cause', 'liquidated damages', 'warranty',
                'force majeure', 'non-compete', 'non-solicitation', 'confidentiality'
            ],
            'medium': [
                'payment terms', 'delivery', 'performance', 'quality standards',
                'inspection', 'acceptance', 'modification', 'assignment'
            ],
            'low': [
                'notices', 'governing law', 'jurisdiction', 'entire agreement',
                'severability', 'waiver', 'counterparts', 'headings'
            ]
        }
    
    def _initialize_ner(self):
        """Initialize Named Entity Recognition pipeline"""
        try:
            # Use a legal domain NER model if available, otherwise use general NER
            model_name = "dslim/bert-base-NER"  # General NER model
            self.ner_pipeline = pipeline(
                "ner",
                model=model_name,
                aggregation_strategy="simple"
            )
            logger.info("NER pipeline initialized successfully")
        except Exception as e:
            logger.warning(f"Could not initialize NER pipeline: {e}")
            self.ner_pipeline = None
    
    def analyze_document(self, document_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive AI analysis on document
        
        Args:
            document_data: Parsed document data
            
        Returns:
            Analysis results with simplified clauses, entities, risk assessment
        """
        try:
            text = document_data['text']
            clauses = document_data.get('clauses', [])
            
            # Perform analysis
            simplified_clauses = self.simplify_clauses(clauses)
            entities = self.extract_entities(text)
            risk_assessment = self.assess_risk(clauses)
            timeline_events = self.extract_timeline_events(text, entities)
            next_steps = self.generate_next_steps(clauses, risk_assessment)
            
            return {
                'simplified_clauses': simplified_clauses,
                'entities': entities,
                'risk_assessment': risk_assessment,
                'timeline_events': timeline_events,
                'next_steps': next_steps,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in document analysis: {str(e)}")
            raise
    
    def simplify_clauses(self, clauses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Simplify legal clauses using AI
        
        Args:
            clauses: List of clause dictionaries
            
        Returns:
            List of simplified clauses
        """
        simplified_clauses = []
        
        for clause in clauses:
            try:
                original_text = clause['text']
                
                # Use IBM Granite Models for simplification if available
                if self.ibm_api_key and self.ibm_url:
                    simplified_text = self._simplify_with_ibm(original_text)
                else:
                    # Fallback to rule-based simplification
                    simplified_text = self._simplify_with_rules(original_text)
                
                simplified_clauses.append({
                    'id': clause['id'],
                    'original_text': original_text,
                    'simplified_text': simplified_text,
                    'type': clause.get('type', 'General'),
                    'complexity_score': self._calculate_complexity(original_text)
                })
                
            except Exception as e:
                logger.warning(f"Error simplifying clause {clause.get('id', 'unknown')}: {e}")
                # Add original clause as fallback
                simplified_clauses.append({
                    'id': clause['id'],
                    'original_text': clause['text'],
                    'simplified_text': clause['text'],
                    'type': clause.get('type', 'General'),
                    'complexity_score': 1.0
                })
        
        return simplified_clauses
    
    def _simplify_with_ibm(self, text: str) -> str:
        """Simplify text using IBM Granite Models"""
        try:
            headers = {
                'Authorization': f'Bearer {self.ibm_api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'model_id': 'ibm-granite-13b-instruct-v2',
                'input': f"Simplify this legal text in plain language: {text}",
                'parameters': {
                    'max_new_tokens': 500,
                    'temperature': 0.3,
                    'top_p': 0.9
                }
            }
            
            response = requests.post(
                f"{self.ibm_url}/v1/text/generation",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('results', [{}])[0].get('generated_text', text)
            else:
                logger.warning(f"IBM API request failed: {response.status_code}")
                return self._simplify_with_rules(text)
                
        except Exception as e:
            logger.warning(f"IBM API error: {e}")
            return self._simplify_with_rules(text)
    
    def _simplify_with_rules(self, text: str) -> str:
        """Rule-based text simplification"""
        # Remove legal jargon and complex phrases
        replacements = {
            r'\bhereinafter\b': 'from now on',
            r'\bwhereas\b': 'since',
            r'\bhereby\b': 'by this',
            r'\bthereof\b': 'of this',
            r'\btherein\b': 'in this',
            r'\bthereto\b': 'to this',
            r'\bprovided that\b': 'but only if',
            r'\bsubject to\b': 'depending on',
            r'\bnotwithstanding\b': 'despite',
            r'\bfor the avoidance of doubt\b': 'to be clear',
            r'\bwithout prejudice\b': 'without affecting',
            r'\bforce majeure\b': 'unforeseen circumstances',
            r'\bliquidated damages\b': 'fixed penalty',
            r'\bindemnification\b': 'compensation for losses',
            r'\bbreach of contract\b': 'breaking the agreement',
            r'\btermination for cause\b': 'ending due to violation',
            r'\bgoverning law\b': 'applicable law',
            r'\bdispute resolution\b': 'how to resolve conflicts',
            r'\bconfidentiality\b': 'keeping information private',
            r'\bnon-compete\b': 'not working for competitors',
            r'\bnon-solicitation\b': 'not poaching employees or customers'
        }
        
        simplified = text
        for pattern, replacement in replacements.items():
            simplified = re.sub(pattern, replacement, simplified, flags=re.IGNORECASE)
        
        # Break long sentences
        sentences = re.split(r'[.!?]+', simplified)
        short_sentences = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 100:
                # Split on common conjunctions
                parts = re.split(r'\s+(and|or|but|however|therefore|furthermore)\s+', sentence)
                short_sentences.extend([part.strip() for part in parts if part.strip()])
            else:
                short_sentences.append(sentence)
        
        return '. '.join(short_sentences) + '.'
    
    def _calculate_complexity(self, text: str) -> float:
        """Calculate text complexity score (0-1, higher = more complex)"""
        # Count legal terms
        legal_terms = [
            'whereas', 'hereby', 'thereof', 'therein', 'thereto', 'provided that',
            'subject to', 'notwithstanding', 'force majeure', 'liquidated damages',
            'indemnification', 'breach', 'termination', 'governing law'
        ]
        
        term_count = sum(1 for term in legal_terms if term.lower() in text.lower())
        
        # Count sentence length
        sentences = re.split(r'[.!?]+', text)
        avg_sentence_length = np.mean([len(s.split()) for s in sentences if s.strip()])
        
        # Calculate complexity score
        complexity = min(1.0, (term_count * 0.1 + avg_sentence_length * 0.01))
        
        return round(complexity, 2)
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract named entities from text
        
        Args:
            text: Document text
            
        Returns:
            Dictionary of entity types and their values
        """
        entities = {
            'parties': [],
            'dates': [],
            'amounts': [],
            'obligations': [],
            'locations': []
        }
        
        try:
            if self.ner_pipeline:
                # Use NER pipeline
                ner_results = self.ner_pipeline(text)
                
                for entity in ner_results:
                    entity_text = entity['word']
                    entity_type = entity['entity_group']
                    
                    if entity_type == 'PERSON' or entity_type == 'ORG':
                        entities['parties'].append(entity_text)
                    elif entity_type == 'DATE':
                        entities['dates'].append(entity_text)
                    elif entity_type == 'MISC':
                        # Check if it's an amount
                        if re.search(r'\$[\d,]+|\d+\s*(?:dollars?|USD|euros?|pounds?)', entity_text, re.IGNORECASE):
                            entities['amounts'].append(entity_text)
                        elif re.search(r'\b(?:shall|must|will|agree to|obligated to)\b', entity_text, re.IGNORECASE):
                            entities['obligations'].append(entity_text)
                        elif re.search(r'\b(?:in|at|from|to)\s+[A-Z][a-z]+', entity_text):
                            entities['locations'].append(entity_text)
            
            # Fallback to regex-based extraction
            self._extract_entities_regex(text, entities)
            
            # Remove duplicates
            for key in entities:
                entities[key] = list(set(entities[key]))
            
        except Exception as e:
            logger.warning(f"Error in entity extraction: {e}")
            self._extract_entities_regex(text, entities)
        
        return entities
    
    def _extract_entities_regex(self, text: str, entities: Dict[str, List[str]]):
        """Extract entities using regex patterns"""
        # Extract parties (company names, person names)
        party_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc\.|Corp\.|LLC|Ltd\.|Company|Corporation)\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:and|&)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b',
            r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b'  # Simple name pattern
        ]
        
        for pattern in party_patterns:
            matches = re.findall(pattern, text)
            entities['parties'].extend(matches)
        
        # Extract dates
        date_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b',
            r'\b\d{4}-\d{2}-\d{2}\b',
            r'\b(?:within|by|on|before|after)\s+\d+\s+(?:days?|weeks?|months?|years?)\b'
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities['dates'].extend(matches)
        
        # Extract amounts
        amount_patterns = [
            r'\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?',
            r'\d+\s*(?:dollars?|USD|euros?|pounds?|cents?)',
            r'\b\d{1,3}(?:,\d{3})*(?:\.\d{2})?\s*(?:dollars?|USD|euros?|pounds?)\b'
        ]
        
        for pattern in amount_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities['amounts'].extend(matches)
        
        # Extract obligations
        obligation_patterns = [
            r'\b(?:shall|must|will|agree to|obligated to|required to)\s+[^.]*?\.',
            r'\b(?:responsible for|liable for|duty to)\s+[^.]*?\.'
        ]
        
        for pattern in obligation_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            entities['obligations'].extend(matches)
    
    def assess_risk(self, clauses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Assess risk level for each clause
        
        Args:
            clauses: List of clause dictionaries
            
        Returns:
            Risk assessment results
        """
        risk_results = {
            'clause_risks': [],
            'overall_risk': 'low',
            'risk_score': 0.0,
            'high_risk_clauses': [],
            'medium_risk_clauses': [],
            'low_risk_clauses': []
        }
        
        total_score = 0
        clause_count = len(clauses)
        
        for clause in clauses:
            clause_text = clause['text'].lower()
            risk_level = 'low'
            risk_score = 0.0
            
            # Check for high-risk keywords
            high_risk_count = sum(1 for keyword in self.risk_keywords['high'] 
                                if keyword.lower() in clause_text)
            medium_risk_count = sum(1 for keyword in self.risk_keywords['medium'] 
                                  if keyword.lower() in clause_text)
            low_risk_count = sum(1 for keyword in self.risk_keywords['low'] 
                               if keyword.lower() in clause_text)
            
            # Calculate risk score
            risk_score = (high_risk_count * 3 + medium_risk_count * 2 + low_risk_count * 1) / 10
            risk_score = min(1.0, risk_score)
            
            # Determine risk level
            if risk_score >= 0.6:
                risk_level = 'high'
                risk_results['high_risk_clauses'].append(clause['id'])
            elif risk_score >= 0.3:
                risk_level = 'medium'
                risk_results['medium_risk_clauses'].append(clause['id'])
            else:
                risk_level = 'low'
                risk_results['low_risk_clauses'].append(clause['id'])
            
            risk_results['clause_risks'].append({
                'clause_id': clause['id'],
                'risk_level': risk_level,
                'risk_score': round(risk_score, 2),
                'clause_type': clause.get('type', 'General')
            })
            
            total_score += risk_score
        
        # Calculate overall risk
        if clause_count > 0:
            overall_score = total_score / clause_count
            risk_results['risk_score'] = round(overall_score, 2)
            
            if overall_score >= 0.6:
                risk_results['overall_risk'] = 'high'
            elif overall_score >= 0.3:
                risk_results['overall_risk'] = 'medium'
            else:
                risk_results['overall_risk'] = 'low'
        
        return risk_results
    
    def extract_timeline_events(self, text: str, entities: Dict[str, List[str]]) -> List[Dict[str, Any]]:
        """
        Extract timeline events from document
        
        Args:
            text: Document text
            entities: Extracted entities
            
        Returns:
            List of timeline events
        """
        timeline_events = []
        
        # Extract dates and associated events
        date_patterns = [
            (r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', '%m/%d/%Y'),
            (r'(\d{4}-\d{2}-\d{2})', '%Y-%m-%d'),
            (r'((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4})', '%B %d, %Y')
        ]
        
        for pattern, date_format in date_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                date_str = match.group(1)
                try:
                    # Parse date
                    if '/' in date_str:
                        if len(date_str.split('/')[-1]) == 2:
                            date_format = '%m/%d/%y'
                        else:
                            date_format = '%m/%d/%Y'
                    
                    parsed_date = datetime.strptime(date_str, date_format)
                    
                    # Extract context around the date
                    start = max(0, match.start() - 100)
                    end = min(len(text), match.end() + 100)
                    context = text[start:end]
                    
                    # Determine event type
                    event_type = 'deadline'
                    if any(word in context.lower() for word in ['start', 'begin', 'commence']):
                        event_type = 'start'
                    elif any(word in context.lower() for word in ['end', 'expire', 'terminate']):
                        event_type = 'end'
                    elif any(word in context.lower() for word in ['payment', 'due', 'invoice']):
                        event_type = 'payment'
                    elif any(word in context.lower() for word in ['review', 'renewal']):
                        event_type = 'review'
                    
                    timeline_events.append({
                        'date': parsed_date.isoformat(),
                        'date_str': date_str,
                        'event_type': event_type,
                        'context': context.strip(),
                        'description': self._extract_event_description(context)
                    })
                    
                except ValueError:
                    continue
        
        # Sort by date
        timeline_events.sort(key=lambda x: x['date'])
        
        return timeline_events
    
    def _extract_event_description(self, context: str) -> str:
        """Extract event description from context"""
        # Remove common legal phrases
        context = re.sub(r'\b(?:the|a|an|and|or|but|in|on|at|by|for|to|of|with|from)\b', '', context, flags=re.IGNORECASE)
        context = re.sub(r'\s+', ' ', context).strip()
        
        # Limit length
        if len(context) > 100:
            context = context[:97] + '...'
        
        return context
    
    def generate_next_steps(self, clauses: List[Dict[str, Any]], risk_assessment: Dict[str, Any]) -> List[str]:
        """
        Generate AI-powered next step suggestions
        
        Args:
            clauses: List of clauses
            risk_assessment: Risk assessment results
            
        Returns:
            List of next step suggestions
        """
        suggestions = []
        
        # High-risk suggestions
        if risk_assessment['overall_risk'] == 'high':
            suggestions.append("⚠️ **High Risk Detected**: Consider legal review of high-risk clauses")
            suggestions.append("📋 **Review Required**: Pay special attention to liability and indemnification clauses")
        
        # Payment-related suggestions
        payment_clauses = [c for c in clauses if c.get('type') == 'Payment']
        if payment_clauses:
            suggestions.append("💰 **Payment Terms**: Verify payment schedules and amounts are acceptable")
        
        # Timeline suggestions
        if any(c.get('type') == 'Term' for c in clauses):
            suggestions.append("📅 **Timeline Review**: Check contract duration and renewal terms")
        
        # Compliance suggestions
        if any(c.get('type') == 'Confidentiality' for c in clauses):
            suggestions.append("🔒 **Confidentiality**: Ensure confidentiality terms align with your policies")
        
        # General suggestions
        suggestions.append("📝 **Documentation**: Keep copies of all communications and amendments")
        suggestions.append("👥 **Stakeholder Review**: Share analysis with relevant team members")
        
        return suggestions 