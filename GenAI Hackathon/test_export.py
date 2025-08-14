#!/usr/bin/env python3
"""
Test script for export functionality
"""

import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_export_functionality():
    """Test export functionality"""
    print("🧪 Testing Export Functionality...")
    
    try:
        from backend.data_processor import DataProcessor
        
        data_processor = DataProcessor()
        
        # Create sample structured results
        sample_results = {
            'document_info': {
                'filename': 'test_contract.txt',
                'file_type': 'txt',
                'upload_timestamp': '2024-01-15T10:00:00'
            },
            'analysis_results': {
                'simplified_clauses': [
                    {
                        'id': 1,
                        'original_text': 'Client shall pay $25,000 per month.',
                        'simplified_text': 'The client must pay $25,000 every month.',
                        'type': 'Payment',
                        'complexity_score': 0.3
                    },
                    {
                        'id': 2,
                        'original_text': 'Both parties agree to maintain confidentiality.',
                        'simplified_text': 'Both sides promise to keep information private.',
                        'type': 'Confidentiality',
                        'complexity_score': 0.2
                    }
                ],
                'risk_assessment': {
                    'overall_risk': 'medium',
                    'risk_score': 0.45,
                    'clause_risks': [
                        {
                            'clause_id': 1,
                            'risk_level': 'medium',
                            'risk_score': 0.4,
                            'clause_type': 'Payment'
                        },
                        {
                            'clause_id': 2,
                            'risk_level': 'low',
                            'risk_score': 0.2,
                            'clause_type': 'Confidentiality'
                        }
                    ]
                },
                'entities': {
                    'parties': ['TECHNOLOGY SOLUTIONS INC.', 'GLOBAL ENTERPRISES LLC'],
                    'amounts': ['$25,000'],
                    'dates': ['January 15, 2024'],
                    'obligations': ['shall pay', 'agree to maintain']
                },
                'timeline_events': [
                    {
                        'date': '2024-01-15T00:00:00',
                        'date_str': 'January 15, 2024',
                        'event_type': 'start',
                        'description': 'Agreement commencement',
                        'context': 'This Agreement shall commence on January 15, 2024'
                    }
                ],
                'next_steps': [
                    'Review payment terms',
                    'Verify confidentiality requirements'
                ]
            },
            'summary': {
                'total_clauses': 2,
                'overall_risk': 'medium',
                'risk_score': 0.45,
                'high_risk_clauses': 0,
                'medium_risk_clauses': 1,
                'low_risk_clauses': 1,
                'parties_identified': 2,
                'amounts_identified': 1,
                'timeline_events': 1
            }
        }
        
        # Test JSON export
        print("📄 Testing JSON export...")
        json_path = data_processor.export_results(sample_results, 'json')
        assert os.path.exists(json_path)
        print(f"✅ JSON export successful: {json_path}")
        
        # Test Excel export
        print("📊 Testing Excel export...")
        excel_path = data_processor.export_results(sample_results, 'excel')
        assert os.path.exists(excel_path)
        print(f"✅ Excel export successful: {excel_path}")
        
        # Test CSV export
        print("📋 Testing CSV export...")
        csv_path = data_processor.export_results(sample_results, 'csv')
        assert os.path.exists(csv_path)
        print(f"✅ CSV export successful: {csv_path}")
        
        # Verify file sizes
        json_size = os.path.getsize(json_path)
        excel_size = os.path.getsize(excel_path)
        csv_size = os.path.getsize(csv_path)
        
        print(f"📊 File sizes:")
        print(f"   JSON: {json_size} bytes")
        print(f"   Excel: {excel_size} bytes")
        print(f"   CSV: {csv_size} bytes")
        
        # Clean up test files
        for file_path in [json_path, excel_path, csv_path]:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"🗑️ Cleaned up: {file_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Export test failed: {e}")
        return False

def main():
    """Run export tests"""
    print("🚀 Testing Legal Document Analysis Export Functionality")
    print("=" * 60)
    
    if test_export_functionality():
        print("\n🎉 All export tests passed!")
        print("\n📋 Export Features Available:")
        print("• **JSON Export**: Complete analysis results in structured JSON format")
        print("• **Excel Export**: Multiple sheets with clauses, risks, entities, timeline")
        print("• **CSV Export**: Combined data in CSV format with section identifiers")
        print("\n💡 How to use:")
        print("1. Run the Streamlit app: streamlit run app.py")
        print("2. Upload and analyze a document")
        print("3. Scroll to the 'Export Results' section")
        print("4. Select your preferred format and click download")
    else:
        print("⚠️ Export tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main() 