import logging
from typing import Dict, List, Optional
from .gemini_client import GeminiMedical

logger = logging.getLogger(__name__)

class MedicalAnalyzer:
    """
    Medical text analyzer that processes user input and extracts medical information
    """
    
    def __init__(self, gemini_client: GeminiMedical):
        self.gemini = gemini_client
        
    async def analyze_user_input(self, text: str) -> Dict:
        """
        Comprehensive analysis of user's medical input
        
        Args:
            text (str): User's description of their condition
            
        Returns:
            Dict: Complete medical analysis including symptoms, urgency, questions
        """
        try:
            # Extract symptoms using Gemini
            symptoms_data = await self.gemini.extract_symptoms(text)
            
            # Assess urgency if symptoms are found
            urgency_data = {}
            if symptoms_data.get('symptoms'):
                urgency_data = await self.gemini.assess_urgency(symptoms_data['symptoms'])
            
            # Generate follow-up questions
            questions = ""
            if symptoms_data.get('symptoms'):
                questions = await self.gemini.generate_questions(symptoms_data['symptoms'])
            
            analysis = {
                'symptoms': symptoms_data.get('symptoms', []),
                'emergency_indicators': symptoms_data.get('emergency_indicators', []),
                'additional_context': symptoms_data.get('additional_context', ''),
                'urgency': urgency_data,
                'follow_up_questions': questions,
                'analysis_source': 'gemini'
            }
            
            logger.info(f"Medical analysis completed for input: {text[:50]}...")
            return analysis
            
        except Exception as e:
            logger.error(f"Error in medical analysis: {str(e)}")
            return {
                'symptoms': [],
                'emergency_indicators': [],
                'additional_context': 'Error analyzing medical input',
                'urgency': {
                    'urgency_level': 'moderate',
                    'recommendation': 'schedule_appointment',
                    'reasoning': 'Unable to analyze properly'
                },
                'follow_up_questions': 'Could you please provide more details about your symptoms?',
                'analysis_source': 'error'
            }
    
    def extract_medical_entities(self, text: str) -> Dict:
        """
        Extract basic medical entities using rule-based approach (fallback)
        
        Args:
            text (str): Input text
            
        Returns:
            Dict: Basic medical entities
        """
        # Basic keyword matching as fallback
        pain_keywords = ['pain', 'ache', 'hurt', 'sore', 'tender']
        fever_keywords = ['fever', 'hot', 'temperature', 'chills']
        respiratory_keywords = ['cough', 'breathe', 'breath', 'wheeze', 'congestion']
        
        entities = {
            'pain_symptoms': [],
            'fever_symptoms': [],
            'respiratory_symptoms': [],
            'body_parts': []
        }
        
        text_lower = text.lower()
        
        for keyword in pain_keywords:
            if keyword in text_lower:
                entities['pain_symptoms'].append(keyword)
                
        for keyword in fever_keywords:
            if keyword in text_lower:
                entities['fever_symptoms'].append(keyword)
                
        for keyword in respiratory_keywords:
            if keyword in text_lower:
                entities['respiratory_symptoms'].append(keyword)
        
        # Basic body part detection
        body_parts = ['head', 'chest', 'back', 'stomach', 'leg', 'arm', 'throat', 'eye']
        for part in body_parts:
            if part in text_lower:
                entities['body_parts'].append(part)
        
        return entities