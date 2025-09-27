import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class ConversationManager:
    """
    Manages conversation context and history for medical consultations
    """
    
    def __init__(self):
        self.conversations = {}  # In-memory storage for demo (use database in production)
    
    def create_conversation(self, session_id: str) -> Dict:
        """
        Create a new conversation session
        
        Args:
            session_id (str): Unique session identifier
            
        Returns:
            Dict: New conversation context
        """
        conversation = {
            'session_id': session_id,
            'created_at': datetime.now().isoformat(),
            'messages': [],
            'symptoms_history': [],
            'context': {
                'current_symptoms': [],
                'mentioned_conditions': [],
                'urgency_level': 'unknown'
            }
        }
        
        self.conversations[session_id] = conversation
        logger.info(f"Created new conversation session: {session_id}")
        return conversation
    
    def add_message(self, session_id: str, message: str, message_type: str = 'user') -> None:
        """
        Add a message to conversation history
        
        Args:
            session_id (str): Session identifier
            message (str): Message content
            message_type (str): 'user' or 'assistant'
        """
        if session_id not in self.conversations:
            self.create_conversation(session_id)
        
        message_entry = {
            'timestamp': datetime.now().isoformat(),
            'type': message_type,
            'content': message
        }
        
        self.conversations[session_id]['messages'].append(message_entry)
        logger.info(f"Added {message_type} message to session {session_id}")
    
    def update_context(self, session_id: str, analysis: Dict) -> None:
        """
        Update conversation context with new analysis
        
        Args:
            session_id (str): Session identifier
            analysis (Dict): Medical analysis results
        """
        if session_id not in self.conversations:
            self.create_conversation(session_id)
        
        context = self.conversations[session_id]['context']
        
        # Update current symptoms
        if analysis.get('symptoms'):
            for symptom in analysis['symptoms']:
                if symptom not in context['current_symptoms']:
                    context['current_symptoms'].append(symptom)
        
        # Update urgency level
        if analysis.get('urgency', {}).get('urgency_level'):
            context['urgency_level'] = analysis['urgency']['urgency_level']
        
        # Add to symptoms history
        self.conversations[session_id]['symptoms_history'].append({
            'timestamp': datetime.now().isoformat(),
            'symptoms': analysis.get('symptoms', []),
            'urgency': analysis.get('urgency', {})
        })
        
        logger.info(f"Updated context for session {session_id}")
    
    def get_conversation(self, session_id: str) -> Optional[Dict]:
        """
        Get conversation by session ID
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            Optional[Dict]: Conversation data or None if not found
        """
        return self.conversations.get(session_id)
    
    def get_conversation_summary(self, session_id: str) -> Dict:
        """
        Get a summary of the conversation for context
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            Dict: Conversation summary
        """
        conversation = self.conversations.get(session_id)
        if not conversation:
            return {'error': 'Conversation not found'}
        
        # Get recent messages (last 5)
        recent_messages = conversation['messages'][-5:] if conversation['messages'] else []
        
        # Compile all mentioned symptoms
        all_symptoms = []
        for entry in conversation['symptoms_history']:
            all_symptoms.extend(entry.get('symptoms', []))
        
        # Remove duplicates while preserving order
        unique_symptoms = []
        seen = set()
        for symptom in all_symptoms:
            symptom_name = symptom.get('name', '')
            if symptom_name and symptom_name not in seen:
                unique_symptoms.append(symptom)
                seen.add(symptom_name)
        
        return {
            'session_id': session_id,
            'message_count': len(conversation['messages']),
            'recent_messages': recent_messages,
            'all_symptoms': unique_symptoms,
            'current_urgency': conversation['context'].get('urgency_level', 'unknown'),
            'duration': self._calculate_duration(conversation['created_at'])
        }
    
    def _calculate_duration(self, created_at: str) -> str:
        """
        Calculate conversation duration
        
        Args:
            created_at (str): ISO format timestamp
            
        Returns:
            str: Human readable duration
        """
        try:
            start_time = datetime.fromisoformat(created_at)
            duration = datetime.now() - start_time
            
            if duration.seconds < 60:
                return f"{duration.seconds}s"
            elif duration.seconds < 3600:
                return f"{duration.seconds // 60}m"
            else:
                return f"{duration.seconds // 3600}h {(duration.seconds % 3600) // 60}m"
                
        except Exception as e:
            logger.error(f"Error calculating duration: {str(e)}")
            return "unknown"
    
    def clear_conversation(self, session_id: str) -> bool:
        """
        Clear/delete a conversation
        
        Args:
            session_id (str): Session identifier
            
        Returns:
            bool: True if cleared, False if not found
        """
        if session_id in self.conversations:
            del self.conversations[session_id]
            logger.info(f"Cleared conversation session: {session_id}")
            return True
        return False