"""
Simple test to verify the AI Data Analyst system works
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def test_imports():
    """Test that all core modules can be imported"""
    try:
        print("Testing imports...")
        
        from backend.core.data_processor import DataProcessor
        print("✅ DataProcessor imported successfully")
        
        from backend.core.analysis_engine import AnalysisEngine  
        print("✅ AnalysisEngine imported successfully")
        
        from backend.core.nlp_processor import NLPProcessor
        print("✅ NLPProcessor imported successfully")
        
        from shared.config.settings import Settings
        print("✅ Settings imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_data_loading():
    """Test data loading with sample data"""
    try:
        print("\nTesting data loading...")
        
        from backend.core.data_processor import DataProcessor
        import asyncio
        
        processor = DataProcessor()
        sample_file = "data/samples/sample_sales_data.csv"
        
        if not os.path.exists(sample_file):
            print(f"❌ Sample file not found: {sample_file}")
            return False
        
        # Load data
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        data = loop.run_until_complete(processor.load_data(sample_file))
        print(f"✅ Successfully loaded data with shape: {data.shape}")
        
        # Get basic info
        data_info = loop.run_until_complete(processor.get_data_info(data))
        print(f"✅ Data info generated: {list(data_info.keys())}")
        
        loop.close()
        return True
        
    except Exception as e:
        print(f"❌ Data loading error: {e}")
        return False

def test_analysis():
    """Test basic analysis functionality"""
    try:
        print("\nTesting analysis engine...")
        
        from backend.core.data_processor import DataProcessor
        from backend.core.analysis_engine import AnalysisEngine
        import asyncio
        
        processor = DataProcessor()
        analyzer = AnalysisEngine()
        sample_file = "data/samples/sample_sales_data.csv"
        
        # Load and analyze data
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        data = loop.run_until_complete(processor.load_data(sample_file))
        results = loop.run_until_complete(analyzer.analyze(data, 'descriptive'))
        
        print(f"✅ Analysis completed: {results['analysis_type']}")
        print(f"✅ Found {len(results['summary']['columns'])} columns")
        
        loop.close()
        return True
        
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return False

def test_nlp():
    """Test natural language processing"""
    try:
        print("\nTesting NLP processor...")
        
        from backend.core.nlp_processor import NLPProcessor
        import asyncio
        
        nlp = NLPProcessor()
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        query = "Show me the correlation between sales amount and customer age"
        context = {'available_columns': ['Sales_Amount', 'Customer_Age', 'Region']}
        
        parsed = loop.run_until_complete(nlp.parse_query(query, context))
        
        print(f"✅ Query parsed as: {parsed['analysis_type']}")
        print(f"✅ Confidence: {parsed['confidence']:.2%}")
        
        loop.close()
        return True
        
    except Exception as e:
        print(f"❌ NLP error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 AI Data Analyst System Test")
    print("=" * 40)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
    
    # Test data loading
    if not test_data_loading():
        all_passed = False
    
    # Test analysis
    if not test_analysis():
        all_passed = False
    
    # Test NLP
    if not test_nlp():
        all_passed = False
    
    print("\n" + "=" * 40)
    if all_passed:
        print("🎉 ALL TESTS PASSED! The AI Data Analyst system is working correctly!")
        print("\nYou can now:")
        print("1. Run the desktop app: python desktop/main/app.py")
        print("2. Load the sample data file: data/samples/sample_sales_data.csv")
        print("3. Try natural language queries like:")
        print("   - 'Analyze the correlation between sales and customer age'")
        print("   - 'Show me descriptive statistics'")
        print("   - 'Create a regression model to predict sales'")
    else:
        print("❌ Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()
