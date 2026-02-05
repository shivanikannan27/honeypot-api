"""
API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
import logging

from app.models import (
    IncomingRequest, APIResponse, ResponseMessage,
    ExtractedIntelligence, EngagementMetrics
)
from app.core.auth import verify_api_key
from app.core.session import session_manager
from app.core.gemini_client import GeminiClient
from app.services.intelligence_extractor import IntelligenceExtractor
from app.services.callback_handler import callback_handler

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
gemini_client = GeminiClient()
intel_extractor = IntelligenceExtractor()


@router.post("/message", response_model=APIResponse)
async def process_message(
    request: IncomingRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Process incoming message from GUVI platform
    
    This is the main endpoint that:
    1. Detects scam intent
    2. Activates AI agent if scam detected
    3. Generates human-like response
    4. Extracts intelligence
    5. Sends callback when complete
    """
    try:
        logger.info(f"Processing message for session: {request.sessionId}")
        
        # Get or create session
        session = session_manager.get_or_create_session(request.sessionId)
        
        # Add scammer's message to history
        session.add_message(
            sender=request.message.sender.value,
            text=request.message.text,
            timestamp=request.message.timestamp
        )
        
        # Build context from conversation history
        context = "\n".join([
            f"{msg.sender}: {msg.text}"
            for msg in request.conversationHistory[-5:]  # Last 5 messages
        ])
        
        # STEP 1: Detect scam (only on first message or if not yet detected)
        if session.message_count == 1 or not session.scam_detected:
            scam_analysis = gemini_client.detect_scam(
                message=request.message.text,
                context=context
            )
            
            session.scam_detected = scam_analysis.isScam
            session.scam_confidence = scam_analysis.confidence
            session.scam_type = scam_analysis.scamType.value
            
            if scam_analysis.isScam:
                session.state = "ENGAGING"
                session.add_note(f"Scam detected: {scam_analysis.scamType.value} (confidence: {scam_analysis.confidence:.2f})")
                logger.info(f"Scam detected in session {request.sessionId}: {scam_analysis.scamType.value}")
            else:
                logger.info(f"No scam detected in session {request.sessionId}")
        
        # STEP 2: Extract intelligence from scammer's message
        if session.scam_detected:
            # Use both regex and AI extraction
            regex_intel = intel_extractor.extract_all(request.message.text)
            
            # Get full conversation for AI extraction
            full_conversation = "\n".join([
                f"{msg['sender']}: {msg['text']}"
                for msg in session.conversation_history
            ])
            ai_intel = gemini_client.extract_intelligence(full_conversation)
            
            # Merge intelligence
            merged_intel = intel_extractor.merge_intelligence(regex_intel, ai_intel)
            session.update_intelligence(merged_intel)
            
            # Log extracted intelligence
            if any(merged_intel.values()):
                logger.info(f"Intelligence extracted from session {request.sessionId}: {merged_intel}")
        
        # STEP 3: Generate response
        agent_response = ""
        
        if session.scam_detected:
            # Generate human-like response using AI agent
            agent_response = gemini_client.generate_response(
                scammer_message=request.message.text,
                conversation_history=session.conversation_history,
                message_count=session.message_count,
                scam_type=session.scam_type
            )
            
            # Add agent's response to history
            timestamp = datetime.utcnow().isoformat() + "Z"
            session.add_message(
                sender="user",
                text=agent_response,
                timestamp=timestamp
            )
            
            logger.info(f"Generated response for session {request.sessionId}: {agent_response}")
        else:
            # Not a scam, polite dismissal
            agent_response = "Sorry, I don't understand. I think you have the wrong number."
        
        # STEP 4: Check if session should be completed
        if session.should_complete():
            session.state = "COMPLETED"
            logger.info(f"Session {request.sessionId} completed with {session.message_count} messages")
        
        # STEP 5: Send callback if needed
        if callback_handler.should_send_callback(session):
            logger.info(f"Triggering callback for session {request.sessionId}")
            await callback_handler.send_callback(session)
        
        # STEP 6: Prepare response
        response = APIResponse(
            status="success",
            scamDetected=session.scam_detected,
            response=ResponseMessage(
                text=agent_response,
                timestamp=datetime.utcnow().isoformat() + "Z"
            ) if session.scam_detected else None,
            engagementMetrics=session.get_engagement_metrics(),
            extractedIntelligence=session.get_extracted_intelligence(),
            agentNotes=" | ".join(session.agent_notes[-3:]) if session.agent_notes else ""
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing message: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "active_sessions": session_manager.get_active_sessions_count()
    }


@router.get("/sessions/{session_id}")
async def get_session_info(
    session_id: str,
    api_key: str = Depends(verify_api_key)
):
    """Get session information (for debugging)"""
    session = session_manager.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "sessionId": session.session_id,
        "state": session.state,
        "scamDetected": session.scam_detected,
        "scamType": session.scam_type,
        "messageCount": session.message_count,
        "extractedIntelligence": session.extracted_intelligence,
        "callbackSent": session.callback_sent
    }
