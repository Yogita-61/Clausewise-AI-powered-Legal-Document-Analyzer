import re
import string
from typing import List, Dict, Any
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextProcessor:
    """Text processing utilities for legal documents"""
    
    def __init__(self):
        # Download required NLTK data
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
        
        self.stop_words = set(stopwords.words('english'))
        
        # Legal-specific stop words to keep
        self.legal_important_words = {
            'shall', 'must', 'will', 'may', 'should', 'hereby', 'whereas',
            'party', 'parties', 'agreement', 'contract', 'terms', 'conditions',
            'liability', 'damages', 'payment', 'termination', 'confidentiality',
            'indemnification', 'breach', 'default', 'notice', 'governing'
        }
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        
        Args:
            text: Raw text input
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Convert to string if needed
        text = str(text)
        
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
        text = text.replace('…', '...')
        
        # Remove excessive line breaks
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        
        # Normalize spacing around punctuation
        text = re.sub(r'\s+([.,;:!?])', r'\1', text)
        text = re.sub(r'([.,;:!?])\s*([A-Z])', r'\1 \2', text)
        
        return text.strip()
    
    def extract_sentences(self, text: str) -> List[str]:
        """
        Extract sentences from text
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        try:
            sentences = sent_tokenize(text)
            return [s.strip() for s in sentences if s.strip()]
        except Exception as e:
            logger.warning(f"Error extracting sentences: {e}")
            # Fallback to simple sentence splitting
            return [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    
    def extract_paragraphs(self, text: str) -> List[str]:
        """
        Extract paragraphs from text
        
        Args:
            text: Input text
            
        Returns:
            List of paragraphs
        """
        paragraphs = re.split(r'\n\s*\n', text)
        return [p.strip() for p in paragraphs if p.strip()]
    
    def remove_stop_words(self, text: str, keep_legal_terms: bool = True) -> str:
        """
        Remove stop words from text
        
        Args:
            text: Input text
            keep_legal_terms: Whether to keep legal-specific important words
            
        Returns:
            Text with stop words removed
        """
        words = word_tokenize(text.lower())
        
        if keep_legal_terms:
            # Keep legal important words
            filtered_words = [
                word for word in words 
                if word not in self.stop_words or word in self.legal_important_words
            ]
        else:
            filtered_words = [word for word in words if word not in self.stop_words]
        
        return ' '.join(filtered_words)
    
    def extract_legal_terms(self, text: str) -> List[str]:
        """
        Extract legal terms from text
        
        Args:
            text: Input text
            
        Returns:
            List of legal terms found
        """
        legal_terms = [
            'whereas', 'hereby', 'thereof', 'therein', 'thereto', 'provided that',
            'subject to', 'notwithstanding', 'force majeure', 'liquidated damages',
            'indemnification', 'breach of contract', 'termination for cause',
            'governing law', 'dispute resolution', 'confidentiality',
            'non-compete', 'non-solicitation', 'entire agreement', 'severability',
            'waiver', 'counterparts', 'amendment', 'assignment', 'notice',
            'default', 'cure period', 'material breach', 'good faith',
            'best efforts', 'reasonable', 'substantial', 'material'
        ]
        
        found_terms = []
        text_lower = text.lower()
        
        for term in legal_terms:
            if term in text_lower:
                found_terms.append(term)
        
        return found_terms
    
    def calculate_readability_score(self, text: str) -> Dict[str, float]:
        """
        Calculate readability scores for text
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with readability scores
        """
        sentences = self.extract_sentences(text)
        words = word_tokenize(text.lower())
        
        # Filter out punctuation
        words = [word for word in words if word.isalpha()]
        
        if not sentences or not words:
            return {
                'flesch_reading_ease': 0.0,
                'flesch_kincaid_grade': 0.0,
                'gunning_fog': 0.0,
                'smog': 0.0
            }
        
        # Count syllables (simplified)
        syllable_count = sum(self._count_syllables(word) for word in words)
        
        # Calculate scores
        avg_sentence_length = len(words) / len(sentences)
        avg_syllables_per_word = syllable_count / len(words)
        
        # Flesch Reading Ease
        flesch_ease = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
        flesch_ease = max(0, min(100, flesch_ease))
        
        # Flesch-Kincaid Grade Level
        flesch_grade = (0.39 * avg_sentence_length) + (11.8 * avg_syllables_per_word) - 15.59
        flesch_grade = max(0, flesch_grade)
        
        # Gunning Fog Index
        complex_words = sum(1 for word in words if self._count_syllables(word) > 2)
        fog_index = 0.4 * ((avg_sentence_length + complex_words) / len(sentences) * 100)
        fog_index = max(0, fog_index)
        
        # SMOG Index
        smog_index = 1.043 * (complex_words ** 0.5) + 3.1291
        smog_index = max(0, smog_index)
        
        return {
            'flesch_reading_ease': round(flesch_ease, 2),
            'flesch_kincaid_grade': round(flesch_grade, 2),
            'gunning_fog': round(fog_index, 2),
            'smog': round(smog_index, 2)
        }
    
    def _count_syllables(self, word: str) -> int:
        """
        Count syllables in a word (simplified)
        
        Args:
            word: Input word
            
        Returns:
            Number of syllables
        """
        word = word.lower()
        count = 0
        vowels = "aeiouy"
        on_vowel = False
        
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not on_vowel:
                count += 1
            on_vowel = is_vowel
        
        # Adjust for words ending in 'e'
        if word.endswith('e'):
            count -= 1
        
        return max(1, count)
    
    def extract_dates(self, text: str) -> List[str]:
        """
        Extract dates from text
        
        Args:
            text: Input text
            
        Returns:
            List of date strings found
        """
        date_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',  # MM/DD/YYYY or MM-DD-YYYY
            r'\b\d{4}-\d{2}-\d{2}\b',  # YYYY-MM-DD
            r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b',
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},?\s+\d{4}\b',
            r'\b(?:within|by|on|before|after)\s+\d+\s+(?:days?|weeks?|months?|years?)\b'
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        
        return list(set(dates))  # Remove duplicates
    
    def extract_amounts(self, text: str) -> List[str]:
        """
        Extract monetary amounts from text
        
        Args:
            text: Input text
            
        Returns:
            List of amount strings found
        """
        amount_patterns = [
            r'\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?',  # $1,234.56
            r'\d+\s*(?:dollars?|USD|euros?|pounds?|cents?)',  # 1000 dollars
            r'\b\d{1,3}(?:,\d{3})*(?:\.\d{2})?\s*(?:dollars?|USD|euros?|pounds?)\b'
        ]
        
        amounts = []
        for pattern in amount_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            amounts.extend(matches)
        
        return list(set(amounts))  # Remove duplicates
    
    def extract_parties(self, text: str) -> List[str]:
        """
        Extract party names from text
        
        Args:
            text: Input text
            
        Returns:
            List of party names found
        """
        party_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Inc\.|Corp\.|LLC|Ltd\.|Company|Corporation)\b',
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:and|&)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b',
            r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b'  # Simple name pattern
        ]
        
        parties = []
        for pattern in party_patterns:
            matches = re.findall(pattern, text)
            parties.extend(matches)
        
        return list(set(parties))  # Remove duplicates 