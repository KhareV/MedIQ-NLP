import logging
import asyncio
from typing import Dict, List, Optional
from ..gemini_engine.gemini_client import GeminiMedical
from ..gemini_engine.medical_analyzer import MedicalAnalyzer
from ..gemini_engine.conversation_manager import ConversationManager
from ..expert_system.knowledge_base import MedicalKnowledgeBase
from ..expert_system.forward_chaining import ForwardChaining
from ..expert_system.backward_chaining import BackwardChaining
from .consensus_engine import ConsensusEngine
from .response_generator import ResponseGenerator

logger = logging.getLogger(__name__)

class HybridMedicalEngine:
    """
    Main hybrid engine that coordinates Gemini AI and Expert System
    for comprehensive medical consultation
    """
    
    def __init__(self, gemini_api_key: str, knowledge_base_file: Optional[str] = None):
        """
        Initialize the hybrid medical engine
        
        Args:
            gemini_api_key (str): Google Gemini API key
            knowledge_base_file (Optional[str]): Path to knowledge base file
        """
        try:
            # Initialize Gemini components
            self.gemini_client = GeminiMedical(gemini_api_key)
            self.medical_analyzer = MedicalAnalyzer(self.gemini_client)
            self.conversation_manager = ConversationManager()
            
            # Initialize Expert System components
            self.knowledge_base = MedicalKnowledgeBase(knowledge_base_file)
            self.forward_chaining = ForwardChaining(self.knowledge_base)
            self.backward_chaining = BackwardChaining(self.knowledge_base)
            
            # Initialize Hybrid components
            self.consensus_engine = ConsensusEngine()
            self.response_generator = ResponseGenerator()
            
            logger.info("Hybrid Medical Engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing Hybrid Medical Engine: {str(e)}")
            raise
    
    async def process_consultation(self, user_input: str, session_id: str) -> Dict:
        """
        Process a complete medical consultation
        
        Args:
            user_input (str): Patient's description of symptoms/concerns
            session_id (str): Unique session identifier
            
        Returns:
            Dict: Complete consultation response
        """
        try:
            logger.info(f"Processing consultation for session {session_id}")
            
            # Step 1: Get or create conversation context
            conversation = self.conversation_manager.get_conversation(session_id)
            if not conversation:
                conversation = self.conversation_manager.create_conversation(session_id)
            
            # Step 2: Add user message to conversation
            self.conversation_manager.add_message(session_id, user_input, 'user')
            
            # Step 3: Gemini AI Analysis
            logger.info("Starting Gemini AI analysis...")
            gemini_analysis = await self.medical_analyzer.analyze_user_input(user_input)
            
            # Step 4: Expert System Analysis
            logger.info("Starting Expert System analysis...")
            symptoms = [s.get('name', '') for s in gemini_analysis.get('symptoms', [])]
            expert_analysis = self.forward_chaining.diagnose(symptoms)
            
            # Step 5: Build Consensus
            logger.info("Building consensus between AI and Expert System...")
            conversation_context = self.conversation_manager.get_conversation_summary(session_id)
            consensus = self.consensus_engine.build_consensus(
                gemini_analysis, 
                expert_analysis, 
                conversation_context
            )
            
            # Step 6: Generate Response
            logger.info("Generating final response...")
            response = self.response_generator.generate_response(consensus, conversation_context)
            
            # Step 7: Update conversation context
            self.conversation_manager.update_context(session_id, gemini_analysis)
            self.conversation_manager.add_message(session_id, response['response_text'], 'assistant')
            
            # Step 8: Compile final result
            final_result = {
                'session_id': session_id,
                'user_input': user_input,
                'response': response,
                'analysis_details': {
                    'gemini_analysis': gemini_analysis,
                    'expert_analysis': expert_analysis,
                    'consensus': consensus
                },
                'conversation_summary': conversation_context,
                'processing_successful': True
            }
            
            logger.info(f"Consultation processing completed successfully for session {session_id}")
            return final_result
            
        except Exception as e:
            logger.error(f"Error in consultation processing: {str(e)}")
            return self._handle_processing_error(user_input, session_id, str(e))
    
    async def validate_diagnosis(self, hypothesis: str, symptoms: List[str], session_id: str) -> Dict:
        """
        Validate a specific diagnostic hypothesis using backward chaining
        
        Args:
            hypothesis (str): Diagnostic hypothesis to validate
            symptoms (List[str]): Patient symptoms
            session_id (str): Session identifier
            
        Returns:
            Dict: Validation results
        """
        try:
            # Get conversation context for additional evidence
            conversation = self.conversation_manager.get_conversation(session_id)
            evidence = {}
            
            if conversation:
                # Extract evidence from conversation history
                evidence = {
                    'symptom_duration': 'unknown',
                    'severity': 'unknown',
                    'conversation_length': len(conversation.get('messages', []))
                }
            
            # Perform backward chaining validation
            validation_result = self.backward_chaining.validate_diagnosis(
                hypothesis, symptoms, evidence
            )
            
            # Generate explanation
            explanation = self.backward_chaining._generate_validation_explanation(
                validation_result.get('rule_validations', []),
                validation_result.get('overall_validation', {}).get('best_validation', {})
            )
            
            return {
                'hypothesis': hypothesis,
                'validation': validation_result,
                'explanation': explanation,
                'session_id': session_id
            }
            
        except Exception as e:
            logger.error(f"Error in diagnosis validation: {str(e)}")
            return {
                'hypothesis': hypothesis,
                'error': str(e),
                'session_id': session_id
            }
    
    async def get_follow_up_questions(self, session_id: str) -> List[str]:
        """
        Generate follow-up questions based on conversation history
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            List[str]: Follow-up questions
        """
        try:
            conversation = self.conversation_manager.get_conversation(session_id)
            if not conversation:
                return ["Could you describe your main symptoms?"]
            
            # Get all symptoms mentioned so far
            all_symptoms = []
            for entry in conversation.get('symptoms_history', []):
                all_symptoms.extend(entry.get('symptoms', []))
            
            if all_symptoms:
                questions = await self.gemini_client.generate_questions(all_symptoms)
                return questions.split('\n') if questions else []
            
            return [
                "Could you provide more details about when your symptoms started?",
                "How severe would you rate your symptoms on a scale of 1-10?",
                "Have you tried any treatments or medications for these symptoms?"
            ]
            
        except Exception as e:
            logger.error(f"Error generating follow-up questions: {str(e)}")
            return ["Could you provide more information about your symptoms?"]
    
    def get_session_summary(self, session_id: str) -> Dict:
        """
        Get a summary of the consultation session
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            Dict: Session summary
        """
        try:
            return self.conversation_manager.get_conversation_summary(session_id)
        except Exception as e:
            logger.error(f"Error getting session summary: {str(e)}")
            return {'error': str(e), 'session_id': session_id}
    
    def clear_session(self, session_id: str) -> bool:
        """
        Clear a consultation session
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            bool: Success status
        """
        try:
            return self.conversation_manager.clear_conversation(session_id)
        except Exception as e:
            logger.error(f"Error clearing session: {str(e)}")
            return False
    
    def _handle_processing_error(self, user_input: str, session_id: str, error: str) -> Dict:
        """
        Handle processing errors gracefully
        
        Args:
            user_input (str): Original user input
            session_id (str): Session identifier
            error (str): Error message
            
        Returns:
            Dict: Error response
        """
        fallback_response = {
            'response_text': """I apologize, but I encountered an issue processing your medical query. 

For your safety and to ensure you receive proper medical attention:

• Please consult with a healthcare professional directly
• If you're experiencing severe or worsening symptoms, seek immediate medical care
• Consider calling your doctor's office or a medical helpline

This system is designed to assist, not replace professional medical consultation.

**Important:** If this is a medical emergency, please call 911 or go to your nearest emergency room immediately.""",
            'urgency_level': 'moderate',
            'confidence_level': 'low',
            'emergency_warning': False,
            'action_items': ['consult_healthcare_professional'],
            'response_metadata': {
                'response_type': 'error_fallback',
                'error': error
            }
        }
        
        return {
            'session_id': session_id,
            'user_input': user_input,
            'response': fallback_response,
            'processing_successful': False,
            'error': error
        }
    
    def get_system_status(self) -> Dict:
        """
        Get status of all system components
        
        Returns:
            Dict: System status
        """
        status = {
            'gemini_client': 'operational',
            'expert_system': 'operational',
            'knowledge_base_rules': len(self.knowledge_base.get_all_rules()),
            'active_sessions': len(self.conversation_manager.conversations),
            'system_ready': True
        }
        
        try:
            # Test Gemini connection (simple test)
            if not hasattr(self.gemini_client, 'model'):
                status['gemini_client'] = 'error'
                status['system_ready'] = False
                
        except Exception as e:
            status['gemini_client'] = f'error: {str(e)}'
            status['system_ready'] = False
        
        return status