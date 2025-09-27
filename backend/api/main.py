from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, HTTPException, Depends, File, UploadFile
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import Dict, List, Optional
import json
import uuid
import logging
import os
import tempfile
from dotenv import load_dotenv

# Import our hybrid medical engine
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from backend.hybrid.hybrid_engine import HybridMedicalEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

app = FastAPI(title="MedIQ Medical AI System", version="2.0.0")

# Templates and static files
templates = Jinja2Templates(directory="templates")

# Environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # Keep for backward compatibility

if not GEMINI_API_KEY and not GROQ_API_KEY:
    raise ValueError("GEMINI_API_KEY or GROQ_API_KEY must be set in the .env file")

# Initialize the hybrid medical engine
try:
    # Use GEMINI_API_KEY if available, otherwise fall back to GROQ_API_KEY
    api_key = GEMINI_API_KEY or GROQ_API_KEY
    hybrid_engine = HybridMedicalEngine(api_key)
    logger.info("Hybrid Medical Engine initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Hybrid Medical Engine: {str(e)}")
    hybrid_engine = None

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"WebSocket connected: {session_id}")
    
    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
            logger.info(f"WebSocket disconnected: {session_id}")
    
    async def send_personal_message(self, message: dict, session_id: str):
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_text(json.dumps(message))

manager = ConnectionManager()

# Pydantic models for API endpoints
class MedicalQuery(BaseModel):
    query: str
    session_id: Optional[str] = None

class DiagnosisValidation(BaseModel):
    hypothesis: str
    symptoms: List[str]
    session_id: Optional[str] = None

# Routes
@app.get("/", response_class=HTMLResponse)
async def serve_frontend(request: Request):
    """Serve the main chat interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    if not hybrid_engine:
        raise HTTPException(status_code=503, detail="Medical engine not available")
    
    status = hybrid_engine.get_system_status()
    return JSONResponse(status_code=200, content=status)

@app.post("/api/medical-query")
async def process_medical_query(query: MedicalQuery):
    """Process medical query via REST API"""
    if not hybrid_engine:
        raise HTTPException(status_code=503, detail="Medical engine not available")
    
    try:
        session_id = query.session_id or str(uuid.uuid4())
        result = await hybrid_engine.process_consultation(query.query, session_id)
        return JSONResponse(status_code=200, content=result)
    
    except Exception as e:
        logger.error(f"Error processing medical query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.post("/api/validate-diagnosis")
async def validate_diagnosis(validation: DiagnosisValidation):
    """Validate a diagnostic hypothesis"""
    if not hybrid_engine:
        raise HTTPException(status_code=503, detail="Medical engine not available")
    
    try:
        session_id = validation.session_id or str(uuid.uuid4())
        result = await hybrid_engine.validate_diagnosis(
            validation.hypothesis, 
            validation.symptoms, 
            session_id
        )
        return JSONResponse(status_code=200, content=result)
    
    except Exception as e:
        logger.error(f"Error validating diagnosis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error validating diagnosis: {str(e)}")

@app.get("/api/session/{session_id}/summary")
async def get_session_summary(session_id: str):
    """Get session summary"""
    if not hybrid_engine:
        raise HTTPException(status_code=503, detail="Medical engine not available")
    
    try:
        summary = hybrid_engine.get_session_summary(session_id)
        return JSONResponse(status_code=200, content=summary)
    
    except Exception as e:
        logger.error(f"Error getting session summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting session summary: {str(e)}")

@app.delete("/api/session/{session_id}")
async def clear_session(session_id: str):
    """Clear a session"""
    if not hybrid_engine:
        raise HTTPException(status_code=503, detail="Medical engine not available")
    
    try:
        success = hybrid_engine.clear_session(session_id)
        if success:
            return JSONResponse(status_code=200, content={"message": "Session cleared"})
        else:
            raise HTTPException(status_code=404, detail="Session not found")
    
    except Exception as e:
        logger.error(f"Error clearing session: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error clearing session: {str(e)}")

@app.websocket("/ws/medical-chat/{session_id}")
async def medical_chat_websocket(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time medical chat"""
    if not hybrid_engine:
        await websocket.close(code=1013)
        return
    
    await manager.connect(websocket, session_id)
    
    try:
        # Send welcome message
        welcome_message = {
            "type": "system",
            "message": "Connected to MedIQ Medical AI Assistant. How can I help you today?",
            "timestamp": "now",
            "session_id": session_id
        }
        await manager.send_personal_message(welcome_message, session_id)
        
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            user_message = message_data.get("message", "").strip()
            message_type = message_data.get("type", "medical_query")
            
            if not user_message:
                continue
            
            # Send typing indicator
            typing_message = {
                "type": "typing",
                "message": "AI is analyzing your symptoms...",
                "session_id": session_id
            }
            await manager.send_personal_message(typing_message, session_id)
            
            try:
                if message_type == "medical_query":
                    # Process medical consultation
                    result = await hybrid_engine.process_consultation(user_message, session_id)
                    
                    response_message = {
                        "type": "medical_response",
                        "message": result["response"]["response_text"],
                        "urgency_level": result["response"]["urgency_level"],
                        "confidence_level": result["response"]["confidence_level"],
                        "primary_diagnosis": result["response"]["primary_diagnosis"],
                        "emergency_warning": result["response"]["emergency_warning"],
                        "follow_up_questions": result["response"]["follow_up_questions"],
                        "session_id": session_id,
                        "timestamp": "now"
                    }
                    
                elif message_type == "follow_up":
                    # Generate follow-up questions
                    questions = await hybrid_engine.get_follow_up_questions(session_id)
                    
                    response_message = {
                        "type": "follow_up_questions",
                        "message": "Here are some questions that might help us better understand your condition:",
                        "questions": questions,
                        "session_id": session_id,
                        "timestamp": "now"
                    }
                
                else:
                    response_message = {
                        "type": "error",
                        "message": "Sorry, I didn't understand that request type.",
                        "session_id": session_id,
                        "timestamp": "now"
                    }
                
                await manager.send_personal_message(response_message, session_id)
                
            except Exception as e:
                logger.error(f"Error processing WebSocket message: {str(e)}")
                error_message = {
                    "type": "error",
                    "message": "I apologize, but I encountered an error processing your request. Please try again or consult a healthcare professional.",
                    "session_id": session_id,
                    "timestamp": "now"
                }
                await manager.send_personal_message(error_message, session_id)
    
    except WebSocketDisconnect:
        manager.disconnect(session_id)
        logger.info(f"WebSocket client disconnected: {session_id}")
    
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        manager.disconnect(session_id)

