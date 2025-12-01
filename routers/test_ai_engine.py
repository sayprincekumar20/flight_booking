# test_ai_engine.py
import asyncio
import json
from datetime import datetime
from ai_engine import AIDecisionEngine

def test_ai_engine():
    """Test the LangGraph AI engine with different personas"""
    print("🧪 Testing LangGraph AI Engine...")
    
    # Initialize engine
    engine = AIDecisionEngine()
    
    # Test data for different personas
    test_cases = [
        {
            "name": "Persona 1 - Existing Booking",
            "data": {
                "user_id": 1,
                "user_type": "existing_booking",
                "current_page": "search",
                "user_behavior": {
                    "dwell_time": {"search": 30},
                    "pages_visited": ["search"],
                    "dropoff_page": None,
                    "ancillary_purchase_history": [
                        {"items": [1, 3], "total": 500, "date": "2024-01-15"}
                    ],
                    "payment_attempts": 3,
                    "payment_success_rate": 1.0
                },
                "tracking_data": {
                    "total_sessions": 5,
                    "total_page_visits": 20
                },
                "available_offers": [
                    {"id": 1, "name": "Loyalty Bonus", "discount": 15}
                ]
            }
        },
        {
            "name": "Persona 2 - Price Sensitive",
            "data": {
                "user_id": 2,
                "user_type": "price_sensitive",
                "current_page": "flight_selection",
                "user_behavior": {
                    "dwell_time": {"flight_selection": 180, "search": 45},
                    "pages_visited": ["search", "flight_selection"],
                    "dropoff_page": "flight_selection",
                    "ancillary_purchase_history": [],
                    "payment_attempts": 1,
                    "payment_success_rate": 0.0
                },
                "tracking_data": {
                    "total_sessions": 3,
                    "total_page_visits": 8
                },
                "available_offers": [
                    {"id": 2, "name": "Early Bird Discount", "discount": 10}
                ]
            }
        },
        {
            "name": "Persona 3 - Ancillary Lover",
            "data": {
                "user_id": 3,
                "user_type": "ancillary_lover",
                "current_page": "addons",
                "user_behavior": {
                    "dwell_time": {"addons": 90, "flight_selection": 60, "search": 30},
                    "pages_visited": ["search", "flight_selection", "addons"],
                    "dropoff_page": None,
                    "ancillary_purchase_history": [
                        {"items": [1, 2, 3], "total": 800, "date": "2024-01-10"},
                        {"items": [1, 3], "total": 500, "date": "2024-01-20"}
                    ],
                    "payment_attempts": 5,
                    "payment_success_rate": 1.0
                },
                "tracking_data": {
                    "total_sessions": 8,
                    "total_page_visits": 35
                },
                "available_offers": [
                    {"id": 3, "name": "Bundle Discount", "discount": 20}
                ]
            }
        },
        {
            "name": "Persona 4 - Payment Dropoff",
            "data": {
                "user_id": 4,
                "user_type": "payment_dropoff",
                "current_page": "payment",
                "user_behavior": {
                    "dwell_time": {"payment": 120, "addons": 45, "flight_selection": 60, "search": 30},
                    "pages_visited": ["search", "flight_selection", "addons", "payment"],
                    "dropoff_page": "payment",
                    "ancillary_purchase_history": [
                        {"items": [1], "total": 300, "date": "2024-01-05"}
                    ],
                    "payment_attempts": 8,
                    "payment_success_rate": 0.3
                },
                "tracking_data": {
                    "total_sessions": 4,
                    "total_page_visits": 16
                },
                "available_offers": [
                    {"id": 4, "name": "Payment Help", "discount": 12},
                    {"id": 5, "name": "Cashback Offer", "discount": 8}
                ]
            }
        }
    ]
    
    print(f"\n📊 Running {len(test_cases)} test cases...")
    print("=" * 80)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🔹 Test Case {i}: {test_case['name']}")
        print("-" * 50)
        
        try:
            # Generate widget using LangGraph
            start_time = datetime.now()
            widget = engine.generate_widget(test_case["data"])
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Display results
            print(f"✅ Success! Processing time: {processing_time:.2f}s")
            print(f"📦 Widget Type: {widget['component_type']}")
            print(f"🎯 Priority: {widget['priority']}")
            print(f"📝 Title: {widget['title']}")
            print(f"📄 Body: {widget['body']}")
            print(f"🛎️ CTAs: {len(widget['cta_list'])} buttons")
            for cta in widget['cta_list']:
                print(f"   - {cta['label']} → {cta['action']}")
            print(f"📊 Metadata: {widget['metadata']}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("-" * 50)
    
    print(f"\n🎉 Testing completed! Check if LangGraph is working properly.")
    print("💡 If you see personalized widgets for each persona, it's working!")

def test_individual_nodes():
    """Test individual LangGraph nodes"""
    print("\n🔍 Testing Individual LangGraph Nodes...")
    
    engine = AIDecisionEngine()
    
    # Test state
    test_state = {
        "user_type": "price_sensitive",
        "current_page": "flight_selection",
        "user_behavior": {
            "dwell_time": {"flight_selection": 150},
            "pages_visited": ["search", "flight_selection"],
            "dropoff_page": "flight_selection",
            "payment_attempts": 2,
            "payment_success_rate": 0.5
        }
    }
    
    print("\n1. Testing analyze_user_context...")
    state_1 = engine.analyze_user_context(test_state.copy())
    print(f"   Context Analysis: {state_1['context_analysis']['persona']} on {state_1['context_analysis']['current_page']}")
    
    print("\n2. Testing detect_urgency_signals...")
    state_2 = engine.detect_urgency_signals(state_1.copy())
    print(f"   Urgency Signals: {state_2['urgency_analysis']['signals']}")
    
    print("\n3. Testing select_widget_strategy...")
    state_3 = engine.select_widget_strategy(state_2.copy())
    print(f"   Widget Strategy: {state_3['widget_strategy']}")

if __name__ == "__main__":
    test_ai_engine()
    test_individual_nodes()