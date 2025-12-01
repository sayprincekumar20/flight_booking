# # ai_engine.py
# import os
# import json
# from typing import Dict, Any, List, Optional
# from langgraph.graph import StateGraph
# from groq import Groq
# from datetime import datetime
# import logging

# # Set up logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# class AIDecisionEngine:
#     def __init__(self):
#         # Initialize Groq client
#         api_key = os.getenv("GROQ_API_KEY")
#         if not api_key:
#             logger.warning("GROQ_API_KEY not found. Using mock mode.")
#             self.mock_mode = True
#         else:
#             self.client = Groq(api_key=api_key)
#             self.mock_mode = False
        
#         self.graph = self.build_decision_graph()
#         logger.info("AI Decision Engine initialized")
    
#     def build_decision_graph(self) -> StateGraph:
#         """Build the complete LangGraph workflow for AI decisions"""
#         graph = StateGraph()
        
#         # Add all decision nodes
#         graph.add_node("analyze_user_context", self.analyze_user_context)
#         graph.add_node("detect_urgency_signals", self.detect_urgency_signals)
#         graph.add_node("select_widget_strategy", self.select_widget_strategy)
#         graph.add_node("generate_personalized_content", self.generate_personalized_content)
#         graph.add_node("apply_business_rules", self.apply_business_rules)
#         graph.add_node("format_final_output", self.format_final_output)
        
#         # Define the workflow edges
#         graph.add_edge("analyze_user_context", "detect_urgency_signals")
#         graph.add_edge("detect_urgency_signals", "select_widget_strategy")
#         graph.add_edge("select_widget_strategy", "generate_personalized_content")
#         graph.add_edge("generate_personalized_content", "apply_business_rules")
#         graph.add_edge("apply_business_rules", "format_final_output")
        
#         # Set entry point
#         graph.set_entry_point("analyze_user_context")
        
#         return graph
    
#     def analyze_user_context(self, state: Dict[str, Any]) -> Dict[str, Any]:
#         """Node 1: Comprehensive user context analysis"""
#         logger.info("Analyzing user context...")
        
#         user_behavior = state.get("user_behavior", {})
#         current_page = state["current_page"]
#         user_type = state["user_type"]
        
#         # Calculate session metrics
#         dwell_times = user_behavior.get("dwell_time", {})
#         current_dwell = dwell_times.get(current_page, 0)
#         total_dwell_time = sum(dwell_times.values())
        
#         # Analyze journey progression
#         pages_visited = user_behavior.get("pages_visited", [])
#         journey_completion = len(pages_visited) / 4 if pages_visited else 0  # 4 pages total
        
#         context_analysis = {
#             "persona": user_type,
#             "current_page": current_page,
#             "dwell_time": {
#                 "current": current_dwell,
#                 "total": total_dwell_time,
#                 "average": total_dwell_time / len(dwell_times) if dwell_times else 0
#             },
#             "journey_progress": {
#                 "pages_visited": pages_visited,
#                 "completion_rate": journey_completion,
#                 "current_step": len(pages_visited)
#             },
#             "behavior_patterns": {
#                 "dropoff_history": user_behavior.get("dropoff_page"),
#                 "ancillary_history": user_behavior.get("ancillary_purchase_history", []),
#                 "payment_behavior": {
#                     "attempts": user_behavior.get("payment_attempts", 0),
#                     "success_rate": user_behavior.get("payment_success_rate", 0)
#                 },
#                 "frequent_routes": self.extract_frequent_routes(user_behavior),
#                 "preferred_ancillaries": self.extract_preferred_ancillaries(user_behavior)
#             },
#             "timestamp": datetime.utcnow().isoformat()
#         }
        
#         state["context_analysis"] = context_analysis
#         logger.info(f"Context analysis completed for {user_type} on {current_page}")
#         return state
    
#     def extract_frequent_routes(self, user_behavior: Dict) -> List[str]:
#         """Extract frequently traveled routes from history"""
#         # This would typically query booking history
#         # For now, return mock data
#         return ["DEL-BOM", "BOM-GOI"]
    
#     def extract_preferred_ancillaries(self, user_behavior: Dict) -> List[str]:
#         """Extract preferred ancillary services"""
#         history = user_behavior.get("ancillary_purchase_history", [])
#         preferred = []
        
#         for purchase in history:
#             items = purchase.get("items", [])
#             preferred.extend(items)
        
#         # Return unique items
#         return list(set(preferred))[:3]  # Top 3 preferences
    
#     def detect_urgency_signals(self, state: Dict[str, Any]) -> Dict[str, Any]:
#         """Node 2: Detect urgency and engagement signals"""
#         logger.info("Detecting urgency signals...")
        
#         context = state["context_analysis"]
#         current_page = context["current_page"]
#         dwell_time = context["dwell_time"]["current"]
#         behavior_patterns = context["behavior_patterns"]
        
#         urgency_signals = []
#         engagement_level = "medium"
        
#         # Page-specific urgency detection
#         if current_page == "flight_selection":
#             if dwell_time > 120:
#                 urgency_signals.append("extended_price_comparison")
#                 engagement_level = "high"
#             if behavior_patterns.get("dropoff_history") == "flight_selection":
#                 urgency_signals.append("historical_dropoff_risk")
        
#         elif current_page == "payment":
#             if dwell_time > 60:
#                 urgency_signals.append("payment_hesitation")
#                 engagement_level = "high"
#             if behavior_patterns["payment_behavior"]["success_rate"] < 0.5:
#                 urgency_signals.append("low_payment_success")
        
#         elif current_page == "addons":
#             if len(behavior_patterns["preferred_ancillaries"]) > 0:
#                 urgency_signals.append("repeat_ancillary_customer")
#                 engagement_level = "high"
        
#         elif current_page == "search":
#             if context["journey_progress"]["completion_rate"] > 0.7:
#                 urgency_signals.append("returning_customer")
        
