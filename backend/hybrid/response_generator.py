import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class ResponseGenerator:
    """
    Generates professional medical responses based on consensus diagnosis
    """
    
    def __init__(self):
        self.response_templates = self._initialize_templates()
    
    def generate_response(self, consensus: Dict, conversation_context: Optional[Dict] = None) -> Dict:
        """
        Generate a comprehensive medical response based on consensus
        
        Args:
            consensus (Dict): Consensus diagnosis from ConsensusEngine
            conversation_context (Optional[Dict]): Previous conversation context
            
        Returns:
            Dict: Generated response with text, actions, and metadata
        """
        try:
            # Check for emergency first
            if consensus.get('consensus_urgency', {}).get('level') == 'emergency':
                return self._generate_emergency_response(consensus)
            
            # Generate main response components
            greeting = self._generate_greeting(conversation_context)
            analysis_summary = self._generate_analysis_summary(consensus)
            diagnosis_explanation = self._generate_diagnosis_explanation(consensus)
            recommendations = self._generate_recommendations_text(consensus)
            follow_up = self._generate_follow_up(consensus)
            disclaimer = self._generate_disclaimer()
            
            # Combine into full response
            response_text = f"{greeting}\n\n{analysis_summary}\n\n{diagnosis_explanation}\n\n{recommendations}\n\n{follow_up}\n\n{disclaimer}"
            
            response = {
                'response_text': response_text.strip(),
                'urgency_level': consensus.get('consensus_urgency', {}).get('level', 'moderate'),
                'confidence_level': self._categorize_confidence(consensus.get('overall_confidence', 0.5)),
                'primary_diagnosis': self._extract_primary_diagnosis(consensus),
                'action_items': self._extract_action_items(consensus),
                'follow_up_questions': self._generate_follow_up_questions(consensus),
                'emergency_warning': consensus.get('consensus_urgency', {}).get('level') == 'emergency',
                'sources_used': self._extract_sources(consensus),
                'response_metadata': {
                    'response_type': 'medical_consultation',
                    'confidence_score': consensus.get('overall_confidence', 0.5),
                    'symptoms_analyzed': len(consensus.get('unified_symptoms', [])),
                    'diagnoses_considered': len(consensus.get('consensus_diagnoses', []))
                }
            }
            
            logger.info("Generated comprehensive medical response")
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return self._generate_fallback_response(consensus, str(e))
    
    def _generate_emergency_response(self, consensus: Dict) -> Dict:
        """
        Generate emergency response for critical situations
        
        Args:
            consensus (Dict): Consensus with emergency conditions
            
        Returns:
            Dict: Emergency response
        """
        emergency_conditions = consensus.get('emergency_flags', [])
        primary_emergency = emergency_conditions[0].get('name', 'Emergency Condition') if emergency_conditions else 'Critical Situation'
        
        response_text = f"""⚠️ EMERGENCY MEDICAL SITUATION DETECTED ⚠️

Based on your symptoms, you may be experiencing: {primary_emergency}

🚨 IMMEDIATE ACTION REQUIRED:
• Call emergency services (911) NOW
• Do not delay seeking medical attention
• If possible, have someone stay with you
• Do not drive yourself to the hospital

Your symptoms suggest a potentially life-threatening condition that requires immediate professional medical intervention.

TIME IS CRITICAL - Please seek emergency medical care immediately.

This assessment is based on medical AI analysis and should not replace immediate emergency care."""
        
        return {
            'response_text': response_text,
            'urgency_level': 'emergency',
            'confidence_level': 'high',
            'primary_diagnosis': primary_emergency,
            'action_items': ['call_911', 'seek_immediate_care', 'do_not_delay'],
            'follow_up_questions': [],
            'emergency_warning': True,
            'sources_used': ['expert_system', 'ai_analysis'],
            'response_metadata': {
                'response_type': 'emergency_alert',
                'confidence_score': 0.95,
                'emergency_detected': True
            }
        }
    
    def _generate_greeting(self, context: Optional[Dict] = None) -> str:
        """Generate appropriate greeting based on context"""
        if context and context.get('message_count', 0) > 0:
            return "Thank you for providing additional information."
        return "Hello! I've analyzed your symptoms and medical information."
    
    def _generate_analysis_summary(self, consensus: Dict) -> str:
        """Generate summary of the analysis performed"""
        symptoms_count = len(consensus.get('unified_symptoms', []))
        diagnoses_count = len(consensus.get('consensus_diagnoses', []))
        
        summary = f"I've analyzed {symptoms_count} symptoms using both AI medical analysis and clinical decision support systems."
        
        if diagnoses_count > 0:
            summary += f" I've identified {diagnoses_count} possible condition(s) that match your symptom pattern."
        
        return summary
    
    def _generate_diagnosis_explanation(self, consensus: Dict) -> str:
        """Generate explanation of possible diagnoses"""
        diagnoses = consensus.get('consensus_diagnoses', [])
        
        if not diagnoses:
            return "I was unable to identify specific conditions based on the symptoms provided. This doesn't mean nothing is wrong - it may indicate the need for further medical evaluation."
        
        explanation = "Based on your symptoms, here are the most likely possibilities:\n"
        
        for i, diagnosis in enumerate(diagnoses[:3], 1):  # Top 3 diagnoses
            name = diagnosis.get('name', 'Unknown condition')
            confidence = diagnosis.get('confidence', 0) * 100
            reasoning = diagnosis.get('reasoning', 'Pattern matching analysis')
            
            explanation += f"\n{i}. **{name}** (Confidence: {confidence:.1f}%)\n"
            explanation += f"   • {reasoning}\n"
            
            evidence = diagnosis.get('evidence', {})
            if evidence.get('matched_conditions'):
                matched = ', '.join(evidence['matched_conditions'])
                explanation += f"   • Matching symptoms: {matched}\n"
        
        return explanation
    
    def _generate_recommendations_text(self, consensus: Dict) -> str:
        """Generate recommendations text"""
        recommendations = consensus.get('recommendations', [])
        urgency = consensus.get('consensus_urgency', {})
        
        rec_text = "**Recommended Actions:**\n"
        
        # Add urgency-based recommendation first
        urgency_rec = urgency.get('recommendation', '')
        if urgency_rec == 'seek_immediate_medical_attention':
            rec_text += "• Seek medical attention immediately - consider emergency room or urgent care\n"
        elif urgency_rec == 'schedule_medical_appointment':
            rec_text += "• Schedule an appointment with your healthcare provider within the next few days\n"
        elif urgency_rec == 'monitor_symptoms':
            rec_text += "• Monitor your symptoms closely and seek care if they worsen\n"
        
        # Add specific recommendations
        recommendation_map = {
            'rest': 'Get adequate rest and avoid strenuous activities',
            'fluids': 'Stay well hydrated with plenty of fluids',
            'otc_pain_relief': 'Consider over-the-counter pain relief as directed',
            'antihistamines': 'Antihistamines may help if allergies are suspected',
            'breathing_exercises': 'Practice deep breathing and relaxation techniques',
            'ice': 'Apply ice to affected areas to reduce inflammation',
            'consult_healthcare_professional': 'Consult with a healthcare professional for proper diagnosis and treatment'
        }
        
        for rec in recommendations:
            if rec in recommendation_map:
                rec_text += f"• {recommendation_map[rec]}\n"
        
        return rec_text
    
    def _generate_follow_up(self, consensus: Dict) -> str:
        """Generate follow-up guidance"""
        urgency_level = consensus.get('consensus_urgency', {}).get('level', 'moderate')
        
        if urgency_level == 'high':
            return "**Important:** Seek medical attention today. If symptoms worsen or you develop new concerning symptoms, don't hesitate to seek immediate care."
        elif urgency_level == 'moderate':
            return "**Follow-up:** Schedule a medical appointment if symptoms persist or worsen. Monitor your condition closely."
        else:
            return "**Monitoring:** Keep track of your symptoms. Seek medical care if they persist, worsen, or if you develop new concerning symptoms."
    
    def _generate_follow_up_questions(self, consensus: Dict) -> List[str]:
        """Generate relevant follow-up questions"""
        questions = []
        
        symptoms = consensus.get('unified_symptoms', [])
        
        # Generic follow-up questions
        if symptoms:
            questions.extend([
                "How long have you been experiencing these symptoms?",
                "Have your symptoms gotten better, worse, or stayed the same?",
                "Are you currently taking any medications?",
                "Do you have any known allergies or medical conditions?"
            ])
        
        # Specific questions based on diagnoses
        diagnoses = consensus.get('consensus_diagnoses', [])
        for diagnosis in diagnoses[:2]:  # Top 2 diagnoses
            name = diagnosis.get('name', '').lower()
            if 'pain' in name:
                questions.append("On a scale of 1-10, how would you rate your pain?")
            if 'fever' in name or 'flu' in name:
                questions.append("Have you had a fever? If so, what was your temperature?")
            if 'respiratory' in name or 'cough' in name:
                questions.append("Are you having any difficulty breathing?")
        
        return questions[:4]  # Limit to 4 questions
    
    def _generate_disclaimer(self) -> str:
        """Generate medical disclaimer"""
        return """**Important Disclaimer:**
This assessment is based on AI analysis and clinical decision support systems. It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always consult with qualified healthcare professionals for medical concerns. In case of emergency, call 911 immediately."""
    
    def _categorize_confidence(self, confidence: float) -> str:
        """Categorize confidence level"""
        if confidence >= 0.8:
            return 'high'
        elif confidence >= 0.6:
            return 'moderate'
        elif confidence >= 0.4:
            return 'low'
        else:
            return 'very_low'
    
    def _extract_primary_diagnosis(self, consensus: Dict) -> Optional[str]:
        """Extract primary diagnosis from consensus"""
        diagnoses = consensus.get('consensus_diagnoses', [])
        if diagnoses:
            return diagnoses[0].get('name')
        return None
    
    def _extract_action_items(self, consensus: Dict) -> List[str]:
        """Extract actionable items from consensus"""
        actions = []
        
        urgency = consensus.get('consensus_urgency', {})
        if urgency.get('recommendation'):
            actions.append(urgency['recommendation'])
        
        recommendations = consensus.get('recommendations', [])
        for rec in recommendations[:5]:  # Limit to 5 actions
            if rec not in actions:
                actions.append(rec)
        
        return actions
    
    def _extract_sources(self, consensus: Dict) -> List[str]:
        """Extract sources used in analysis"""
        sources = []
        
        for diagnosis in consensus.get('consensus_diagnoses', []):
            source = diagnosis.get('source')
            if source and source not in sources:
                sources.append(source)
        
        return sources if sources else ['ai_analysis', 'expert_system']
    
    def _generate_fallback_response(self, consensus: Dict, error: str) -> Dict:
        """Generate fallback response when main generation fails"""
        return {
            'response_text': """I apologize, but I encountered an issue analyzing your symptoms completely. 

Based on what I could process, I recommend:
• Consulting with a healthcare professional for proper evaluation
• Monitoring your symptoms closely
• Seeking immediate care if symptoms are severe or worsening

Please don't rely solely on this assessment - professional medical evaluation is important for accurate diagnosis and treatment.

**Disclaimer:** This is not a substitute for professional medical advice. Always consult healthcare professionals for medical concerns.""",
            'urgency_level': 'moderate',
            'confidence_level': 'low',
            'primary_diagnosis': None,
            'action_items': ['consult_healthcare_professional'],
            'follow_up_questions': ['Could you describe your symptoms in more detail?'],
            'emergency_warning': False,
            'sources_used': ['fallback'],
            'response_metadata': {
                'response_type': 'fallback',
                'error': error,
                'confidence_score': 0.3
            }
        }
    
    def _initialize_templates(self) -> Dict:
        """Initialize response templates for different scenarios"""
        return {
            'emergency': "⚠️ EMERGENCY: {condition} - Seek immediate medical attention!",
            'high_urgency': "Important: {condition} may require prompt medical attention.",
            'moderate': "Based on your symptoms, you may have {condition}.",
            'low_confidence': "Your symptoms are unclear. Please consult a healthcare provider."
        }