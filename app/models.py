"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class MessageSender(str, Enum):
    """Message sender type"""
    SCAMMER = "scammer"
    USER = "user"


class Message(BaseModel):
    """Single message in conversation"""
    sender: MessageSender
    text: str
    timestamp: str


class Metadata(BaseModel):
    """Conversation metadata"""
    channel: Optional[str] = "SMS"
    language: Optional[str] = "English"
    locale: Optional[str] = "IN"


class IncomingRequest(BaseModel):
    """Incoming API request from GUVI platform"""
    sessionId: str
    message: Message
    conversationHistory: List[Message] = Field(default_factory=list)
    metadata: Optional[Metadata] = Field(default_factory=Metadata)


class ExtractedIntelligence(BaseModel):
    """Extracted intelligence from conversation"""
    bankAccounts: List[str] = Field(default_factory=list)
    upiIds: List[str] = Field(default_factory=list)
    phishingLinks: List[str] = Field(default_factory=list)
    phoneNumbers: List[str] = Field(default_factory=list)
    suspiciousKeywords: List[str] = Field(default_factory=list)


class EngagementMetrics(BaseModel):
    """Engagement metrics"""
    engagementDurationSeconds: int = 0
    totalMessagesExchanged: int = 0


class ResponseMessage(BaseModel):
    """Agent's response message"""
    text: str
    timestamp: str


class APIResponse(BaseModel):
    """API response to GUVI platform"""
    status: str = "success"
    scamDetected: bool
    response: Optional[ResponseMessage] = None
    engagementMetrics: EngagementMetrics
    extractedIntelligence: ExtractedIntelligence
    agentNotes: str = ""


class GUVICallbackPayload(BaseModel):
    """Payload for GUVI callback"""
    sessionId: str
    scamDetected: bool
    totalMessagesExchanged: int
    extractedIntelligence: ExtractedIntelligence
    agentNotes: str


class SessionState(str, Enum):
    """Session state"""
    DETECTING = "DETECTING"
    ENGAGING = "ENGAGING"
    COMPLETED = "COMPLETED"


class ScamType(str, Enum):
    """Types of scams"""
    BANK_FRAUD = "BANK_FRAUD"
    UPI_FRAUD = "UPI_FRAUD"
    PHISHING = "PHISHING"
    PRIZE_SCAM = "PRIZE_SCAM"
    IMPERSONATION = "IMPERSONATION"
    OTHER = "OTHER"


class ScamAnalysis(BaseModel):
    """Scam detection analysis"""
    isScam: bool
    confidence: float
    scamType: ScamType
    indicators: List[str]
    reasoning: str