#         # Add seasonal/holiday urgency
#         if self.is_peak_season():
#             urgency_signals.append("peak_travel_season")
        
#         state["urgency_analysis"] = {
#             "signals": urgency_signals,
#             "engagement_level": engagement_level,
#             "requires_immediate_action": len(urgency_signals) > 0
#         }
        
#         logger.info(f"Detected urgency signals: {urgency_signals}")
#         return state
    
#     def is_peak_season(self) -> bool:
#         """Check if current time is peak travel season"""
#         # Simple implementation - check if within holiday months
#         current_month = datetime.now().month
#         return current_month in [12, 1, 5, 6]  # Dec, Jan, May, June
    
#     def select_widget_strategy(self, state: Dict[str, Any]) -> Dict[str, Any]:
#         """Node 3: Select widget type and strategy based on analysis"""
#         logger.info("Selecting widget strategy...")
        
#         context = state["context_analysis"]
#         urgency = state["urgency_analysis"]
#         current_page = context["current_page"]
#         persona = context["persona"]
        
#         # Widget selection matrix
#         widget_strategies = {
#             "search": {
#                 "existing_booking": {"type": "popup", "position": "center", "size": "medium"},
#                 "price_sensitive": {"type": "banner", "position": "top", "size": "small"},
#                 "ancillary_lover": {"type": "banner", "position": "top", "size": "small"},
#                 "payment_dropoff": {"type": "banner", "position": "top", "size": "small"},
#                 "new_user": {"type": "tooltip", "position": "inline", "size": "small"}
#             },
#             "flight_selection": {
#                 "existing_booking": {"type": "sidepanel", "position": "right", "size": "medium"},
#                 "price_sensitive": {"type": "popup", "position": "center", "size": "medium"},
#                 "ancillary_lover": {"type": "banner", "position": "top", "size": "small"},
#                 "payment_dropoff": {"type": "banner", "position": "top", "size": "small"},
#                 "new_user": {"type": "sidepanel", "position": "right", "size": "medium"}
#             },
#             "addons": {
#                 "existing_booking": {"type": "banner", "position": "top", "size": "medium"},
#                 "price_sensitive": {"type": "tooltip", "position": "inline", "size": "small"},
#                 "ancillary_lover": {"type": "popup", "position": "center", "size": "large"},
#                 "payment_dropoff": {"type": "banner", "position": "top", "size": "small"},
#                 "new_user": {"type": "sidepanel", "position": "right", "size": "medium"}
#             },
#             "payment": {
#                 "existing_booking": {"type": "banner", "position": "top", "size": "small"},
#                 "price_sensitive": {"type": "sidepanel", "position": "right", "size": "medium"},
#                 "ancillary_lover": {"type": "banner", "position": "top", "size": "small"},
#                 "payment_dropoff": {"type": "popup", "position": "center", "size": "medium"},
#                 "new_user": {"type": "sidepanel", "position": "right", "size": "medium"}
#             }
#         }
        
#         # Get strategy for current page and persona
#         page_strategies = widget_strategies.get(current_page, {})
#         strategy = page_strategies.get(persona, page_strategies.get("new_user", {
#             "type": "banner", "position": "top", "size": "small"
#         }))
        
#         # Adjust based on urgency
#         if urgency["requires_immediate_action"]:
#             strategy["type"] = "popup"  # Upgrade to popup for urgency
#             strategy["priority"] = "high"
#         else:
#             strategy["priority"] = "medium"
        
#         state["widget_strategy"] = strategy
#         logger.info(f"Selected widget strategy: {strategy}")
#         return state
    
#     def generate_personalized_content(self, state: Dict[str, Any]) -> Dict[str, Any]:
#         """Node 4: Generate personalized content using Groq LLM"""
#         logger.info("Generating personalized content with Groq...")
        
#         if self.mock_mode:
#             # Use mock responses when Groq is not available
#             state["llm_content"] = self.generate_mock_content(state)
#             return state
        
#         try:
#             prompt = self.build_llm_prompt(state)
            
#             response = self.client.chat.completions.create(
#                 model="openai/gpt-oss-120b",  # You can also use "mixtral-8x7b-32768"
#                 messages=[{"role": "user", "content": prompt}],
#                 temperature=0.7,
#                 max_tokens=800,
#                 response_format={"type": "json_object"}
#             )
            
#             llm_content = response.choices[0].message.content
#             parsed_content = self.parse_llm_response(llm_content)
            
#             state["llm_content"] = parsed_content
#             logger.info("Successfully generated content with Groq")
            
#         except Exception as e:
#             logger.error(f"Groq API error: {e}")
#             # Fallback to mock content
#             state["llm_content"] = self.generate_mock_content(state)
        
#         return state
    
#     def build_llm_prompt(self, state: Dict[str, Any]) -> str:
#         """Build comprehensive prompt for Groq LLM"""
#         context = state["context_analysis"]
#         urgency = state["urgency_analysis"]
#         strategy = state["widget_strategy"]
        
#         persona = context["persona"]
#         current_page = context["current_page"]
#         dwell_time = context["dwell_time"]["current"]
#         behavior_patterns = context["behavior_patterns"]
        
#         prompt = f"""
#         You are an AI personalization engine for an airline booking website. 
#         Generate highly personalized, engaging content for a user based on their behavior and context.
        
#         CRITICAL CONTEXT:
#         - User Persona: {persona}
#         - Current Page: {current_page}
#         - Current Dwell Time: {dwell_time} seconds
#         - Urgency Signals: {', '.join(urgency['signals'])}
#         - Engagement Level: {urgency['engagement_level']}
#         - Widget Type: {strategy['type']}
#         - Preferred Ancillaries: {', '.join(behavior_patterns['preferred_ancillaries'])}
#         - Payment Success Rate: {behavior_patterns['payment_behavior']['success_rate'] * 100}%
        
#         PERSONA BEHAVIOR PROFILE:
#         {self.get_detailed_persona_profile(persona)}
        
