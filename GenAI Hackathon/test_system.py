#!/usr/bin/env python3
"""
Test script for Legal Document Analysis System
"""

import os
import sys
import tempfile
from pathlib import Path

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_document_parser():
    """Test document parser functionality"""
    print("🧪 Testing Document Parser...")
    
    try:
        from backend.document_parser import DocumentParser
        
        parser = DocumentParser()
        
        # Test with sample text
        sample_text = """
        SERVICE AGREEMENT
        
        This Agreement is entered into between ABC Corp and XYZ Inc.
        
        1. TERM: This agreement shall commence on January 1, 2024.
        
        2. PAYMENT: Client shall pay $10,000 per month.
        
        3. CONFIDENTIALITY: Both parties agree to maintain confidentiality.
        """
        
        # Test text cleaning
        cleaned_text = parser.clean_text(sample_text)
        assert len(cleaned_text) > 0
        print("✅ Text cleaning works")
        
        # Test clause extraction
        clauses = parser.extract_clauses(cleaned_text)
        assert len(clauses) > 0
        print(f"✅ Extracted {len(clauses)} clauses")
        
        return True
        
    except Exception as e:
        print(f"❌ Document parser test failed: {e}")
        return False

def test_ai_processor():
    """Test AI processor functionality"""
    print("🧪 Testing AI Processor...")
    
    try:
        from backend.ai_processor import AIProcessor
        
        ai_processor = AIProcessor()
        
        # Test with sample clauses
        sample_clauses = [
            {
                'id': 1,
                'text': 'Client shall pay $10,000 per month for services rendered.',
                'type': 'Payment'
            },
            {
                'id': 2,
                'text': 'Both parties agree to maintain confidentiality of proprietary information.',
                'type': 'Confidentiality'
            }
        ]
        
        # Test clause simplification
        simplified = ai_processor.simplify_clauses(sample_clauses)
        assert len(simplified) == len(sample_clauses)
        print("✅ Clause simplification works")
        
        # Test risk assessment
        risk_assessment = ai_processor.assess_risk(sample_clauses)
        assert 'overall_risk' in risk_assessment
        print("✅ Risk assessment works")
        
        # Test entity extraction
        sample_text = "Client shall pay $10,000 per month starting January 1, 2024."
        entities = ai_processor.extract_entities(sample_text)
        assert 'amounts' in entities
        print("✅ Entity extraction works")
        
        return True
        
    except Exception as e:
        print(f"❌ AI processor test failed: {e}")
        return False

def test_data_processor():
    """Test data processor functionality"""
    print("🧪 Testing Data Processor...")
    
    try:
        from backend.data_processor import DataProcessor
        
        data_processor = DataProcessor()
        
        # Test with sample data
        sample_document_data = {
            'file_path': 'test.txt',
            'file_type': 'txt',
            'metadata': {'title': 'Test Document'}
        }
        
        sample_analysis_results = {
            'simplified_clauses': [
                {
                    'id': 1,
                    'original_text': 'Original text',
                    'simplified_text': 'Simplified text',
                    'type': 'Payment',
                    'complexity_score': 0.5
                }
            ],
            'risk_assessment': {
                'overall_risk': 'medium',
                'risk_score': 0.4,
                'clause_risks': []
            },
            'entities': {
                'parties': ['ABC Corp'],
                'amounts': ['$10,000'],
                'dates': ['January 1, 2024']
            },
            'timeline_events': [],
            'next_steps': ['Review payment terms']
        }
        
        # Test result processing
        structured_results = data_processor.process_analysis_results(
            sample_document_data, sample_analysis_results
        )
        
        assert 'summary' in structured_results
        assert 'visualization_data' in structured_results
        print("✅ Result processing works")
        
        return True
        
    except Exception as e:
        print(f"❌ Data processor test failed: {e}")
        return False

def test_sample_document():
    """Test with the sample contract document"""
    print("🧪 Testing with Sample Document...")
    
    try:
        from backend.document_parser import DocumentParser
        from backend.ai_processor import AIProcessor
        from backend.data_processor import DataProcessor
        
        # Initialize components
        parser = DocumentParser()
        ai_processor = AIProcessor()
        data_processor = DataProcessor()
        
        # Read sample document
        sample_file = Path("sample_contract.txt")
        if not sample_file.exists():
            print("⚠️ Sample contract not found, skipping test")
            return True
        
        with open(sample_file, 'r', encoding='utf-8') as f:
            sample_text = f.read()
        
        # Process document
        document_data = {
            'text': parser.clean_text(sample_text),
            'file_path': str(sample_file),
            'file_type': 'txt',
            'metadata': {'title': 'Sample Contract'}
        }
        
        # Extract clauses
        document_data['clauses'] = parser.extract_clauses(document_data['text'])
        print(f"✅ Extracted {len(document_data['clauses'])} clauses from sample document")
        
        # Perform AI analysis
        analysis_results = ai_processor.analyze_document(document_data)
        print("✅ AI analysis completed")
        
        # Process results
        structured_results = data_processor.process_analysis_results(
            document_data, analysis_results
        )
        print("✅ Results processed")
        
        # Verify results
        summary = structured_results.get('summary', {})
        print(f"📊 Summary: {summary.get('total_clauses', 0)} clauses, "
              f"Risk: {summary.get('overall_risk', 'unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Sample document test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Running Legal Document Analysis System Tests")
    print("=" * 60)
    
    tests = [
        test_document_parser,
        test_ai_processor,
        test_data_processor,
        test_sample_document
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print()
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            print()
    
    print("=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
        print("\n📋 To run the application:")
        print("   streamlit run app.py")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 