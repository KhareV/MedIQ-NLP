import logging
from typing import Dict, List, Optional
import statistics
import re

logger = logging.getLogger(__name__)

class ConsensusEngine:
    """
    Enhanced consensus engine that merges results from Gemini AI and Expert System
    with professional-grade confidence scoring and urgency classification
    """
    
    def __init__(self):
        self.weights = {
            'gemini': 0.8,      # Increased weight for AI analysis (was 0.75)
            'expert_system': 0.2  # Decreased weight for rule-based system (was 0.25)
        }
        
        # Enhanced urgency indicators
        self.emergency_indicators = {
            'critical': ['chest_pain', 'severe_abdominal_pain', 'difficulty_breathing', 'loss_of_consciousness', 'severe_bleeding'],
            'urgent': ['jaundice', 'dark_urine', 'clay_stools', 'severe_headache', 'high_fever', 'persistent_vomiting'],
            'moderate': ['mild_fever', 'nausea', 'fatigue', 'mild_pain']
        }
        
        # Classic presentation patterns for confidence bonus
        self.classic_presentations = {
            'biliary': {
                'required': ['abdominal_pain', 'nausea'],
                'bonus': ['jaundice', 'dark_urine', 'clay_stools', 'right_upper_quadrant_pain'],
                'confidence_boost': 0.3
            },
            'cardiac': {
                'required': ['chest_pain'],
                'bonus': ['shortness_of_breath', 'sweating', 'nausea', 'left_arm_pain'],
                'confidence_boost': 0.25
            },
            'migraine': {
                'required': ['severe_headache'],
                'bonus': ['nausea', 'light_sensitivity', 'aura'],
                'confidence_boost': 0.2
            }
        }
    
    def build_consensus(self, gemini_analysis: Dict, expert_analysis: Dict, 
                       context: Optional[Dict] = None) -> Dict:
        """
        Build enhanced consensus between AI and expert system results
        
        Args:
            gemini_analysis (Dict): Results from Gemini AI analysis
            expert_analysis (Dict): Results from expert system
            context (Optional[Dict]): Additional context information
            
        Returns:
            Dict: Enhanced unified consensus diagnosis
        """
        try:
            # Extract key information from both analyses
            gemini_symptoms = gemini_analysis.get('symptoms', [])
            expert_diagnoses = expert_analysis.get('possible_diagnoses', [])
            emergency_conditions = expert_analysis.get('emergency_conditions', [])
            
            # Check for emergency situations first
            if emergency_conditions or gemini_analysis.get('urgency', {}).get('urgency_level') == 'emergency':
                return self._handle_emergency_consensus(gemini_analysis, expert_analysis)
            
            # Build unified symptom profile
            unified_symptoms = self._unify_symptoms(gemini_symptoms, expert_analysis)
            
            # Create enhanced consensus diagnosis with improved logic
            consensus_diagnoses = self._enhanced_merge_diagnoses(gemini_analysis, expert_diagnoses, unified_symptoms)
            
            # Calculate enhanced overall confidence
            overall_confidence = self._calculate_enhanced_confidence(gemini_analysis, expert_analysis, unified_symptoms)
            
            # Determine enhanced consensus urgency
            consensus_urgency = self._enhanced_urgency_assessment(unified_symptoms, consensus_diagnoses)
            
            # Generate condition-specific recommendations
            specific_recommendations = self._generate_specific_recommendations(consensus_diagnoses, unified_symptoms)
            
            # Generate general recommendations
            recommendations = self._merge_recommendations(gemini_analysis, expert_analysis)
            
            consensus = {
                'unified_symptoms': unified_symptoms,
                'consensus_diagnoses': consensus_diagnoses,
                'overall_confidence': overall_confidence,
                'consensus_urgency': consensus_urgency,
                'recommendations': recommendations,
                'specific_recommendations': specific_recommendations,
                'sources': {
                    'gemini_confidence': self._extract_gemini_confidence(gemini_analysis),
                    'expert_confidence': self._extract_expert_confidence(expert_analysis),
                    'consensus_method': 'weighted_average'
                },
                'emergency_flags': emergency_conditions,
                'analysis_timestamp': self._get_timestamp()
            }
            
            logger.info("Successfully built consensus between AI and expert system")
            return consensus
            
        except Exception as e:
            logger.error(f"Error building consensus: {str(e)}")
            return self._fallback_consensus(gemini_analysis, expert_analysis, str(e))
    
    def _handle_emergency_consensus(self, gemini_analysis: Dict, expert_analysis: Dict) -> Dict:
        """
        Handle emergency situations with immediate consensus
        
        Args:
            gemini_analysis (Dict): Gemini analysis results
            expert_analysis (Dict): Expert system results
            
        Returns:
            Dict: Emergency consensus
        """
        emergency_conditions = expert_analysis.get('emergency_conditions', [])
        gemini_urgency = gemini_analysis.get('urgency', {})
        
        primary_emergency = None
        if emergency_conditions:
            primary_emergency = emergency_conditions[0].get('name', 'Emergency Condition')
        elif gemini_urgency.get('urgency_level') == 'emergency':
            primary_emergency = 'Critical Medical Situation'
        
        return {
            'unified_symptoms': gemini_analysis.get('symptoms', []),
            'consensus_diagnoses': [{
                'name': primary_emergency,
                'confidence': 0.95,
                'source': 'emergency_consensus',
                'urgency': 'emergency'
            }],
            'overall_confidence': 0.95,
            'consensus_urgency': {
                'level': 'emergency',
                'recommendation': 'seek_immediate_medical_attention',
                'action': 'call_emergency_services'
            },
            'recommendations': ['call_911', 'go_to_emergency_room', 'do_not_delay'],
            'sources': {'consensus_method': 'emergency_override'},
            'emergency_flags': emergency_conditions,
            'analysis_timestamp': self._get_timestamp()
        }
    
    def _unify_symptoms(self, gemini_symptoms: List[Dict], expert_analysis: Dict) -> List[Dict]:
        """
        Unify symptoms from both sources
        
        Args:
            gemini_symptoms (List[Dict]): Symptoms from Gemini
            expert_analysis (Dict): Expert system analysis
            
        Returns:
            List[Dict]: Unified symptom list
        """
        unified = []
        expert_symptoms = expert_analysis.get('normalized_symptoms', [])
        
        # Start with Gemini symptoms (more detailed)
        for symptom in gemini_symptoms:
            unified_symptom = {
                'name': symptom.get('name', ''),
                'severity': symptom.get('severity', 'unknown'),
                'duration': symptom.get('duration', 'unknown'),
                'location': symptom.get('location', 'unknown'),
                'source': 'gemini',
                'confidence': 0.8
            }
            unified.append(unified_symptom)
        
        # Add expert system symptoms that weren't covered
        gemini_symptom_names = [s.get('name', '').lower() for s in gemini_symptoms]
        for expert_symptom in expert_symptoms:
            if expert_symptom.lower() not in gemini_symptom_names:
                unified_symptom = {
                    'name': expert_symptom,
                    'severity': 'unknown',
                    'duration': 'unknown',
                    'location': 'unknown',
                    'source': 'expert_system',
                    'confidence': 0.6
                }
                unified.append(unified_symptom)
        
        return unified
    
    def _merge_diagnoses(self, gemini_analysis: Dict, expert_diagnoses: List[Dict]) -> List[Dict]:
        """
        Merge diagnoses from both sources
        
        Args:
            gemini_analysis (Dict): Gemini analysis
            expert_diagnoses (List[Dict]): Expert system diagnoses
            
        Returns:
            List[Dict]: Merged diagnosis list
        """
        merged = []
        
        # Process expert system diagnoses first (more structured)
        for expert_dx in expert_diagnoses[:3]:  # Top 3 from expert system
            merged_dx = {
                'name': expert_dx.get('condition_name', 'Unknown'),
                'confidence': expert_dx.get('calculated_confidence', 0) * self.weights['expert_system'],
                'source': 'expert_system',
                'evidence': {
                    'matched_conditions': expert_dx.get('matched_conditions', []),
                    'severity': expert_dx.get('severity', 'unknown'),
                    'recommendations': expert_dx.get('recommendations', [])
                },
                'reasoning': f"Matched {len(expert_dx.get('matched_conditions', []))} of {expert_dx.get('total_conditions', 0)} conditions"
            }
            merged.append(merged_dx)
        
        # Add Gemini insight if available
        if gemini_analysis.get('urgency'):
            urgency_data = gemini_analysis['urgency']
            if urgency_data.get('urgency_level') != 'low':
                gemini_dx = {
                    'name': 'AI-Identified Condition',
                    'confidence': 0.7 * self.weights['gemini'],
                    'source': 'gemini',
                    'evidence': {
                        'urgency_level': urgency_data.get('urgency_level'),
                        'reasoning': urgency_data.get('reasoning', '')
                    },
                    'reasoning': urgency_data.get('reasoning', 'AI assessment based on symptom pattern')
                }
                merged.append(gemini_dx)
        
        # Sort by confidence
        merged.sort(key=lambda x: x['confidence'], reverse=True)
        
        return merged
    
    def _calculate_overall_confidence(self, gemini_analysis: Dict, expert_analysis: Dict) -> float:
        """
        Calculate overall consensus confidence
        
        Args:
            gemini_analysis (Dict): Gemini analysis
            expert_analysis (Dict): Expert system analysis
            
        Returns:
            float: Overall confidence score
        """
        confidences = []
        
        # Gemini confidence
        gemini_confidence = self._extract_gemini_confidence(gemini_analysis)
        weighted_gemini = gemini_confidence * self.weights['gemini'] if gemini_confidence > 0 else 0

        # Expert system confidence
        expert_confidence = self._extract_expert_confidence(expert_analysis)
        weighted_expert = expert_confidence * self.weights['expert_system'] if expert_confidence > 0 else 0

        # Use weighted sum instead of averaging to emphasize Gemini more
        total_weight = 0
        if gemini_confidence > 0:
            total_weight += self.weights['gemini']
        if expert_confidence > 0:
            total_weight += self.weights['expert_system']
            
        if total_weight > 0:
            return (weighted_gemini + weighted_expert) / total_weight
        
        return 0.5  # Default moderate confidence    def _determine_consensus_urgency(self, gemini_analysis: Dict, expert_analysis: Dict) -> Dict:
        """
        Determine consensus urgency level
        
        Args:
            gemini_analysis (Dict): Gemini analysis
            expert_analysis (Dict): Expert system analysis
            
        Returns:
            Dict: Consensus urgency assessment
        """
        urgency_levels = {'low': 1, 'moderate': 2, 'high': 3, 'emergency': 4}
        
        # Get urgency from both sources
        gemini_urgency = gemini_analysis.get('urgency', {}).get('urgency_level', 'moderate')
        expert_urgency = expert_analysis.get('assessment', {}).get('urgency_level', 'low')
        
        # Check for emergency conditions
        if expert_analysis.get('emergency_conditions') or gemini_urgency == 'emergency':
            return {
                'level': 'emergency',
                'recommendation': 'seek_immediate_medical_attention',
                'reasoning': 'Emergency condition detected'
            }
        
        # Calculate weighted urgency
        gemini_score = urgency_levels.get(gemini_urgency, 2) * self.weights['gemini']
        expert_score = urgency_levels.get(expert_urgency, 1) * self.weights['expert_system']
        
        total_score = gemini_score + expert_score
        
        if total_score >= 3:
            level = 'high'
            recommendation = 'seek_medical_attention_today'
        elif total_score >= 2:
            level = 'moderate'
            recommendation = 'schedule_medical_appointment'
        else:
            level = 'low'
            recommendation = 'monitor_symptoms'
        
        return {
            'level': level,
            'recommendation': recommendation,
            'reasoning': f'Consensus based on AI ({gemini_urgency}) and expert system ({expert_urgency}) analysis'
        }
    
    def _merge_recommendations(self, gemini_analysis: Dict, expert_analysis: Dict) -> List[str]:
        """
        Merge recommendations from both sources
        
        Args:
            gemini_analysis (Dict): Gemini analysis
            expert_analysis (Dict): Expert system analysis
            
        Returns:
            List[str]: Merged recommendations
        """
        recommendations = set()
        
        # Add expert system recommendations
        for diagnosis in expert_analysis.get('possible_diagnoses', []):
            recs = diagnosis.get('recommendations', [])
            recommendations.update(recs)
        
        # Add general recommendations from assessment
        assessment_recs = expert_analysis.get('assessment', {}).get('recommendations', [])
        recommendations.update(assessment_recs)
        
        # Add Gemini urgency recommendations
        gemini_urgency = gemini_analysis.get('urgency', {})
        if gemini_urgency.get('recommendation'):
            recommendations.add(gemini_urgency['recommendation'])
        
        # Always add professional consultation
        recommendations.add('consult_healthcare_professional')
        
        return list(recommendations)
    
    def _extract_gemini_confidence(self, gemini_analysis: Dict) -> float:
        """Extract confidence score from Gemini analysis"""
        if gemini_analysis.get('symptoms'):
            # Higher base confidence for Gemini's sophisticated analysis
            return 0.8  # Increased from 0.7
        return 0.65  # Increased from 0.5
    
    def _extract_expert_confidence(self, expert_analysis: Dict) -> float:
        """Extract confidence score from expert system analysis"""
        diagnoses = expert_analysis.get('possible_diagnoses', [])
        if diagnoses:
            return diagnoses[0].get('calculated_confidence', 0.5)
        return 0.3
    
    def _calculate_enhanced_confidence(self, gemini_analysis: Dict, expert_analysis: Dict, 
                                     unified_symptoms: List[Dict]) -> float:
        """
        Enhanced confidence calculation with classic presentation bonus
        
        Args:
            gemini_analysis (Dict): AI analysis results
            expert_analysis (Dict): Expert system results
            unified_symptoms (List[Dict]): Unified symptom list
            
        Returns:
            float: Enhanced confidence score (0.0 - 1.0)
        """
        # Base confidence from both systems
        gemini_conf = self._extract_gemini_confidence(gemini_analysis)
        expert_conf = self._extract_expert_confidence(expert_analysis)
        
        # Weighted base confidence
        base_confidence = (gemini_conf * self.weights['gemini']) + (expert_conf * self.weights['expert_system'])
        
        # Classic presentation bonus
        symptom_names = [s.get('name', '').lower() for s in unified_symptoms]
        classic_bonus = self._calculate_classic_presentation_bonus(symptom_names)
        
        # Emergency symptom weight
        emergency_weight = self._calculate_emergency_weight(symptom_names)
        
        # Symptom match ratio bonus
        symptom_count = len(unified_symptoms)
        symptom_bonus = min(0.2, symptom_count * 0.02) if symptom_count > 5 else 0
        
        # Calculate final confidence
        final_confidence = base_confidence + classic_bonus + emergency_weight + symptom_bonus
        
        # Cap at 0.95 to maintain medical uncertainty
        return min(0.95, max(0.1, final_confidence))
    
    def _calculate_classic_presentation_bonus(self, symptom_names: List[str]) -> float:
        """Calculate bonus for classic medical presentations"""
        max_bonus = 0.0
        
        for condition, pattern in self.classic_presentations.items():
            required_count = sum(1 for req in pattern['required'] 
                               if any(req in name for name in symptom_names))
            bonus_count = sum(1 for bonus in pattern['bonus']
                            if any(bonus in name for name in symptom_names))
            
            if required_count >= len(pattern['required']) and bonus_count >= 2:
                max_bonus = max(max_bonus, pattern['confidence_boost'])
        
        return max_bonus
    
    def _calculate_emergency_weight(self, symptom_names: List[str]) -> float:
        """Calculate weight for emergency symptoms"""
        critical_count = sum(1 for symptom in self.emergency_indicators['critical']
                           if any(symptom in name for name in symptom_names))
        urgent_count = sum(1 for symptom in self.emergency_indicators['urgent']
                         if any(symptom in name for name in symptom_names))
        
        if critical_count > 0:
            return 0.3  # High boost for critical symptoms
        elif urgent_count >= 2:
            return 0.2  # Medium boost for multiple urgent symptoms
        elif urgent_count == 1:
            return 0.1  # Small boost for single urgent symptom
        
        return 0.0
    
    def _enhanced_urgency_assessment(self, symptoms: List[Dict], diagnoses: List[Dict]) -> Dict:
        """
        Enhanced 3-tier urgency classification system
        
        Args:
            symptoms (List[Dict]): Unified symptoms
            diagnoses (List[Dict]): Consensus diagnoses
            
        Returns:
            Dict: Enhanced urgency assessment
        """
        symptom_names = [s.get('name', '').lower() for s in symptoms]
        
        # Check for critical emergency indicators
        critical_symptoms = [s for s in self.emergency_indicators['critical']
                           if any(s in name for name in symptom_names)]
        
        # Check for urgent indicators
        urgent_symptoms = [s for s in self.emergency_indicators['urgent']
                         if any(s in name for name in symptom_names)]
        
        # Emergency level determination
        if critical_symptoms:
            return {
                'level': 'emergency',
                'recommendation': 'call_911_immediately',
                'action': 'emergency_services',
                'timeframe': 'immediate',
                'reasoning': f"Critical symptoms detected: {', '.join(critical_symptoms)}"
            }
        elif len(urgent_symptoms) >= 2 or ('jaundice' in str(symptom_names) and 'abdominal_pain' in str(symptom_names)):
            return {
                'level': 'urgent',
                'recommendation': 'seek_medical_attention_within_24_hours',
                'action': 'urgent_care_or_ed',
                'timeframe': '24_hours',
                'reasoning': f"Urgent symptoms requiring prompt evaluation: {', '.join(urgent_symptoms)}"
            }
        elif urgent_symptoms or any(d.get('confidence', 0) > 0.7 for d in diagnoses):
            return {
                'level': 'moderate',
                'recommendation': 'schedule_medical_appointment',
                'action': 'primary_care_physician',
                'timeframe': '2_to_7_days',
                'reasoning': "Symptoms warrant medical evaluation"
            }
        else:
            return {
                'level': 'routine',
                'recommendation': 'monitor_symptoms',
                'action': 'self_care_with_monitoring',
                'timeframe': 'as_needed',
                'reasoning': "Symptoms suggest minor condition, monitor for changes"
            }
    
    def _enhanced_merge_diagnoses(self, gemini_analysis: Dict, expert_diagnoses: List[Dict], 
                                 unified_symptoms: List[Dict]) -> List[Dict]:
        """
        Enhanced diagnosis merging with relevance filtering
        
        Args:
            gemini_analysis (Dict): AI analysis
            expert_diagnoses (List[Dict]): Expert diagnoses  
            unified_symptoms (List[Dict]): Unified symptoms
            
        Returns:
            List[Dict]: Filtered and enhanced diagnoses
        """
        merged_diagnoses = []
        symptom_names = [s.get('name', '').lower() for s in unified_symptoms]
        
        # Add AI primary diagnosis with enhanced confidence and additional boost
        ai_diagnosis = gemini_analysis.get('diagnosis', {})
        if ai_diagnosis:
            enhanced_confidence = self._calculate_enhanced_confidence(gemini_analysis, {'possible_diagnoses': expert_diagnoses}, unified_symptoms)
            # Apply additional boost to AI diagnosis confidence
            ai_confidence_boost = enhanced_confidence * 1.15  # 15% boost
            merged_diagnoses.append({
                'name': ai_diagnosis.get('condition', 'AI-Identified Condition'),
                'confidence': min(0.95, ai_confidence_boost),  # Cap at 0.95
                'source': 'ai_analysis',
                'reasoning': ai_diagnosis.get('reasoning', ''),
                'symptoms_matched': len(unified_symptoms)
            })
        
        # Add relevant expert diagnoses (filter out inappropriate ones)
        for diagnosis in expert_diagnoses[:3]:  # Limit to top 3
            diagnosis_name = diagnosis.get('name', '').lower()
            
            # Skip obviously irrelevant diagnoses
            if self._is_diagnosis_relevant(diagnosis_name, symptom_names):
                merged_diagnoses.append({
                    'name': diagnosis.get('name', 'Unknown'),
                    'confidence': diagnosis.get('calculated_confidence', 0.5),
                    'source': 'expert_system',
                    'symptoms_matched': diagnosis.get('matched_symptoms', 0),
                    'total_conditions': diagnosis.get('total_conditions', 1)
                })
        
        # Sort by confidence and return top diagnoses
        merged_diagnoses.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        return merged_diagnoses[:3]  # Return top 3 most likely
    
    def _is_diagnosis_relevant(self, diagnosis_name: str, symptom_names: List[str]) -> bool:
        """Check if a diagnosis is relevant to the symptom pattern"""
        
        # Define incompatible combinations
        incompatible_combinations = {
            'migraine': ['jaundice', 'dark_urine', 'abdominal_pain'],
            'gastroenteritis': ['jaundice', 'clay_stools', 'chronic_pain'],
            'common_cold': ['severe_pain', 'jaundice', 'chest_pain']
        }
        
        # Check for incompatible symptoms
        if diagnosis_name in incompatible_combinations:
            incompatible_symptoms = incompatible_combinations[diagnosis_name]
            for incompatible in incompatible_symptoms:
                if any(incompatible in symptom for symptom in symptom_names):
                    return False
        
        return True
    
    def _generate_specific_recommendations(self, diagnoses: List[Dict], symptoms: List[Dict]) -> List[str]:
        """
        Generate condition-specific recommendations
        
        Args:
            diagnoses (List[Dict]): Consensus diagnoses
            symptoms (List[Dict]): Unified symptoms
            
        Returns:
            List[str]: Specific recommendations
        """
        recommendations = []
        
        if not diagnoses:
            return ["Monitor symptoms closely", "Consult healthcare professional if symptoms persist"]
        
        primary_diagnosis = diagnoses[0].get('name', '').lower()
        symptom_names = [s.get('name', '').lower() for s in symptoms]
        
        # Biliary/Gallbladder conditions
        if any(term in primary_diagnosis for term in ['biliary', 'gallbladder', 'cholecyst', 'bile']):
            recommendations.extend([
                "Avoid fatty foods completely (fried foods, dairy, spicy foods)",
                "Stay hydrated with clear fluids",
                "Seek medical evaluation within 24 hours for imaging studies",
                "Request: Liver function tests, CBC, lipase, right upper quadrant ultrasound"
            ])
            
        # Cardiac conditions
        elif any(term in primary_diagnosis for term in ['heart', 'cardiac', 'angina']):
            recommendations.extend([
                "Seek immediate medical attention",
                "Avoid strenuous activity",
                "Take prescribed nitroglycerin if available",
                "Call 911 if chest pain worsens or persists"
            ])
            
        # Respiratory conditions  
        elif any(term in primary_diagnosis for term in ['pneumonia', 'bronchitis', 'asthma']):
            recommendations.extend([
                "Rest and avoid strenuous activities",
                "Stay well hydrated",
                "Use prescribed inhalers as directed",
                "Seek medical attention if breathing difficulties worsen"
            ])
            
        # General recommendations based on urgency
        urgency = self._enhanced_urgency_assessment(symptoms, diagnoses)
        if urgency['level'] == 'urgent':
            recommendations.insert(0, "🚨 Seek medical attention within 24 hours - Do not delay")
        elif urgency['level'] == 'emergency':
            recommendations.insert(0, "🚨 CALL 911 IMMEDIATELY - This is a medical emergency")
            
        return recommendations
    
    def _generate_specific_recommendations(self, diagnoses: List[Dict], symptoms: List[Dict]) -> Dict:
        """
        Generate condition-specific recommendations with immediate actions, dietary guidance, and emergency indicators
        
        Args:
            diagnoses (List[Dict]): Consensus diagnoses
            symptoms (List[Dict]): Unified symptoms
            
        Returns:
            Dict: Detailed condition-specific recommendations
        """
        if not diagnoses:
            return {
                'immediate_actions': ['Monitor symptoms closely'],
                'dietary_guidance': ['Maintain balanced diet', 'Stay hydrated'],
                'emergency_signs': ['Severe worsening of symptoms', 'New concerning symptoms'],
                'follow_up': ['Consult healthcare provider if symptoms persist > 3 days']
            }
        
        primary_diagnosis = diagnoses[0].get('name', '').lower()
        symptom_names = [s.get('name', '').lower() for s in symptoms]
        
        recommendations = {
            'immediate_actions': [],
            'dietary_guidance': [],
            'emergency_signs': [],
            'follow_up': []
        }
        
        # Biliary conditions (liver, gallbladder)
        if any(term in primary_diagnosis for term in ['hepatitis', 'gallbladder', 'biliary', 'jaundice', 'liver']):
            recommendations['immediate_actions'].extend([
                'Rest and avoid alcohol completely',
                'Avoid fatty, greasy foods',
                'Take acetaminophen cautiously (liver toxicity risk)'
            ])
            recommendations['dietary_guidance'].extend([
                'Low-fat diet (avoid fried foods, butter, oils)',
                'Small, frequent meals',
                'Increase fiber intake (fruits, vegetables)',
                'Avoid alcohol completely until cleared by physician'
            ])
            recommendations['emergency_signs'].extend([
                'Severe abdominal pain',
                'High fever with chills',
                'Increasing yellowing of skin/eyes',
                'Dark urine becoming darker',
                'Confusion or mental status changes'
            ])
            recommendations['follow_up'] = ['Urgent referral to gastroenterologist or hepatologist within 24-48 hours']
        
        # Cardiac conditions
        elif any(term in primary_diagnosis for term in ['heart', 'cardiac', 'myocardial', 'angina', 'coronary']):
            recommendations['immediate_actions'].extend([
                'Rest immediately and avoid physical exertion',
                'Take prescribed nitroglycerin if available',
                'Sit upright if short of breath',
                'Chew aspirin (325mg) if not allergic and no bleeding risk'
            ])
            recommendations['dietary_guidance'].extend([
                'Low-sodium diet (< 2000mg per day)',
                'Avoid caffeine and stimulants',
                'Heart-healthy foods: lean proteins, vegetables, fruits',
                'Limit saturated fats and cholesterol'
            ])
            recommendations['emergency_signs'].extend([
                'Severe or crushing chest pain',
                'Pain radiating to jaw, neck, or left arm',
                'Severe shortness of breath',
                'Loss of consciousness or severe dizziness',
                'Cold sweats with chest discomfort'
            ])
            recommendations['follow_up'] = ['IMMEDIATE: Call 911 or go to emergency department']
        
        # Respiratory conditions
        elif any(term in primary_diagnosis for term in ['pneumonia', 'bronchitis', 'respiratory', 'lung', 'asthma']):
            recommendations['immediate_actions'].extend([
                'Use prescribed inhalers as directed',
                'Elevate head when sleeping',
                'Use humidifier or breathe steam from shower',
                'Avoid irritants (smoke, strong odors)'
            ])
            recommendations['dietary_guidance'].extend([
                'Increase fluid intake (warm liquids preferred)',
                'Honey and warm tea for cough relief',
                'Avoid dairy if increased mucus production',
                'Light, easily digestible foods'
            ])
            recommendations['emergency_signs'].extend([
                'Severe difficulty breathing or shortness of breath at rest',
                'Bluish lips, face, or fingernails',
                'High fever (>101.3°F) with breathing difficulties',
                'Chest pain with breathing',
                'Inability to speak in full sentences due to breathlessness'
            ])
            recommendations['follow_up'] = ['Follow up with primary care physician within 24-48 hours']
        
        # Gastrointestinal conditions
        elif any(term in primary_diagnosis for term in ['gastritis', 'ulcer', 'gastroenteritis', 'stomach', 'intestinal']):
            recommendations['immediate_actions'].extend([
                'Rest stomach with clear liquids initially',
                'BRAT diet (Bananas, Rice, Applesauce, Toast)',
                'Avoid NSAIDs (ibuprofen, aspirin)',
                'Small, frequent sips of clear fluids'
            ])
            recommendations['dietary_guidance'].extend([
                'Bland foods: rice, toast, bananas, applesauce',
                'Avoid spicy, acidic, or fatty foods',
                'Avoid alcohol and caffeine',
                'Probiotics may help restore gut balance',
                'Stay hydrated with electrolyte solutions'
            ])
            recommendations['emergency_signs'].extend([
                'Severe abdominal pain',
                'Blood in vomit or stool',
                'Signs of dehydration (dizziness, dry mouth, little urination)',
                'High fever with abdominal pain',
                'Persistent vomiting preventing fluid intake'
            ])
            recommendations['follow_up'] = ['Consult physician if symptoms persist > 2-3 days']
        
        # Infectious conditions
        elif any(term in primary_diagnosis for term in ['infection', 'viral', 'bacterial', 'flu', 'cold']):
            recommendations['immediate_actions'].extend([
                'Get plenty of rest (8+ hours sleep)',
                'Isolate to prevent spreading',
                'Hand hygiene frequently',
                'Take temperature regularly'
            ])
            recommendations['dietary_guidance'].extend([
                'Increase fluid intake significantly',
                'Warm broths and soups',
                'Foods rich in Vitamin C',
                'Avoid alcohol and excessive caffeine',
                'Light, nutritious foods that are easy to digest'
            ])
            recommendations['emergency_signs'].extend([
                'High fever (>103°F) or fever lasting >3 days',
                'Difficulty breathing or chest pain',
                'Severe headache with neck stiffness',
                'Persistent vomiting or inability to keep fluids down',
                'Signs of dehydration'
            ])
            recommendations['follow_up'] = ['Monitor for 24-48 hours, consult physician if worsening']
        
        # Neurological conditions
        elif any(term in primary_diagnosis for term in ['migraine', 'headache', 'neurological', 'nerve']):
            recommendations['immediate_actions'].extend([
                'Rest in dark, quiet environment',
                'Apply cold or warm compress to head/neck',
                'Avoid bright lights and loud sounds',
                'Take prescribed medications as directed'
            ])
            recommendations['dietary_guidance'].extend([
                'Stay well hydrated',
                'Avoid known trigger foods (aged cheese, wine, chocolate)',
                'Regular meals to maintain blood sugar',
                'Consider magnesium supplements (consult physician first)'
            ])
            recommendations['emergency_signs'].extend([
                'Sudden, severe headache ("worst headache of life")',
                'Headache with fever, neck stiffness, or rash',
                'Headache with vision changes or weakness',
                'Loss of consciousness or confusion',
                'Headache after head injury'
            ])
            recommendations['follow_up'] = ['Follow up with neurologist or primary care if severe/recurrent']
        
        # Default recommendations for unclear diagnoses
        else:
            recommendations['immediate_actions'].extend([
                'Monitor symptoms closely',
                'Rest and avoid strenuous activity',
                'Stay hydrated',
                'Take over-the-counter medications as appropriate for symptoms'
            ])
            recommendations['dietary_guidance'].extend([
                'Maintain balanced, nutritious diet',
                'Stay well hydrated with water',
                'Avoid alcohol if feeling unwell',
                'Light, easily digestible foods if nauseous'
            ])
            recommendations['emergency_signs'].extend([
                'Severe worsening of any symptoms',
                'High fever (>101.3°F)',
                'Persistent vomiting or inability to keep fluids down',
                'Severe pain not relieved by over-the-counter medications',
                'Any new concerning symptoms'
            ])
            recommendations['follow_up'] = ['Consult healthcare provider if symptoms persist or worsen']
        
        # Add urgency-based modifications
        urgency_assessment = self._enhanced_urgency_assessment(symptoms, diagnoses)
        if urgency_assessment['level'] == 'emergency':
            recommendations['immediate_actions'].insert(0, '🚨 CALL 911 IMMEDIATELY - Do not delay')
        elif urgency_assessment['level'] == 'urgent':
            recommendations['immediate_actions'].insert(0, '⚠️ Seek medical attention within 24 hours')
        
        return recommendations
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _fallback_consensus(self, gemini_analysis: Dict, expert_analysis: Dict, error: str) -> Dict:
        """
        Fallback consensus when main consensus building fails
        
        Args:
            gemini_analysis (Dict): Gemini analysis
            expert_analysis (Dict): Expert system analysis
            error (str): Error message
            
        Returns:
            Dict: Fallback consensus
        """
        return {
            'unified_symptoms': gemini_analysis.get('symptoms', []),
            'consensus_diagnoses': [{
                'name': 'Unable to determine diagnosis',
                'confidence': 0.3,
                'source': 'fallback',
                'reasoning': 'Error in consensus building'
            }],
            'overall_confidence': 0.3,
            'consensus_urgency': {
                'level': 'moderate',
                'recommendation': 'consult_healthcare_professional',
                'reasoning': 'Unable to assess urgency properly'
            },
            'recommendations': ['consult_healthcare_professional'],
            'sources': {'error': error, 'consensus_method': 'fallback'},
            'emergency_flags': [],
            'analysis_timestamp': self._get_timestamp()
        }