#         PAGE OBJECTIVES:
#         {self.get_page_objectives(current_page)}
        
#         URGENCY CONTEXT:
#         {self.get_urgency_context(urgency['signals'])}
        
#         Generate a JSON response with the following structure:
#         {{
#             "title": "Engaging title (max 6 words, include emoji if appropriate)",
#             "body": "Personalized message (2-3 sentences max, very concise and persuasive)",
#             "cta_list": [
#                 {{"label": "Primary action button", "action": "action_name"}},
#                 {{"label": "Secondary action", "action": "action_name"}}
#             ],
#             "tone": "friendly/urgent/reassuring/excited",
#             "personalization_elements": ["element1", "element2"],
#             "urgency_level": "low/medium/high"
#         }}
        
#         IMPORTANT GUIDELINES:
#         - Be specific and personalized based on the user's history
#         - Create appropriate urgency without being pushy
#         - Offer clear value propositions
#         - Use emojis sparingly but effectively
#         - Keep language conversational and helpful
#         - Align with the widget type and page context
        
#         Respond ONLY with valid JSON. No additional text.
#         """
        
#         return prompt
    
#     def get_detailed_persona_profile(self, persona: str) -> str:
#         """Get detailed persona description for LLM prompt"""
#         profiles = {
#             "existing_booking": """
#             This user has upcoming flights. They might be:
#             - Managing existing bookings
#             - Adding services to current trips
#             - Booking additional travel
#             - Feeling loyal to the airline
#             Approach: Helpful, acknowledging their status, offering upgrades
#             """,
#             "price_sensitive": """
#             This user compares prices extensively and often drops off at flight selection:
#             - Highly conscious of price changes
#             - Responds to urgency and scarcity
#             - Needs reassurance about value
#             Approach: Create urgency, highlight savings, price protection
#             """,
#             "ancillary_lover": """
#             This user frequently purchases add-ons and has clear preferences:
#             - Values convenience and personalization
#             - Likely to repeat previous choices
#             - Appreciates bundled offers
#             Approach: Recommend bundles, highlight favorites, offer discounts
#             """,
#             "payment_dropoff": """
#             This user hesitates or fails at payment stage:
#             - May have payment method issues
#             - Needs reassurance and incentives
#             - Values payment flexibility
#             Approach: Offer payment help, discounts, multiple options
#             """
#         }
#         return profiles.get(persona, "General user looking for flight options")
    
#     def get_page_objectives(self, page: str) -> str:
#         """Get page-specific objectives for LLM"""
#         objectives = {
#             "search": "Help user find and select flights. Build excitement about travel.",
#             "flight_selection": "Help user choose the best flight option. Create urgency for booking.",
#             "addons": "Increase ancillary revenue. Personalize travel experience.",
#             "payment": "Complete booking successfully. Reduce drop-offs. Build trust."
#         }
#         return objectives.get(page, "Assist user in booking process")
    
#     def get_urgency_context(self, signals: List[str]) -> str:
#         """Get context about urgency signals for LLM"""
#         if not signals:
#             return "No urgent signals detected. Focus on helpful guidance."
        
#         context_map = {
#             "extended_price_comparison": "User is taking long to compare prices - highlight best value",
#             "historical_dropoff_risk": "User has dropped off here before - provide extra reassurance",
#             "payment_hesitation": "User is hesitating at payment - offer help and incentives",
#             "repeat_ancillary_customer": "User loves add-ons - recommend their favorites",
#             "peak_travel_season": "Prices may rise soon - create booking urgency"
#         }
        
#         contexts = [context_map.get(signal, "") for signal in signals if signal in context_map]
#         return ". ".join([c for c in contexts if c])
    
#     def generate_mock_content(self, state: Dict[str, Any]) -> Dict[str, Any]:
#         """Generate mock content when Groq is unavailable"""
#         context = state["context_analysis"]
#         persona = context["persona"]
#         current_page = context["current_page"]
        
#         # Mock content templates
#         mock_content = {
#             "existing_booking": {
#                 "search": {
#                     "title": "Welcome Back! ✈️",
#                     "body": "We see you have an upcoming trip to Mumbai. Would you like to manage your booking or add extra services?",
#                     "cta_list": [
#                         {"label": "Manage Booking", "action": "manage_existing"},
#                         {"label": "Add Services", "action": "add_services"}
#                     ],
#                     "tone": "friendly",
#                     "urgency_level": "medium"
#                 }
#             },
#             "price_sensitive": {
#                 "flight_selection": {
#                     "title": "Great Deal Alert! 💰",
#                     "body": "These prices are likely to increase soon due to high demand. Book now to secure your seats at current rates.",
#                     "cta_list": [
#                         {"label": "Book Now & Save", "action": "book_now"},
#                         {"label": "View Price Trend", "action": "price_trend"}
#                     ],
#                     "tone": "urgent",
#                     "urgency_level": "high"
#                 }
#             },
#             "ancillary_lover": {
#                 "addons": {
#                     "title": "Your Favorite Combo 🎁",
#                     "body": "Based on your travel history, we recommend your usual preferences: Window seat + Veg meal + Extra baggage. Save 15% with this bundle!",
#                     "cta_list": [
#                         {"label": "Apply Bundle", "action": "apply_bundle"},
#                         {"label": "Customize", "action": "customize_options"}
#                     ],
#                     "tone": "excited",
#                     "urgency_level": "medium"
#                 }
#             },
#             "payment_dropoff": {
#                 "payment": {
#                     "title": "Almost There! 💳",
#                     "body": "Complete your payment securely and get ₹200 instant cashback. Your selected seats are reserved for the next 10 minutes.",
#                     "cta_list": [
#                         {"label": "Pay with UPI - Save ₹200", "action": "upi_offer"},
#                         {"label": "Credit Card - 10% Off", "action": "card_offer"}
#                     ],
#                     "tone": "reassuring",
#                     "urgency_level": "high"
#                 }
#             }
#         }
        
