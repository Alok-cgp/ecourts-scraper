"""
Test script for eCourts Scraper
Run this to test basic functionality
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ecourts_scraper_enhanced import ECourtsScraper
from datetime import datetime

def test_session_initialization():
    """Test if session can be initialized"""
    print("\n" + "="*60)
    print("TEST 1: Session Initialization")
    print("="*60)
    
    try:
        scraper = ECourtsScraper()
        print("✓ Session initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to initialize session: {e}")
        return False

def test_cnr_search():
    """Test CNR search functionality"""
    print("\n" + "="*60)
    print("TEST 2: CNR Search")
    print("="*60)
    
    try:
        scraper = ECourtsScraper()
        
        # Test with a sample CNR (replace with actual CNR for real testing)
        test_cnr = "DLNW01-123456-2023"
        print(f"Testing with CNR: {test_cnr}")
        print("Note: This may fail if CNR doesn't exist - that's expected")
        
        result = scraper.search_by_cnr(test_cnr)
        
        if result:
            print(f"✓ Search executed successfully")
            print(f"  Found: {result.get('found')}")
            print(f"  Case ID: {result.get('case_id')}")
            return True
        else:
            print("✗ Search returned no results")
            return False
            
    except Exception as e:
        print(f"✗ CNR search failed: {e}")
        return False

def test_case_details_search():
    """Test case details search functionality"""
    print("\n" + "="*60)
    print("TEST 3: Case Details Search")
    print("="*60)
    
    try:
        scraper = ECourtsScraper()
        
        # Test with sample case details
        test_case_type = "CS"
        test_case_number = "123"
        test_case_year = "2023"
        
        print(f"Testing with: {test_case_type}/{test_case_number}/{test_case_year}")
        print("Note: This may fail if case doesn't exist - that's expected")
        
        result = scraper.search_by_case_details(
            test_case_type, test_case_number, test_case_year
        )
        
        if result:
            print(f"✓ Search executed successfully")
            print(f"  Found: {result.get('found')}")
            print(f"  Case ID: {result.get('case_id')}")
            return True
        else:
            print("✗ Search returned no results")
            return False
            
    except Exception as e:
        print(f"✗ Case details search failed: {e}")
        return False

def test_date_normalization():
    """Test date normalization"""
    print("\n" + "="*60)
    print("TEST 4: Date Normalization")
    print("="*60)
    
    try:
        scraper = ECourtsScraper()
        
        test_dates = [
            "17-10-2025",
            "17/10/2025",
            "2025-10-17",
            "17.10.2025"
        ]
        
        expected = "17-10-2025"
        
        all_passed = True
        for date in test_dates:
            result = scraper._normalize_date(date)
            status = "✓" if result == expected else "✗"
            print(f"{status} {date} -> {result}")
            if result != expected:
                all_passed = False
        
        if all_passed:
            print("✓ All date formats normalized correctly")
        else:
            print("✗ Some date formats failed")
        
        return all_passed
        
    except Exception as e:
        print(f"✗ Date normalization failed: {e}")
        return False

def test_file_operations():
    """Test file save operations"""
    print("\n" + "="*60)
    print("TEST 5: File Operations")
    print("="*60)
    
    try:
        scraper = ECourtsScraper()
        
        test_data = {
            'test': 'data',
            'timestamp': datetime.now().isoformat(),
            'numbers': [1, 2, 3],
            'nested': {'key': 'value'}
        }
        
        # Test JSON save
        json_file = scraper.save_to_file(test_data, 'test_output_json', 'json')
        if json_file and os.path.exists(json_file):
            print(f"✓ JSON file saved: {json_file}")
            os.remove(json_file)  # Cleanup
        else:
            print("✗ JSON file save failed")
            return False
        
        # Test TXT save
        txt_file = scraper.save_to_file(test_data, 'test_output_txt', 'txt')
        if txt_file and os.path.exists(txt_file):
            print(f"✓ TXT file saved: {txt_file}")
            os.remove(txt_file)  # Cleanup
        else:
            print("✗ TXT file save failed")
            return False
        
        print("✓ All file operations successful")
        return True
        
    except Exception as e:
        print(f"✗ File operations failed: {e}")
        return False

def test_directory_creation():
    """Test directory creation"""
    print("\n" + "="*60)
    print("TEST 6: Directory Creation")
    print("="*60)
    
    try:
        required_dirs = ['output', 'downloads']
        all_exist = True
        
        for dir_name in required_dirs:
            if os.path.exists(dir_name):
                print(f"✓ {dir_name}/ directory exists")
            else:
                print(f"✗ {dir_name}/ directory missing")
                all_exist = False
        
        return all_exist
        
    except Exception as e:
        print(f"✗ Directory check failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("  eCourts Scraper - Test Suite")
    print("="*60)
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests = [
        ("Session Initialization", test_session_initialization),
        ("CNR Search", test_cnr_search),
        ("Case Details Search", test_case_details_search),
        ("Date Normalization", test_date_normalization),
        ("File Operations", test_file_operations),
        ("Directory Creation", test_directory_creation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("  TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "="*60)
    print(f"Results: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)