"""
GUVI callback handler for sending final results
"""
import httpx
import logging
from app.config import get_settings
from app.models import GUVICallbackPayload, ExtractedIntelligence
from app.core.session import SessionData

logger = logging.getLogger(__name__)
settings = get_settings()


class CallbackHandler:
    """Handle callbacks to GUVI endpoint"""
    
    def __init__(self):
        self.callback_url = settings.GUVI_CALLBACK_URL
        self.max_retries = 3
        self.timeout = 10
    
    async def send_callback(self, session: SessionData) -> bool:
        """
        Send final results to GUVI endpoint
        
        Args:
            session: Session data
            
        Returns:
            True if successful, False otherwise
        """
        # Prepare payload
        payload = {
            "sessionId": session.session_id,
            "scamDetected": session.scam_detected,
            "totalMessagesExchanged": session.message_count,
            "extractedIntelligence": session.extracted_intelligence,
            "agentNotes": " | ".join(session.agent_notes) if session.agent_notes else "Scam engagement completed"
        }
        
        logger.info(f"Sending callback for session {session.session_id}")
        logger.debug(f"Callback payload: {payload}")
        
        # Try to send with retries
        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        self.callback_url,
                        json=payload,
                        headers={"Content-Type": "application/json"}
                    )
                    
                    if response.status_code == 200:
                        logger.info(f"Callback successful for session {session.session_id}")
                        session.callback_sent = True
                        return True
                    else:
                        logger.warning(
                            f"Callback failed (attempt {attempt + 1}/{self.max_retries}): "
                            f"Status {response.status_code}, Response: {response.text}"
                        )
                        
            except Exception as e:
                logger.error(
                    f"Callback error (attempt {attempt + 1}/{self.max_retries}): {e}"
                )
        
        logger.error(f"Callback failed after {self.max_retries} attempts for session {session.session_id}")
        return False
    
    def should_send_callback(self, session: SessionData) -> bool:
        """
        Determine if callback should be sent
        
        Args:
            session: Session data
            
        Returns:
            True if callback should be sent
        """
        # Don't send if already sent
        if session.callback_sent:
            return False
        
        # Don't send if scam not detected
        if not session.scam_detected:
            return False
        
        # Send if session is completed
        if session.state == "COMPLETED":
            return True
        
        # Send if reached minimum engagement with valuable intelligence
        if session.message_count >= 10:
            has_valuable_intel = (
                len(session.extracted_intelligence["bankAccounts"]) > 0 or
                len(session.extracted_intelligence["upiIds"]) > 0 or
                len(session.extracted_intelligence["phishingLinks"]) > 0
            )
            if has_valuable_intel:
                return True
        
        # Send if reached maximum messages
        if session.message_count >= 25:
            return True
        
        return False


# Global callback handler instance
callback_handler = CallbackHandler()