#         # Get persona-specific content or default
#         persona_content = mock_content.get(persona, {})
#         page_content = persona_content.get(current_page, {
#             "title": "Personalized Offer 🌟",
#             "body": "We have special recommendations to enhance your travel experience!",
#             "cta_list": [{"label": "View Offers", "action": "view_offers"}],
#             "tone": "friendly",
#             "urgency_level": "medium"
#         })
        
#         return page_content
    
#     def parse_llm_response(self, llm_content: str) -> Dict[str, Any]:
#         """Parse and validate LLM response"""
#         try:
#             # Clean the response
#             content = llm_content.strip()
            
#             # Remove code blocks if present
#             if content.startswith("```json"):
#                 content = content[7:]
#             if content.endswith("```"):
#                 content = content[:-3]
            
#             parsed = json.loads(content)
            
#             # Validate required fields
#             required_fields = ["title", "body", "cta_list"]
#             for field in required_fields:
#                 if field not in parsed:
#                     raise ValueError(f"Missing required field: {field}")
            
#             # Ensure CTA list is properly formatted
#             if not isinstance(parsed["cta_list"], list):
#                 parsed["cta_list"] = [{"label": "Continue", "action": "continue"}]
            
#             return parsed
            
#         except (json.JSONDecodeError, ValueError) as e:
#             logger.error(f"Failed to parse LLM response: {e}")
#             # Return safe fallback
#             return {
#                 "title": "Travel Smart ✈️",
#                 "body": "We have personalized recommendations to make your journey better!",
#                 "cta_list": [{"label": "Explore Offers", "action": "view_offers"}],
#                 "tone": "friendly",
#                 "urgency_level": "medium"
#             }
    
#     def apply_business_rules(self, state: Dict[str, Any]) -> Dict[str, Any]:
#         """Node 5: Apply business rules and constraints"""
#         logger.info("Applying business rules...")
        
#         llm_content = state["llm_content"]
#         strategy = state["widget_strategy"]
#         context = state["context_analysis"]
        
#         # Apply business logic constraints
#         modified_content = llm_content.copy()
        
#         # Ensure CTAs are appropriate for the page
#         current_page = context["current_page"]
#         if current_page == "payment":
#             # Add payment-specific enhancements
#             for cta in modified_content["cta_list"]:
#                 if "offer" in cta["action"] or "save" in cta["label"].lower():
#                     cta["label"] = f"🎁 {cta['label']}"  # Add offer emoji
        
#         # Limit number of CTAs based on widget size
#         max_ctas = {"small": 2, "medium": 3, "large": 4}
#         max_allowed = max_ctas.get(strategy["size"], 2)
#         if len(modified_content["cta_list"]) > max_allowed:
#             modified_content["cta_list"] = modified_content["cta_list"][:max_allowed]
        
#         # Add timestamp for tracking
#         modified_content["generated_at"] = datetime.utcnow().isoformat()
#         modified_content["ai_version"] = "langgraph-v1.0"
        
#         state["validated_content"] = modified_content
#         return state
    
#     def format_final_output(self, state: Dict[str, Any]) -> Dict[str, Any]:
#         """Node 6: Format final output for API response"""
#         logger.info("Formatting final output...")
        
#         strategy = state["widget_strategy"]
#         content = state["validated_content"]
#         context = state["context_analysis"]
        
#         # Create final widget configuration
#         final_output = {
#             "component_type": strategy["type"],
#             "title": content["title"],
#             "body": content["body"],
#             "cta_list": content["cta_list"],
#             "priority": strategy["priority"],
#             "position": strategy["position"],
#             "metadata": {
#                 "persona": context["persona"],
#                 "page": context["current_page"],
#                 "engagement_level": state["urgency_analysis"]["engagement_level"],
#                 "urgency_signals": state["urgency_analysis"]["signals"],
#                 "generation_source": "groq_llm" if not self.mock_mode else "mock_fallback"
#             }
#         }
        
#         # Add icon based on persona and urgency
#         final_output["icon"] = self.get_widget_icon(
#             context["persona"], 
#             state["urgency_analysis"]["urgency_level"]
#         )
        
#         state["final_output"] = final_output
#         logger.info("Final output formatted successfully")
#         return state
    
#     def get_widget_icon(self, persona: str, urgency: str) -> str:
#         """Get appropriate icon for widget"""
#         base_icons = {
#             "existing_booking": "✈️",
#             "price_sensitive": "💰",
#             "ancillary_lover": "🎁",
#             "payment_dropoff": "💳"
#         }
        
#         urgency_modifiers = {
#             "low": "",
#             "medium": "⭐",
#             "high": "🔥"
#         }
        
#         base_icon = base_icons.get(persona, "🌟")
#         modifier = urgency_modifiers.get(urgency, "")
        
#         return f"{base_icon}{modifier}"
    
#     def generate_widget(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
#         """Main method to generate AI widget using LangGraph"""
#         logger.info(f"Starting AI widget generation for user {user_data.get('user_id', 'unknown')}")
        
#         try:
#             # Initialize state for LangGraph
#             initial_state = {
#                 "user_type": user_data["user_type"],
#                 "current_page": user_data["current_page"],
#                 "user_behavior": user_data.get("user_behavior", {}),
#                 "tracking_data": user_data.get("tracking_data", {}),
#                 "available_offers": user_data.get("available_offers", []),
#                 "user_id": user_data.get("user_id", "unknown")
#             }
            
#             # Execute the complete graph
#             final_state = self.graph.run(initial_state)
            
#             logger.info("AI widget generation completed successfully")
#             return final_state["final_output"]
            
#         except Exception as e:
#             logger.error(f"Error in AI widget generation: {e}")
#             # Return emergency fallback
#             return self.get_emergency_fallback(user_data)
    
