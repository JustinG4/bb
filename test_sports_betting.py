#!/usr/bin/env python3
"""
Test script for Sports Betting Analysis API
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_sports_betting_analysis():
    """Test the sports betting analysis endpoint"""
    print("🏈 Testing Sports Betting Analysis...")
    
    test_queries = [
        {"query": "Italian Soccer", "expected_leagues": ["Serie A", "Serie B"]},
        {"query": "Premier League", "expected_leagues": ["Premier League"]},
        {"query": "Spanish Soccer", "expected_leagues": ["La Liga"]}
    ]
    
    for test_case in test_queries:
        print(f"\n🔍 Testing query: '{test_case['query']}'")
        print("-" * 50)
        
        try:
            # Make request to sports betting analysis endpoint
            response = requests.post(
                f"{BASE_URL}/sports-betting/analyze/",
                json={
                    "query": test_case["query"],
                    "advanced_analysis": True
                },
                headers={"Content-Type": "application/json"}
            )
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                print(f"✅ Query: {data['query']}")
                print(f"✅ League: {data['league']}")
                print(f"✅ Session ID: {data['session_id']}")
                print(f"✅ Total Matches Analyzed: {data['total_matches_analyzed']}")
                print(f"✅ Confidence Level: {data['confidence_level']}")
                
                # Display Serie A matches
                if data['serie_a_matches']:
                    print(f"\n📊 Serie A Matches ({len(data['serie_a_matches'])}):")
                    for match in data['serie_a_matches'][:3]:  # Show first 3
                        print(f"   • {match['match']} | {match['date']}")
                        print(f"     Prediction: {match['prediction']} ({match['predicted_score']})")
                        print(f"     Feasibility: {match['feasibility_score']}%")
                        print(f"     Reasoning: {match['reasoning'][:100]}...")
                
                # Display Parlay Locks
                if data['parlay_locks']:
                    print(f"\n🎯 Parlay Locks ({len(data['parlay_locks'])}):")
                    for parlay in data['parlay_locks'][:2]:  # Show first 2
                        print(f"   • Combination: {', '.join(parlay['combination'])}")
                        print(f"     Odds: {parlay['total_odds']} | Feasibility: {parlay['feasibility']}%")
                        print(f"     $100 Payout: ${parlay['payout'].get('$100', 'N/A')}")
                
                # Display Single Bet Locks
                if data['single_bet_locks']:
                    print(f"\n🔒 Single Bet Locks ({len(data['single_bet_locks'])}):")
                    for lock in data['single_bet_locks'][:2]:  # Show first 2
                        print(f"   • {lock['match']} - {lock['feasibility_score']}% Feasible")
                        print(f"     {lock['reasoning'][:150]}...")
                
                return True
            else:
                print(f"❌ Error: {response.status_code}")
                if response.text:
                    print(f"   Response: {response.text}")
                return False
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection failed - Is the server running?")
            return False
        except Exception as e:
            print(f"❌ Error: {e}")
            return False

def test_betting_history():
    """Test the betting analysis history endpoint"""
    print("\n📊 Testing Betting History...")
    
    try:
        response = requests.get(f"{BASE_URL}/sports-betting/history/")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            history = response.json()
            print(f"✅ History entries: {len(history)}")
            
            if history:
                print("Recent analyses:")
                for entry in history[-3:]:  # Show last 3
                    print(f"   • Query: '{entry['query']}'")
                    print(f"     Session: {entry['session_id'][:8]}...")
                    print(f"     Matches: {entry['total_matches']}")
                    print(f"     Confidence: {entry['confidence_level']}")
            
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_health_check():
    """Test the health check endpoint"""
    print("\n💓 Testing Health Check...")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status: {data['status']}")
            print(f"✅ Services: {data['services']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Server not running - Please start the server first")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_api_info():
    """Test the API info endpoint"""
    print("\n📋 Testing API Info...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Version: {data['version']}")
            print(f"✅ Endpoints: {len(data['endpoints'])}")
            print(f"✅ Features: {len(data['features'])}")
            
            print("Available endpoints:")
            for endpoint in data['endpoints']:
                print(f"   • {endpoint}")
            
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run all sports betting tests"""
    print("🧪 Testing Mulah Sports Betting API")
    print("=" * 60)
    
    # Wait for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    tests = [
        ("Health Check", test_health_check),
        ("API Info", test_api_info),
        ("Sports Betting Analysis", test_sports_betting_analysis),
        ("Betting History", test_betting_history),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running: {test_name}")
        print("=" * 40)
        
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Sports Betting API is working correctly.")
        print("\n💡 Try these queries in your frontend:")
        print("   • 'Italian Soccer' - Get Serie A and Serie B analysis")
        print("   • 'Premier League' - Get English Premier League analysis")
        print("   • 'Spanish Soccer' - Get La Liga analysis")
    else:
        print("⚠️  Some tests failed. Check the server logs for details.")
    
    print(f"\n🌐 API Documentation: {BASE_URL}/docs")
    print(f"🔍 Health Check: {BASE_URL}/health")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

