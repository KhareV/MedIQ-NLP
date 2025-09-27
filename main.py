import base64
import requests
import io
import asyncio
from PIL import Image
from dotenv import load_dotenv
import os
import sys
import logging
from pathlib import Path

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

# Legacy GROQ API support
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize hybrid medical engine if available
hybrid_engine = None
if GEMINI_API_KEY or GROQ_API_KEY:
    try:
        from backend.hybrid.hybrid_engine import HybridMedicalEngine
        api_key = GEMINI_API_KEY or GROQ_API_KEY
        hybrid_engine = HybridMedicalEngine(api_key)
        logger.info("Hybrid medical engine initialized successfully")
    except Exception as e:
        logger.warning(f"Could not initialize hybrid engine: {e}")
        logger.info("Falling back to legacy image analysis mode")

async def process_medical_query(query, session_id="main-session"):
    """
    Process a medical text query using the hybrid medical system
    """
    if not hybrid_engine:
        return {"error": "Hybrid medical engine not available"}
    
    try:
        result = await hybrid_engine.process_consultation(query, session_id)
        return {
            "response": result["response"]["response_text"],
            "urgency": result["response"]["urgency_level"],
            "confidence": result["response"]["confidence_level"],
            "diagnosis": result["response"]["primary_diagnosis"]
        }
    except Exception as e:
        logger.error(f"Error in medical consultation: {str(e)}")
        return {"error": str(e)}

def process_image(image_path, query):
    try:
        with open(image_path, "rb") as image_file:
            image_content = image_file.read()
            encoded_image = base64.b64encode(image_content).decode("utf-8")
        try:
            img = Image.open(io.BytesIO(image_content))
            img.verify()
        except Exception as e:
            logger.error(f"Invalid image format: {str(e)}")
            return {"error": f"Invalid image format: {str(e)}"}
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": query},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{encoded_image}"}}
                ]
            }
        ]
        def make_api_request(model):
            response = requests.post(
                GROQ_API_URL, 
                json={
                    "model": model, 
                    "messages": messages, 
                    "max_tokens": 1000
                },
                headers = {
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                timeout = 30
            )
            return response
        
        llama_11b_response = make_api_request("meta-llama/llama-4-scout-17b-16e-instruct")
        llama_90b_response = make_api_request("meta-llama/llama-4-maverick-17b-128e-instruct")

        responses = {}
        for model, response in [("llama11b", llama_11b_response), ("llama90b", llama_90b_response)]:
            if response.status_code == 200:
                result = response.json()
                answer = result["choices"][0]["message"]["content"]
                logger.info(f"Processed response from {model} API : {answer}")
                responses[model] = answer
            else:
                logger.error(f"Error from {model} API : {response.status_code} - {response.text}")
                responses[model] = f"Error from {model} API : {response.status_code}"
        
        return responses

    except Exception as e:
        logger.error(f"An unexpected error occurred : {str(e)}")
        return {"error": f"An unexpected error occurred : {str(e)}"}

async def main():
    """
    Main function demonstrating both medical consultation and image analysis
    """
    print("🏥 MedIQ Medical Analysis Tool")
    print("=" * 40)
    
    # Test medical consultation (if hybrid engine available)
    if hybrid_engine:
        print("\n🩺 Testing Medical Consultation:")
        medical_query = "I have a severe headache and feel nauseous"
        print(f"Query: {medical_query}")
        
        medical_result = await process_medical_query(medical_query)
        print("Medical Analysis Result:")
        for key, value in medical_result.items():
            print(f"  {key.capitalize()}: {value}")
    
    # Test image analysis (legacy functionality)
    print("\n🖼️ Testing Image Analysis:")
    image_path = "test1.png"
    if os.path.exists(image_path):
        query = "what are the encoders in this picture?"
        print(f"Image: {image_path}")
        print(f"Query: {query}")
        
        image_result = process_image(image_path, query)
        print("Image Analysis Result:")
        for key, value in image_result.items():
            if isinstance(value, str) and len(value) > 200:
                print(f"  {key}: {value[:200]}...")
            else:
                print(f"  {key}: {value}")
    else:
        print(f"  Image file {image_path} not found, skipping image analysis")
    
    print("\n" + "=" * 40)
    print("Analysis complete!")

if __name__ == "__main__":
    # Run both medical consultation and image analysis
    asyncio.run(main())