#     def get_emergency_fallback(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
#         """Emergency fallback when everything fails"""
#         return {
#             "component_type": "banner",
#             "title": "Welcome! 🌟",
#             "body": "We're here to help you find the best flight options.",
#             "cta_list": [{"label": "Continue", "action": "continue"}],
#             "priority": "medium",
#             "position": "top",
#             "icon": "✈️",
#             "metadata": {
#                 "persona": user_data.get("user_type", "new_user"),
#                 "page": user_data.get("current_page", "search"),
#                 "engagement_level": "medium",
#                 "urgency_signals": [],
#                 "generation_source": "emergency_fallback"
#             }
#         }


# # Singleton instance
# ai_engine = AIDecisionEngine()

# ai_engine.py
import os
import json
from typing import Dict, Any, List, Optional
from langgraph.graph import StateGraph
from groq import Groq
from datetime import datetime
import logging
from dotenv import load_dotenv


# Load environment variables from .env file in project root
env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(env_path)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIDecisionEngine:
    def __init__(self):
        # Initialize Groq client
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            logger.warning("GROQ_API_KEY not found. Using mock mode.")
            self.mock_mode = True
        else:
            self.client = Groq(api_key=api_key)
            self.mock_mode = False
        
        self.graph = self.build_decision_graph()
        logger.info("AI Decision Engine initialized")
    
    def build_decision_graph(self) -> StateGraph:
        """Build the complete LangGraph workflow for AI decisions"""
        # StateGraph typically expects a State class, but many versions accept None
        # and allow adding nodes directly. We'll create a simple StateGraph instance.
        graph = StateGraph(dict)  # pass a dict-like state container type
        
        # Add all decision nodes
        graph.add_node("analyze_user_context", self.analyze_user_context)     
        graph.add_node("detect_urgency_signals", self.detect_urgency_signals)
        graph.add_node("select_widget_strategy", self.select_widget_strategy)
        graph.add_node("generate_personalized_content", self.generate_personalized_content)
        graph.add_node("apply_business_rules", self.apply_business_rules)
        graph.add_node("format_final_output", self.format_final_output)
        
        # Define the workflow edges
        graph.add_edge("analyze_user_context", "detect_urgency_signals")
        graph.add_edge("detect_urgency_signals", "select_widget_strategy")
        graph.add_edge("select_widget_strategy", "generate_personalized_content")
        graph.add_edge("generate_personalized_content", "apply_business_rules")
        graph.add_edge("apply_business_rules", "format_final_output")
        
        # Set entry point
        graph.set_entry_point("analyze_user_context")
        
        return graph
    
    def analyze_user_context(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node 1: Comprehensive user context analysis"""
        logger.info("Analyzing user context...")
        
        user_behavior = state.get("user_behavior", {})
        current_page = state["current_page"]
        user_type = state["user_type"]
        
        # Calculate session metrics
        dwell_times = user_behavior.get("dwell_time", {})
        current_dwell = dwell_times.get(current_page, 0)
        total_dwell_time = sum(dwell_times.values())
        
        # Analyze journey progression
        pages_visited = user_behavior.get("pages_visited", [])
        journey_completion = len(pages_visited) / 4 if pages_visited else 0  # 4 pages total
        
        context_analysis = {
            "persona": user_type,
            "current_page": current_page,
            "dwell_time": {
                "current": current_dwell,
                "total": total_dwell_time,
                "average": total_dwell_time / len(dwell_times) if dwell_times else 0
            },
            "journey_progress": {
                "pages_visited": pages_visited,
                "completion_rate": journey_completion,
                "current_step": len(pages_visited)
            },
            "behavior_patterns": {
                "dropoff_history": user_behavior.get("dropoff_page"),
                "ancillary_history": user_behavior.get("ancillary_purchase_history", []),
                "payment_behavior": {
                    "attempts": user_behavior.get("payment_attempts", 0),
                    "success_rate": user_behavior.get("payment_success_rate", 0)
                },
                "frequent_routes": self.extract_frequent_routes(user_behavior),
                "preferred_ancillaries": self.extract_preferred_ancillaries(user_behavior)
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        state["context_analysis"] = context_analysis
        logger.info(f"Context analysis completed for {user_type} on {current_page}")
        return state
    
    def extract_frequent_routes(self, user_behavior: Dict) -> List[str]:
        """Extract frequently traveled routes from history"""
        # This would typically query booking history
        # For now, return mock data
        return ["DEL-BOM", "BOM-GOI"]
    
    def extract_preferred_ancillaries(self, user_behavior: Dict) -> List[str]:
        """Extract preferred ancillary services"""
        history = user_behavior.get("ancillary_purchase_history", [])
        preferred = []
        
        for purchase in history:
            items = purchase.get("items", [])
            preferred.extend(items)
        
        # Return unique items
        return list(set(preferred))[:3]  # Top 3 preferences
    
    def detect_urgency_signals(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node 2: Detect urgency and engagement signals"""
        logger.info("Detecting urgency signals...")
        
        context = state["context_analysis"]
        current_page = context["current_page"]
        dwell_time = context["dwell_time"]["current"]
        behavior_patterns = context["behavior_patterns"]
        
        urgency_signals = []
        engagement_level = "medium"
        
        # Page-specific urgency detection
        if current_page == "flight_selection":
            if dwell_time > 120:
                urgency_signals.append("extended_price_comparison")
                engagement_level = "high"
            if behavior_patterns.get("dropoff_history") == "flight_selection":
                urgency_signals.append("historical_dropoff_risk")
        
        elif current_page == "payment":
            if dwell_time > 60:
                urgency_signals.append("payment_hesitation")
                engagement_level = "high"
            if behavior_patterns["payment_behavior"]["success_rate"] < 0.5:
                urgency_signals.append("low_payment_success")
        
        elif current_page == "addons":
            if len(behavior_patterns["preferred_ancillaries"]) > 0:
                urgency_signals.append("repeat_ancillary_customer")
                engagement_level = "high"
        
        elif current_page == "search":
            if context["journey_progress"]["completion_rate"] > 0.7:
                urgency_signals.append("returning_customer")
        
        # Add seasonal/holiday urgency
        if self.is_peak_season():
            urgency_signals.append("peak_travel_season")
        
        # Derive an urgency_level field (important — other nodes expect this)
        if engagement_level == "high" or len(urgency_signals) >= 1:
            urgency_level = "high"
        elif engagement_level == "medium":
            urgency_level = "medium"
        else:
            urgency_level = "low"
        
        state["urgency_analysis"] = {
            "signals": urgency_signals,
            "engagement_level": engagement_level,
            "requires_immediate_action": len(urgency_signals) > 0,
            "urgency_level": urgency_level
        }
        
        logger.info(f"Detected urgency signals: {urgency_signals} (level: {urgency_level})")
        return state
    
    def is_peak_season(self) -> bool:
        """Check if current time is peak travel season"""
        # Simple implementation - check if within holiday months
        current_month = datetime.now().month
        return current_month in [11, 1, 5, 6]  # Dec, Jan, May, June
    
    def select_widget_strategy(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node 3: Select widget type and strategy based on analysis"""
        logger.info("Selecting widget strategy...")
        
        context = state["context_analysis"]
        urgency = state["urgency_analysis"]
        current_page = context["current_page"]
        persona = context["persona"]
        
        # Widget selection matrix
        widget_strategies = {
            "search": {
                "existing_booking": {"type": "popup", "position": "center", "size": "medium"},
                "price_sensitive": {"type": "banner", "position": "top", "size": "small"},
                "ancillary_lover": {"type": "banner", "position": "top", "size": "small"},
                "payment_dropoff": {"type": "banner", "position": "top", "size": "small"},
                "new_user": {"type": "tooltip", "position": "inline", "size": "small"}
            },
            "flight_selection": {
                "existing_booking": {"type": "sidepanel", "position": "right", "size": "medium"},
                "price_sensitive": {"type": "popup", "position": "center", "size": "medium"},
                "ancillary_lover": {"type": "banner", "position": "top", "size": "small"},
                "payment_dropoff": {"type": "banner", "position": "top", "size": "small"},
                "new_user": {"type": "sidepanel", "position": "right", "size": "medium"}
            },
            "addons": {
                "existing_booking": {"type": "banner", "position": "top", "size": "medium"},
                "price_sensitive": {"type": "tooltip", "position": "inline", "size": "small"},
                "ancillary_lover": {"type": "popup", "position": "center", "size": "large"},
                "payment_dropoff": {"type": "banner", "position": "top", "size": "small"},
                "new_user": {"type": "sidepanel", "position": "right", "size": "medium"}
            },
            "payment": {
                "existing_booking": {"type": "banner", "position": "top", "size": "small"},
                "price_sensitive": {"type": "sidepanel", "position": "right", "size": "medium"},
                "ancillary_lover": {"type": "banner", "position": "top", "size": "small"},
                "payment_dropoff": {"type": "popup", "position": "center", "size": "medium"},
                "new_user": {"type": "sidepanel", "position": "right", "size": "medium"}
            }
        }
        
        # Get strategy for current page and persona
        page_strategies = widget_strategies.get(current_page, {})
        strategy = page_strategies.get(persona, page_strategies.get("new_user", {
            "type": "banner", "position": "top", "size": "small"
        }))
        
        # Adjust based on urgency
        if urgency["requires_immediate_action"]:
            strategy["type"] = "popup"  # Upgrade to popup for urgency
            strategy["priority"] = "high"
        else:
            strategy["priority"] = "medium"
        
        state["widget_strategy"] = strategy
        logger.info(f"Selected widget strategy: {strategy}")
        return state
    
    def generate_personalized_content(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node 4: Generate personalized content using Groq LLM"""
        logger.info("Generating personalized content with Groq...")
        
        if self.mock_mode:
            # Use mock responses when Groq is not available
            state["llm_content"] = self.generate_mock_content(state)
            return state
        
        try:
            prompt = self.build_llm_prompt(state)
            
            response = self.client.chat.completions.create(
                model="openai/gpt-oss-120b",  #llm_model
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=800,
                response_format={"type": "json_object"}
            )
            
            llm_content = response.choices[0].message.content
            parsed_content = self.parse_llm_response(llm_content)
            
            state["llm_content"] = parsed_content
            logger.info("Successfully generated content with Groq")
            
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            # Fallback to mock content
            state["llm_content"] = self.generate_mock_content(state)
        
        return state
    
    def build_llm_prompt(self, state: Dict[str, Any]) -> str:
        """Build comprehensive prompt for Groq LLM"""
        context = state["context_analysis"]
        urgency = state["urgency_analysis"]
        strategy = state["widget_strategy"]
        
        persona = context["persona"]
        current_page = context["current_page"]
        dwell_time = context["dwell_time"]["current"]
        behavior_patterns = context["behavior_patterns"]
        
        prompt = f"""
        You are an AI personalization engine for an airline booking website. 
        Generate highly personalized, engaging content for a user based on their behavior and context.
        
        CRITICAL CONTEXT:
        - User Persona: {persona}
        - Current Page: {current_page}
        - Current Dwell Time: {dwell_time} seconds
        - Urgency Signals: {', '.join(urgency['signals'])}
        - Engagement Level: {urgency['engagement_level']}
        - Widget Type: {strategy['type']}
        - Preferred Ancillaries: {', '.join(behavior_patterns['preferred_ancillaries'])}
        - Payment Success Rate: {behavior_patterns['payment_behavior']['success_rate'] * 100}%
        
        PERSONA BEHAVIOR PROFILE:
        {self.get_detailed_persona_profile(persona)}
        
        PAGE OBJECTIVES:
        {self.get_page_objectives(current_page)}
        
        URGENCY CONTEXT:
        {self.get_urgency_context(urgency['signals'])}
        
        Generate a JSON response with the following structure:
        {{
            "title": "Engaging title (max 6 words, include emoji if appropriate)",
            "body": "Personalized message (2-3 sentences max, very concise and persuasive)",
            "cta_list": [
                {{"label": "Primary action button", "action": "action_name"}},
                {{"label": "Secondary action", "action": "action_name"}}
            ],
            "tone": "friendly/urgent/reassuring/excited",
            "personalization_elements": ["element1", "element2"],
            "urgency_level": "low/medium/high"
        }}
        
        IMPORTANT GUIDELINES:
        - Be specific and personalized based on the user's history
        - Create appropriate urgency without being pushy
        - Offer clear value propositions
        - Use emojis sparingly but effectively
        - Keep language conversational and helpful
        - Align with the widget type and page context
        
        Respond ONLY with valid JSON. No additional text.
        """
        
        return prompt
    
    def get_detailed_persona_profile(self, persona: str) -> str:
        """Get detailed persona description for LLM prompt"""
        profiles = {
            "existing_booking": """
            This user has upcoming flights. They might be:
            - Managing existing bookings
            - Adding services to current trips
            - Booking additional travel
            - Feeling loyal to the airline
            Approach: Helpful, acknowledging their status, offering upgrades
            """,
            "price_sensitive": """
            This user compares prices extensively and often drops off at flight selection:
            - Highly conscious of price changes
            - Responds to urgency and scarcity
            - Needs reassurance about value
            Approach: Create urgency, highlight savings, price protection
            """,
            "ancillary_lover": """
            This user frequently purchases add-ons and has clear preferences:
            - Values convenience and personalization
            - Likely to repeat previous choices
            - Appreciates bundled offers
            Approach: Recommend bundles, highlight favorites, offer discounts
            """,
            "payment_dropoff": """
            This user hesitates or fails at payment stage:
            - May have payment method issues
            - Needs reassurance and incentives
            - Values payment flexibility
            Approach: Offer payment help, discounts, multiple options
            """
        }
        return profiles.get(persona, "General user looking for flight options")
    
    def get_page_objectives(self, page: str) -> str:
        """Get page-specific objectives for LLM"""
        objectives = {
            "search": "Help user find and select flights. Build excitement about travel.",
            "flight_selection": "Help user choose the best flight option. Create urgency for booking.",
            "addons": "Increase ancillary revenue. Personalize travel experience.",
            "payment": "Complete booking successfully. Reduce drop-offs. Build trust."
        }
        return objectives.get(page, "Assist user in booking process")
    
    def get_urgency_context(self, signals: List[str]) -> str:
        """Get context about urgency signals for LLM"""
        if not signals:
            return "No urgent signals detected. Focus on helpful guidance."
        
        context_map = {
            "extended_price_comparison": "User is taking long to compare prices - highlight best value",
            "historical_dropoff_risk": "User has dropped off here before - provide extra reassurance",
            "payment_hesitation": "User is hesitating at payment - offer help and incentives",
            "repeat_ancillary_customer": "User loves add-ons - recommend their favorites",
            "peak_travel_season": "Prices may rise soon - create booking urgency"
        }
        
        contexts = [context_map.get(signal, "") for signal in signals if signal in context_map]
        return ". ".join([c for c in contexts if c])
    
    def generate_mock_content(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mock content when Groq is unavailable"""
        context = state["context_analysis"]
        persona = context["persona"]
        current_page = context["current_page"]
        
        # Mock content templates
        mock_content = {
            "existing_booking": {
                "search": {
                    "title": "Welcome Back! ✈️",
                    "body": "We see you have an upcoming trip to Mumbai. Would you like to manage your booking or add extra services?",
                    "cta_list": [
                        {"label": "Manage Booking", "action": "manage_existing"},
                        {"label": "Add Services", "action": "add_services"}
                    ],
                    "tone": "friendly",
                    "urgency_level": "medium"
                }
            },
            "price_sensitive": {
                "flight_selection": {
                    "title": "Great Deal Alert! 💰",
                    "body": "These prices are likely to increase soon due to high demand. Book now to secure your seats at current rates.",
                    "cta_list": [
                        {"label": "Book Now & Save", "action": "book_now"},
                        {"label": "View Price Trend", "action": "price_trend"}
                    ],
                    "tone": "urgent",
                    "urgency_level": "high"
                }
            },
            "ancillary_lover": {
                "addons": {
                    "title": "Your Favorite Combo 🎁",
                    "body": "Based on your travel history, we recommend your usual preferences: Window seat + Veg meal + Extra baggage. Save 15% with this bundle!",
                    "cta_list": [
                        {"label": "Apply Bundle", "action": "apply_bundle"},
                        {"label": "Customize", "action": "customize_options"}
                    ],
                    "tone": "excited",
                    "urgency_level": "medium"
                }
            },
            "payment_dropoff": {
                "payment": {
                    "title": "Almost There! 💳",
                    "body": "Complete your payment securely and get ₹200 instant cashback. Your selected seats are reserved for the next 10 minutes.",
                    "cta_list": [
                        {"label": "Pay with UPI - Save ₹200", "action": "upi_offer"},
                        {"label": "Credit Card - 10% Off", "action": "card_offer"}
                    ],
                    "tone": "reassuring",
                    "urgency_level": "high"
                }
            }
        }
        
        # Get persona-specific content or default
        persona_content = mock_content.get(persona, {})
        page_content = persona_content.get(current_page, {
            "title": "Personalized Offer 🌟",
            "body": "We have special recommendations to enhance your travel experience!",
            "cta_list": [{"label": "View Offers", "action": "view_offers"}],
            "tone": "friendly",
            "urgency_level": "medium"
        })
        
        return page_content
    
    def parse_llm_response(self, llm_content: str) -> Dict[str, Any]:
        """Parse and validate LLM response"""
        try:
            # Clean the response
            content = llm_content.strip()
            
            # Remove code blocks if present
            if content.startswith("```json"):
                content = content[7:]
            if content.endswith("```"):
                content = content[:-3]
            
            parsed = json.loads(content)
            
            # Validate required fields
            required_fields = ["title", "body", "cta_list"]
            for field in required_fields:
                if field not in parsed:
                    raise ValueError(f"Missing required field: {field}")
            
            # Ensure CTA list is properly formatted
            if not isinstance(parsed["cta_list"], list):
                parsed["cta_list"] = [{"label": "Continue", "action": "continue"}]
            
            return parsed
            
        except (json.JSONDecodeError, ValueError) as e:
            logger.error(f"Failed to parse LLM response: {e}")
            # Return safe fallback
            return {
                "title": "Travel Smart ✈️",
                "body": "We have personalized recommendations to make your journey better!",
                "cta_list": [{"label": "Explore Offers", "action": "view_offers"}],
                "tone": "friendly",
                "urgency_level": "medium"
            }
    
    def apply_business_rules(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node 5: Apply business rules and constraints"""
        logger.info("Applying business rules...")
        
        llm_content = state["llm_content"]
        strategy = state["widget_strategy"]
        context = state["context_analysis"]
        
        # Apply business logic constraints
        modified_content = llm_content.copy()
        
        # Ensure CTAs are appropriate for the page
        current_page = context["current_page"]
        if current_page == "payment":
            # Add payment-specific enhancements
            for cta in modified_content["cta_list"]:
                if "offer" in cta["action"] or "save" in cta["label"].lower():
                    cta["label"] = f"🎁 {cta['label']}"  # Add offer emoji
        
        # Limit number of CTAs based on widget size
        max_ctas = {"small": 2, "medium": 3, "large": 4}
        max_allowed = max_ctas.get(strategy["size"], 2)
        if len(modified_content["cta_list"]) > max_allowed:
            modified_content["cta_list"] = modified_content["cta_list"][:max_allowed]
        
        # Add timestamp for tracking
        modified_content["generated_at"] = datetime.utcnow().isoformat()
        modified_content["ai_version"] = "langgraph-v1.0"
        
        state["validated_content"] = modified_content
        return state
    
    def format_final_output(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node 6: Format final output for API response"""
        logger.info("Formatting final output...")
        
        strategy = state["widget_strategy"]
        content = state["validated_content"]
        context = state["context_analysis"]
        
        # Create final widget configuration
        final_output = {
            "component_type": strategy["type"],
            "title": content["title"],
            "body": content["body"],
            "cta_list": content["cta_list"],
            "priority": strategy["priority"],
            "position": strategy["position"],
            "metadata": {
                "persona": context["persona"],
                "page": context["current_page"],
                "engagement_level": state["urgency_analysis"]["engagement_level"],
                "urgency_signals": state["urgency_analysis"]["signals"],
                "generation_source": "groq_llm" if not self.mock_mode else "mock_fallback"
            }
        }
        
        # Add icon based on persona and urgency
        final_output["icon"] = self.get_widget_icon(
            context["persona"], 
            state["urgency_analysis"].get("urgency_level", "medium")
        )
        
        state["final_output"] = final_output
        logger.info("Final output formatted successfully")
        return state
    
    def get_widget_icon(self, persona: str, urgency: str) -> str:
        """Get appropriate icon for widget"""
        base_icons = {
            "existing_booking": "✈️",
            "price_sensitive": "💰",
            "ancillary_lover": "🎁",
            "payment_dropoff": "💳"
        }
        
        urgency_modifiers = {
            "low": "",
            "medium": "⭐",
            "high": "🔥"
        }
        
        base_icon = base_icons.get(persona, "🌟")
        modifier = urgency_modifiers.get(urgency, "")
        
        return f"{base_icon}{modifier}"
    
    def generate_widget(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Main method to generate AI widget using LangGraph"""
        logger.info(f"Starting AI widget generation for user {user_data.get('user_id', 'unknown')}")
        
        try:
            # Initialize state for LangGraph
            initial_state = {
                "user_type": user_data["user_type"],
                "current_page": user_data["current_page"],
                "user_behavior": user_data.get("user_behavior", {}),
                "tracking_data": user_data.get("tracking_data", {}),
                "available_offers": user_data.get("available_offers", []),
                "user_id": user_data.get("user_id", "unknown")
            }
            
            # Execute the complete graph
            # StateGraph variants differ: try common options
            if hasattr(self.graph, "run"):
                final_state = self.graph.run(initial_state)
            elif hasattr(self.graph, "compile"):
                app = self.graph.compile()
                # compiled app sometimes exposes `invoke` or `run`
                if hasattr(app, "invoke"):
                    final_state = app.invoke(initial_state)
                elif hasattr(app, "run"):
                    final_state = app.run(initial_state)
                else:
                    raise RuntimeError("Compiled graph does not provide an invoke/run entrypoint")
            else:
                raise RuntimeError("StateGraph instance does not provide run or compile methods")
            
            logger.info("AI widget generation completed successfully")
            return final_state["final_output"]
            
        except Exception as e:
            logger.error(f"Error in AI widget generation: {e}")
            # Return emergency fallback
            return self.get_emergency_fallback(user_data)
    
    def get_emergency_fallback(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Emergency fallback when everything fails"""
        return {
            "component_type": "banner",
            "title": "Welcome! 🌟",
            "body": "We're here to help you find the best flight options.",
            "cta_list": [{"label": "Continue", "action": "continue"}],
            "priority": "medium",
            "position": "top",
            "icon": "✈️",
            "metadata": {
                "persona": user_data.get("user_type", "new_user"),
                "page": user_data.get("current_page", "search"),
                "engagement_level": "medium",
                "urgency_signals": [],
                "generation_source": "emergency_fallback"
            }
        }


# Singleton instance
ai_engine = AIDecisionEngine()
