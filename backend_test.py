import requests
import sys
import json
from datetime import datetime

class RobotSongsAPITester:
    def __init__(self, base_url="https://authenticity-labs.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {}
        if data and not files:
            headers['Content-Type'] = 'application/json'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files, timeout=60)
                else:
                    response = requests.post(url, json=data, headers=headers, timeout=60)

            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                    self.test_results.append({
                        "test": name,
                        "status": "PASSED",
                        "response_status": response.status_code,
                        "response_data": response_data
                    })
                    return success, response_data
                except:
                    self.test_results.append({
                        "test": name,
                        "status": "PASSED",
                        "response_status": response.status_code,
                        "response_data": response.text
                    })
                    return success, response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                self.test_results.append({
                    "test": name,
                    "status": "FAILED",
                    "expected_status": expected_status,
                    "actual_status": response.status_code,
                    "response": response.text[:200]
                })
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.test_results.append({
                "test": name,
                "status": "ERROR",
                "error": str(e)
            })
            return False, {}

    def test_root_endpoint(self):
        """Test GET /api/ endpoint"""
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )
        if success and isinstance(response, dict):
            expected_message = "Robot Songs API v1.0"
            if response.get("message") == expected_message:
                print(f"   ✅ Correct message: {response.get('message')}")
                return True
            else:
                print(f"   ❌ Unexpected message: {response.get('message')}")
                return False
        return success

    def test_analyze_url(self, test_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"):
        """Test POST /api/analyze/url endpoint"""
        success, response = self.run_test(
            "URL Analysis (AI-Only Mode)",
            "POST",
            "analyze/url",
            200,
            data={"url": test_url}
        )
        
        if success and isinstance(response, dict):
            # Check required fields
            required_fields = [
                "id", "track_name", "source_type", "source_value", "timestamp",
                "authenticity_score", "vocal_purity", "instrumental_logic", 
                "spectral_consistency", "confidence_score", "verdict", 
                "summary", "waveform_data", "artifact_segments", "dsp_analyzed"
            ]
            
            missing_fields = [field for field in required_fields if field not in response]
            if missing_fields:
                print(f"   ❌ Missing fields: {missing_fields}")
                return False, None
            
            # NEW: Check that URL analysis does NOT use DSP
            if response.get("dsp_analyzed") != False:
                print(f"   ❌ Expected dsp_analyzed=false for URL analysis, got {response.get('dsp_analyzed')}")
                return False, None
            
            # NEW: Check that forensic_detail is null for URL analysis
            if response.get("forensic_detail") is not None:
                print(f"   ❌ Expected forensic_detail=null for URL analysis, got {response.get('forensic_detail')}")
                return False, None
            
            # Validate data types and ranges
            score_fields = ["authenticity_score", "vocal_purity", "instrumental_logic", 
                          "spectral_consistency", "confidence_score"]
            for field in score_fields:
                value = response.get(field)
                if not isinstance(value, (int, float)) or not (0 <= value <= 100):
                    print(f"   ❌ Invalid {field}: {value} (should be 0-100)")
                    return False, None
            
            if not isinstance(response.get("waveform_data"), list):
                print(f"   ❌ waveform_data should be a list")
                return False, None
                
            if not isinstance(response.get("artifact_segments"), list):
                print(f"   ❌ artifact_segments should be a list")
                return False, None
            
            print(f"   ✅ All required fields present and valid")
            print(f"   ✅ Track: {response.get('track_name')}")
            print(f"   ✅ Authenticity Score: {response.get('authenticity_score')}%")
            print(f"   ✅ Verdict: {response.get('verdict')}")
            print(f"   ✅ DSP Analyzed: {response.get('dsp_analyzed')} (AI-only mode)")
            print(f"   ✅ Forensic Detail: {response.get('forensic_detail')} (null for URL)")
            
            return True, response.get("id")
        
        return success, None

    def test_get_history(self):
        """Test GET /api/history endpoint"""
        success, response = self.run_test(
            "Get History",
            "GET",
            "history",
            200
        )
        
        if success and isinstance(response, list):
            print(f"   ✅ History contains {len(response)} scans")
            if len(response) > 0:
                # Check first scan structure
                scan = response[0]
                required_fields = ["id", "track_name", "source_type", "timestamp", 
                                 "authenticity_score", "verdict"]
                missing_fields = [field for field in required_fields if field not in scan]
                if missing_fields:
                    print(f"   ❌ Missing fields in history item: {missing_fields}")
                    return False, None
                print(f"   ✅ History structure is valid")
                return True, response[0].get("id") if response else None
            return True, None
        
        return success, None

    def test_get_certificate(self, scan_id):
        """Test GET /api/history/{id}/certificate endpoint"""
        if not scan_id:
            print("⚠️  Skipping certificate test - no scan ID available")
            return True
            
        success, response = self.run_test(
            "Get Certificate with DSP Data",
            "GET",
            f"history/{scan_id}/certificate",
            200
        )
        
        if success and isinstance(response, str):
            if "ROBOT SONGS - CERTIFICATE OF AUTHENTICITY" in response:
                print(f"   ✅ Certificate format is correct")
                print(f"   ✅ Certificate length: {len(response)} characters")
                
                # NEW: Check for DSP forensic section in certificate
                if "DSP FORENSIC ANALYSIS" in response:
                    print(f"   ✅ Certificate includes DSP forensic analysis section")
                    
                    # Check for key DSP metrics in certificate
                    dsp_indicators = [
                        "MFCC Stability", "Vocal Jitter", "Vocal Shimmer", 
                        "Neural Haze", "Detection Triggers"
                    ]
                    found_indicators = [ind for ind in dsp_indicators if ind in response]
                    print(f"   ✅ DSP indicators found: {len(found_indicators)}/{len(dsp_indicators)}")
                else:
                    print(f"   ⚠️  Certificate missing DSP forensic analysis section")
                
                return True
            else:
                print(f"   ❌ Certificate format is incorrect")
                return False
        
        return success

    def test_analyze_file(self):
        """Test POST /api/analyze/file endpoint with a real WAV file for DSP analysis"""
        # Use the generated test WAV file
        try:
            with open('/tmp/test.wav', 'rb') as f:
                wav_content = f.read()
            files = {'file': ('test.wav', wav_content, 'audio/wav')}
        except FileNotFoundError:
            print("   ⚠️  Test WAV file not found, using dummy content")
            dummy_content = b"dummy audio content for testing"
            files = {'file': ('test_audio.mp3', dummy_content, 'audio/mpeg')}
        
        success, response = self.run_test(
            "File Analysis with DSP Forensics",
            "POST",
            "analyze/file",
            200,
            files=files
        )
        
        if success and isinstance(response, dict):
            # Check required fields (same as URL analysis)
            required_fields = [
                "id", "track_name", "source_type", "source_value", "timestamp",
                "authenticity_score", "vocal_purity", "instrumental_logic", 
                "spectral_consistency", "confidence_score", "verdict", 
                "summary", "waveform_data", "artifact_segments", "dsp_analyzed"
            ]
            
            missing_fields = [field for field in required_fields if field not in response]
            if missing_fields:
                print(f"   ❌ Missing fields: {missing_fields}")
                return False
            
            if response.get("source_type") != "file":
                print(f"   ❌ Expected source_type 'file', got '{response.get('source_type')}'")
                return False
            
            # NEW: Check DSP analysis flag
            if not response.get("dsp_analyzed"):
                print(f"   ❌ Expected dsp_analyzed=true for file upload, got {response.get('dsp_analyzed')}")
                return False
            
            # NEW: Check forensic_detail structure
            forensic_detail = response.get("forensic_detail")
            if not forensic_detail:
                print(f"   ❌ Missing forensic_detail for file upload")
                return False
            
            # Check all required forensic sub-analyses
            required_forensic_fields = [
                "mfcc_analysis", "jitter_shimmer", "breath_detection", 
                "neural_haze", "codec_analysis", "prosody_drift",
                "detection_triggers", "forensic_confidence"
            ]
            
            missing_forensic = [field for field in required_forensic_fields if field not in forensic_detail]
            if missing_forensic:
                print(f"   ❌ Missing forensic fields: {missing_forensic}")
                return False
            
            print(f"   ✅ File analysis completed successfully")
            print(f"   ✅ Track: {response.get('track_name')}")
            print(f"   ✅ DSP Analyzed: {response.get('dsp_analyzed')}")
            print(f"   ✅ Forensic detail contains all sub-analyses")
            
            # Check some specific forensic data
            mfcc = forensic_detail.get("mfcc_analysis", {})
            if "mean_variance" in mfcc:
                print(f"   ✅ MFCC mean variance: {mfcc.get('mean_variance')}")
            
            triggers = forensic_detail.get("detection_triggers", [])
            print(f"   ✅ Detection triggers: {len(triggers)} found")
            
            fc = forensic_detail.get("forensic_confidence", {})
            if "overall" in fc:
                print(f"   ✅ Overall forensic confidence: {fc.get('overall')}%")
            
            return True
        
        return success

def main():
    print("🤖 Robot Songs API Testing Suite")
    print("=" * 50)
    
    tester = RobotSongsAPITester()
    scan_id = None
    
    # Test 1: Root endpoint
    tester.test_root_endpoint()
    
    # Test 2: URL analysis
    url_success, url_scan_id = tester.test_analyze_url()
    if url_scan_id:
        scan_id = url_scan_id
    
    # Test 3: File analysis
    tester.test_analyze_file()
    
    # Test 4: Get history
    history_success, history_scan_id = tester.test_get_history()
    if not scan_id and history_scan_id:
        scan_id = history_scan_id
    
    # Test 5: Get certificate
    tester.test_get_certificate(scan_id)
    
    # Print final results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        failed_tests = [result for result in tester.test_results if result["status"] != "PASSED"]
        for test in failed_tests:
            print(f"   - {test['test']}: {test['status']}")
        return 1

if __name__ == "__main__":
    sys.exit(main())