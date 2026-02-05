"""
Session management for tracking conversations
"""
from datetime import datetime, timedelta
from typing import Dict, Optional
from app.models import SessionState, ExtractedIntelligence, EngagementMetrics
import logging

logger = logging.getLogger(__name__)


class SessionData:
    """Session data structure"""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.state = SessionState.DETECTING
        self.scam_detected = False
        self.scam_confidence = 0.0
        self.scam_type = "OTHER"
        self.conversation_history = []
        self.extracted_intelligence = {
            "bankAccounts": [],
            "upiIds": [],
            "phishingLinks": [],
            "phoneNumbers": [],
            "suspiciousKeywords": []
        }
        self.start_time = datetime.utcnow()
        self.last_activity = datetime.utcnow()
        self.message_count = 0
        self.agent_notes = []
        self.callback_sent = False
    
    def add_message(self, sender: str, text: str, timestamp: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "sender": sender,
            "text": text,
            "timestamp": timestamp
        })
        self.message_count += 1
        self.last_activity = datetime.utcnow()
    
    def update_intelligence(self, new_intel: dict):
        """Update extracted intelligence"""
        for key in self.extracted_intelligence:
            if key in new_intel:
                # Merge and remove duplicates
                combined = list(set(self.extracted_intelligence[key] + new_intel[key]))
                self.extracted_intelligence[key] = combined
    
    def add_note(self, note: str):
        """Add agent note"""
        self.agent_notes.append(note)
    
    def get_engagement_duration(self) -> int:
        """Get engagement duration in seconds"""
        delta = self.last_activity - self.start_time
        return int(delta.total_seconds())
    
    def get_engagement_metrics(self) -> EngagementMetrics:
        """Get engagement metrics"""
        return EngagementMetrics(
            engagementDurationSeconds=self.get_engagement_duration(),
            totalMessagesExchanged=self.message_count
        )
    
    def get_extracted_intelligence(self) -> ExtractedIntelligence:
        """Get extracted intelligence"""
        return ExtractedIntelligence(**self.extracted_intelligence)
    
    def should_complete(self, max_messages: int = 25, min_messages: int = 10) -> bool:
        """Check if session should be completed"""
        # Complete if max messages reached
        if self.message_count >= max_messages:
            return True
        
        # Complete if minimum messages and valuable intelligence extracted
        if self.message_count >= min_messages:
            has_valuable_intel = (
                len(self.extracted_intelligence["bankAccounts"]) > 0 or
                len(self.extracted_intelligence["upiIds"]) > 0 or
                len(self.extracted_intelligence["phishingLinks"]) > 0
            )
            if has_valuable_intel:
                return True
        
        return False


class SessionManager:
    """Manage conversation sessions"""
    
    def __init__(self):
        self.sessions: Dict[str, SessionData] = {}
        self.session_timeout = timedelta(minutes=30)
    
    def create_session(self, session_id: str) -> SessionData:
        """Create a new session"""
        session = SessionData(session_id)
        self.sessions[session_id] = session
        logger.info(f"Created new session: {session_id}")
        return session
    
    def get_session(self, session_id: str) -> Optional[SessionData]:
        """Get existing session"""
        return self.sessions.get(session_id)
    
    def get_or_create_session(self, session_id: str) -> SessionData:
        """Get existing session or create new one"""
        session = self.get_session(session_id)
        if session is None:
            session = self.create_session(session_id)
        return session
    
    def update_session(self, session_id: str, **kwargs):
        """Update session data"""
        session = self.get_session(session_id)
        if session:
            for key, value in kwargs.items():
                if hasattr(session, key):
                    setattr(session, key, value)
            session.last_activity = datetime.utcnow()
    
    def cleanup_old_sessions(self):
        """Remove old inactive sessions"""
        now = datetime.utcnow()
        expired_sessions = []
        
        for session_id, session in self.sessions.items():
            if now - session.last_activity > self.session_timeout:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self.sessions[session_id]
            logger.info(f"Cleaned up expired session: {session_id}")
    
    def get_active_sessions_count(self) -> int:
        """Get count of active sessions"""
        return len(self.sessions)


# Global session manager instance
session_manager = SessionManager()