# Image Analysis Endpoint  
@app.post("/api/analyze-image")
async def analyze_image(image: UploadFile = File(...)):
    """
    Analyze uploaded medical image using GROQ API
    """
    try:
        # Validate image file
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
            content = await image.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        # Import the process_image function from main.py
        import sys
        sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        from main import process_image
        
        # Analyze the image using existing GROQ API functionality
        analysis_result = process_image(temp_file_path, "Analyze this medical image and describe any findings or abnormalities you can see.")
        
        # Clean up temporary file
        os.unlink(temp_file_path)
        
        # Format response for frontend
        if "error" in analysis_result:
            return JSONResponse(
                status_code=500,
                content={
                    "error": analysis_result["error"],
                    "analysis_type": "groq_vision",
                    "timestamp": str(uuid.uuid4())
                }
            )
        
        # Structure the successful response
        response = {
            "success": True,
            "analysis_type": "groq_vision",
            "timestamp": str(uuid.uuid4()),
            "findings": [],
            "llama11b_analysis": analysis_result.get("llama11b", "No analysis available"),
            "llama90b_analysis": analysis_result.get("llama90b", "No analysis available"),
            "summary": "Image analyzed successfully using GROQ LLaMA models"
        }
        
        # Extract key findings from both analyses for structured display
        for model, analysis in analysis_result.items():
            if model in ["llama11b", "llama90b"] and analysis:
                # Extract first few sentences as findings
                sentences = analysis.split('.')[:3]
                for sentence in sentences:
                    if sentence.strip():
                        response["findings"].append({
                            "model": model,
                            "finding": sentence.strip() + ".",
                            "confidence": "medium"
                        })
        
        logger.info(f"Image analysis completed successfully")
        return JSONResponse(content=response)
        
    except Exception as e:
        logger.error(f"Image analysis error: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "error": f"Image analysis failed: {str(e)}",
                "analysis_type": "groq_vision",
                "timestamp": str(uuid.uuid4())
            }
        )

# Keep the legacy image upload endpoint for backward compatibility
@app.post("/upload_and_query")
async def upload_and_query_legacy():
    """Legacy endpoint - redirect to new medical chat"""
    raise HTTPException(
        status_code=410, 
        detail="This endpoint has been replaced by the new medical chat system. Please use the chat interface instead."
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)