import google.generativeai as genai
import json
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class GeminiMedical:
    def __init__(self, api_key: str):
        """
        Initialize Gemini Medical AI client
        
        Args:
            api_key (str): Google Gemini API key
        """
        genai.configure(api_key=api_key)
        # Updated to use the current Gemini model name
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        logger.info("Gemini Medical AI client initialized")

    async def extract_symptoms(self, text: str) -> Dict:
        """
        Extract medical symptoms from user input text
        
        Args:
            text (str): User's description of their condition
            
        Returns:
            Dict: Structured symptom data with severity, duration, etc.
        """
        prompt = f"""
        You are a medical AI assistant. Extract medical symptoms from the following text and return a JSON response.
        
        Text: "{text}"
        
        Please return a JSON object with the following structure:
        {{
            "symptoms": [
                {{
                    "name": "symptom_name",
                    "severity": "mild|moderate|severe",
                    "duration": "duration_if_mentioned",
                    "location": "body_part_if_specified"
                }}
            ],
            "emergency_indicators": ["list_of_emergency_symptoms"],
            "additional_context": "any_relevant_medical_context"
        }}
        
        Focus only on clear medical symptoms. If no clear symptoms are found, return an empty symptoms array.
        """
        
        try:
            response = await self.model.generate_content_async(prompt)
            # Clean the response to extract JSON
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3]
            elif response_text.startswith('```'):
                response_text = response_text[3:-3]
                
            return json.loads(response_text)
        except Exception as e:
            logger.error(f"Error extracting symptoms: {str(e)}")
            return {
                "symptoms": [],
                "emergency_indicators": [],
                "additional_context": "Error processing symptoms"
            }

    async def generate_questions(self, symptoms: List[Dict]) -> str:
        """
        Generate follow-up medical questions based on symptoms
        
        Args:
            symptoms (List[Dict]): List of extracted symptoms
            
        Returns:
            str: Follow-up questions to ask the patient
        """
        symptoms_text = ", ".join([s.get('name', '') for s in symptoms])
        
        prompt = f"""
        You are a medical AI assistant. Based on the following symptoms: {symptoms_text}
        
        Generate 2-3 relevant follow-up questions to better understand the patient's condition.
        Focus on:
        - Timing and duration of symptoms
        - Severity and progression
        - Associated symptoms
        - Relevant medical history
        
        Keep questions professional and empathetic. Return as a simple text response, not JSON.
        """
        
        try:
            response = await self.model.generate_content_async(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating questions: {str(e)}")
            return "Could you please provide more details about when your symptoms started and how severe they are?"

    async def generate_response(self, diagnosis_data: Dict) -> str:
        """
        Generate a comprehensive medical response based on diagnosis data
        
        Args:
            diagnosis_data (Dict): Combined diagnosis from hybrid engine
            
        Returns:
            str: Professional medical response
        """
        prompt = f"""
        You are a medical AI assistant. Generate a professional, empathetic response based on this analysis:
        
        {json.dumps(diagnosis_data, indent=2)}
        
        Your response should:
        - Be professional and reassuring
        - Explain the possible conditions in simple terms
        - Include confidence level
        - Always recommend consulting a healthcare professional
        - Provide general guidance if appropriate
        - Include disclaimer about not replacing professional medical advice
        
        Keep the tone supportive and informative, not diagnostic.
        """
        
        try:
            response = await self.model.generate_content_async(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return "I apologize, but I'm having trouble processing your request right now. Please consult with a healthcare professional for proper medical advice."

    async def assess_urgency(self, symptoms: List[Dict]) -> Dict:
        """
        Assess the urgency level of the medical situation
        
        Args:
            symptoms (List[Dict]): List of symptoms to assess
            
        Returns:
            Dict: Urgency assessment with recommendations
        """
        symptoms_text = json.dumps(symptoms, indent=2)
        
        prompt = f"""
        You are a medical triage AI. Assess the urgency of these symptoms:
        
        {symptoms_text}
        
        Return JSON with:
        {{
            "urgency_level": "low|moderate|high|emergency",
            "recommendation": "seek_immediate_care|schedule_appointment|self_care|emergency_call",
            "reasoning": "brief_explanation"
        }}
        
        Emergency indicators include: severe chest pain, difficulty breathing, severe bleeding, loss of consciousness, stroke symptoms, etc.
        """
        
        try:
            response = await self.model.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3]
            elif response_text.startswith('```'):
                response_text = response_text[3:-3]
                
            return json.loads(response_text)
        except Exception as e:
            logger.error(f"Error assessing urgency: {str(e)}")
            return {
                "urgency_level": "moderate",
                "recommendation": "schedule_appointment",
                "reasoning": "Unable to assess urgency properly, recommend consulting healthcare provider"
            }