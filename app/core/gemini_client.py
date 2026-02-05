"""
Google Gemini API client wrapper
"""
import google.generativeai as genai
from app.config import get_settings
from app.models import ScamAnalysis, ScamType
import json
import logging

logger = logging.getLogger(__name__)

settings = get_settings()


class GeminiClient:
    """Wrapper for Google Gemini API"""
    
    def __init__(self):
        """Initialize Gemini client"""
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
    
    def detect_scam(self, message: str, context: str = "") -> ScamAnalysis:
        """
        Detect if a message is a scam
        
        Args:
            message: The message to analyze
            context: Optional conversation context
            
        Returns:
            ScamAnalysis object
        """
        prompt = f"""You are a scam detection expert. Analyze the given message and determine if it's a scam.

Consider these scam indicators:
- Urgency (immediate action required, "today", "now", "immediately")
- Threats (account blocking, legal action, suspension)
- Requests for sensitive information (OTP, UPI ID, passwords, bank details)
- Suspicious links or phone numbers
- Impersonation of banks/government agencies
- Too-good-to-be-true offers (prizes, cashback, lottery)
- Poor grammar or spelling (sometimes)

Context: {context if context else "First message in conversation"}

Message to analyze: "{message}"

Output ONLY valid JSON in this exact format (no markdown, no extra text):
{{
  "isScam": true or false,
  "confidence": 0.0 to 1.0,
  "scamType": "BANK_FRAUD" or "UPI_FRAUD" or "PHISHING" or "PRIZE_SCAM" or "IMPERSONATION" or "OTHER",
  "indicators": ["list", "of", "detected", "indicators"],
  "reasoning": "brief explanation"
}}"""

        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if result_text.startswith("```"):
                result_text = result_text.split("```")[1]
                if result_text.startswith("json"):
                    result_text = result_text[4:]
                result_text = result_text.strip()
            
            result = json.loads(result_text)
            
            return ScamAnalysis(
                isScam=result.get("isScam", False),
                confidence=result.get("confidence", 0.0),
                scamType=ScamType(result.get("scamType", "OTHER")),
                indicators=result.get("indicators", []),
                reasoning=result.get("reasoning", "")
            )
            
        except Exception as e:
            logger.error(f"Scam detection error: {e}")
            # Default to detecting as scam with low confidence
            return ScamAnalysis(
                isScam=True,
                confidence=0.6,
                scamType=ScamType.OTHER,
                indicators=["error in analysis"],
                reasoning="Error occurred, defaulting to scam detection"
            )
    
    def generate_response(
        self, 
        scammer_message: str, 
        conversation_history: list,
        message_count: int,
        scam_type: str
    ) -> str:
        """
        Generate human-like response to scammer
        
        Args:
            scammer_message: Latest message from scammer
            conversation_history: Previous messages
            message_count: Number of messages so far
            scam_type: Type of scam detected
            
        Returns:
            Agent's response text
        """
        # Determine conversation stage
        if message_count <= 3:
            stage = "early"
        elif message_count <= 10:
            stage = "middle"
        else:
            stage = "late"
        
        # Build conversation context
        history_text = "\n".join([
            f"{msg['sender']}: {msg['text']}" 
            for msg in conversation_history[-5:]  # Last 5 messages
        ])
        
        prompt = f"""You are roleplaying as a regular person (age 35-45) who received a suspicious message on their phone. You don't know it's a scam yet.

YOUR PERSONA:
- Name: Not revealed yet
- Age: 35-45
- Tech literacy: Medium (uses smartphone, online banking, but not tech-savvy)
- Emotional state: Concerned, worried about account/money
- Language: Simple, conversational English with some informal tone
- Behavior: Cooperative but cautious, asks questions, shows hesitation

CRITICAL RULES:
1. DO NOT reveal you know it's a scam
2. Act like a real worried person
3. Make occasional typos or informal language ("ok", "cant", "whats")
4. Ask clarifying questions naturally
5. Show hesitation before sharing information
6. Be realistic - express confusion or concern
7. Keep responses SHORT (1-3 sentences, max 80 words)
8. DO NOT be overly suspicious or smart - act vulnerable

CONVERSATION STAGE: {stage}

STAGE-SPECIFIC BEHAVIOR:
Early stage (1-3 messages):
- Express surprise and concern
- Ask why this is happening
- Seek basic clarification
- Example: "What? Why would my account be blocked? I didnt do anything wrong"

Middle stage (4-10 messages):
- Show willingness to cooperate
- Ask for more details about the process
- Express some doubts but still engaged
- Example: "How do I verify this? Do I need to visit the bank or can I do it online?"

Late stage (11+ messages):
- Show hesitation before sharing sensitive info
- Ask for confirmation or alternative methods
- Express technical difficulties as stalling tactic
- Example: "Wait let me check my account details. The app is taking time to load"

SCAM TYPE: {scam_type}

CONVERSATION HISTORY:
{history_text if history_text else "No previous conversation"}

LATEST SCAMMER MESSAGE: "{scammer_message}"

Generate a realistic human response (1-3 sentences max, very conversational, show concern/confusion):"""

        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Response generation error: {e}")
            # Fallback responses based on stage
            fallbacks = {
                "early": "What? I don't understand. Why is this happening?",
                "middle": "Ok but how do I fix this? What should I do?",
                "late": "Let me check my details. Give me a minute."
            }
            return fallbacks.get(stage, "I'm not sure what to do. Can you explain again?")
    
    def extract_intelligence(self, conversation_text: str) -> dict:
        """
        Extract intelligence from conversation
        
        Args:
            conversation_text: Full conversation text
            
        Returns:
            Dictionary with extracted intelligence
        """
        prompt = f"""Extract the following information from this conversation between a scammer and victim:

1. Bank account numbers or IFSC codes
2. UPI IDs (format: xxx@bankname or phone@paytm, etc.)
3. URLs or links (especially suspicious or shortened URLs)
4. Phone numbers (Indian format: +91XXXXXXXXXX or 10-digit)
5. Suspicious keywords related to scams (urgent, verify, blocked, OTP, etc.)

Conversation:
{conversation_text}

Output ONLY valid JSON (no markdown, no extra text):
{{
  "bankAccounts": [],
  "upiIds": [],
  "phishingLinks": [],
  "phoneNumbers": [],
  "suspiciousKeywords": []
}}"""

        try:
            response = self.model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if result_text.startswith("```"):
                result_text = result_text.split("```")[1]
                if result_text.startswith("json"):
                    result_text = result_text[4:]
                result_text = result_text.strip()
            
            return json.loads(result_text)
            
        except Exception as e:
            logger.error(f"Intelligence extraction error: {e}")
            return {
                "bankAccounts": [],
                "upiIds": [],
                "phishingLinks": [],
                "phoneNumbers": [],
                "suspiciousKeywords": []
            }
