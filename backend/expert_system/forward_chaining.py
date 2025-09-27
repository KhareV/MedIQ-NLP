import logging
from typing import Dict, List, Optional
from .knowledge_base import MedicalKnowledgeBase

logger = logging.getLogger(__name__)

class EnhancedForwardChaining:
    """
    Enhanced forward chaining inference engine for medical diagnosis
    Features: 
    - Specialized condition patterns
    - Clinical presentation scoring
    - Inappropriate diagnosis filtering
    - Confidence weighting
    """
    
    def __init__(self, knowledge_base: MedicalKnowledgeBase):
        self.kb = knowledge_base
        
        # Specialized diagnostic patterns
        self.diagnostic_patterns = {
            'biliary_syndrome': {
                'required_symptoms': ['abdominal_pain', 'nausea'],
                'key_indicators': ['jaundice', 'dark_urine', 'clay_stools', 'right_upper_quadrant_pain'],
                'supporting_symptoms': ['fever', 'vomiting', 'fatty_food_intolerance'],
                'weight_multiplier': 2.0,
                'associated_conditions': ['cholelithiasis', 'cholecystitis', 'choledocholithiasis', 'biliary']
            },
            'cardiac_syndrome': {
                'required_symptoms': ['chest_pain'],
                'key_indicators': ['shortness_of_breath', 'sweating', 'left_arm_pain', 'jaw_pain'],
                'supporting_symptoms': ['nausea', 'dizziness', 'palpitations'],
                'weight_multiplier': 2.5,
                'associated_conditions': ['heart', 'cardiac', 'angina', 'myocardial']
            },
            'respiratory_syndrome': {
                'required_symptoms': ['cough'],
                'key_indicators': ['shortness_of_breath', 'fever', 'chest_pain'],
                'supporting_symptoms': ['sputum', 'wheezing', 'fatigue'],
                'weight_multiplier': 1.5,
                'associated_conditions': ['pneumonia', 'bronchitis', 'asthma', 'copd']
            },
            'neurological_syndrome': {
                'required_symptoms': ['headache'],
                'key_indicators': ['nausea', 'light_sensitivity', 'aura', 'neck_stiffness'],
                'supporting_symptoms': ['dizziness', 'confusion', 'vision_changes'],
                'weight_multiplier': 1.8,
                'associated_conditions': ['migraine', 'tension_headache', 'cluster_headache']
            }
        }
        
        # Inappropriate diagnosis combinations
        self.inappropriate_combinations = {
            ('jaundice', 'migraine'): 0.1,  # Very unlikely
            ('dark_urine', 'common_cold'): 0.1,
            ('clay_stools', 'gastroenteritis'): 0.2,
            ('chest_pain', 'common_cold'): 0.1,
            ('severe_abdominal_pain', 'anxiety'): 0.3,
            
            # CRITICAL: Appendicitis exclusions
            ('jaundice', 'appendicitis'): 0.05,  # Appendicitis does NOT cause jaundice
            ('dark_urine', 'appendicitis'): 0.05,  # Appendicitis does NOT cause dark urine
            ('clay_colored_stools', 'appendicitis'): 0.05,  # Appendicitis does NOT cause clay stools
            ('right_upper_quadrant_pain', 'appendicitis'): 0.1,  # Wrong location
            ('right_shoulder_pain', 'appendicitis'): 0.1,  # Biliary referred pain, not appendicitis
            ('pain_after_fatty_foods', 'appendicitis'): 0.2,  # Classic biliary symptom
        }
    
    def diagnose(self, symptoms: List[str]) -> Dict:
        """
        Perform enhanced forward chaining diagnosis
        
        Args:
            symptoms (List[str]): List of patient symptoms
            
        Returns:
            Dict: Enhanced diagnostic results
        """
        try:
            # Normalize symptoms
            normalized_symptoms = [self.kb.normalize_symptom(s) for s in symptoms]
            
            # Check for emergency conditions first
            emergency_matches = self.kb.check_emergency_conditions(normalized_symptoms)
            
            # Identify clinical syndromes
            syndrome_matches = self._identify_syndromes(normalized_symptoms)
            
            # Find matching rules with enhanced scoring
            rule_matches = self._enhanced_match_rules(normalized_symptoms, syndrome_matches)
            
            # Filter inappropriate diagnoses
            filtered_matches = self._filter_inappropriate_diagnoses(rule_matches, normalized_symptoms)
            
            # Analyze body system involvement
            system_involvement = self.kb.get_system_involvement(normalized_symptoms)
            
            # Calculate enhanced assessment
            assessment = self._calculate_enhanced_assessment(filtered_matches, emergency_matches, 
                                                          system_involvement, syndrome_matches)
            
            result = {
                'input_symptoms': symptoms,
                'normalized_symptoms': normalized_symptoms,
                'emergency_conditions': emergency_matches,
                'possible_diagnoses': filtered_matches[:5],  # Top 5 most relevant
                'syndrome_patterns': syndrome_matches,
                'system_involvement': system_involvement,
                'assessment': assessment,
                'inference_method': 'enhanced_forward_chaining'
            }
            
            logger.info(f"Enhanced forward chaining completed for {len(normalized_symptoms)} symptoms")
            return result
            
        except Exception as e:
            logger.error(f"Error in enhanced forward chaining: {str(e)}")
            return self._fallback_diagnosis(symptoms, str(e))
    
    def _identify_syndromes(self, normalized_symptoms: List[str]) -> Dict:
        """Identify clinical syndrome patterns"""
        syndrome_matches = {}
        
        for syndrome_name, pattern in self.diagnostic_patterns.items():
            # Check required symptoms
            required_present = all(
                any(req_symptom in symptom for symptom in normalized_symptoms)
                for req_symptom in pattern['required_symptoms']
            )
            
            if required_present:
                # Count key indicators
                key_indicators_present = sum(
                    1 for indicator in pattern['key_indicators']
                    if any(indicator in symptom for symptom in normalized_symptoms)
                )
                
                # Count supporting symptoms
                supporting_present = sum(
                    1 for support in pattern['supporting_symptoms']
                    if any(support in symptom for symptom in normalized_symptoms)
                )
                
                # Calculate syndrome confidence
                total_possible = len(pattern['key_indicators']) + len(pattern['supporting_symptoms'])
                syndrome_confidence = (key_indicators_present * 2 + supporting_present) / (total_possible + len(pattern['key_indicators']))
                
                if syndrome_confidence > 0.3:  # Minimum threshold
                    syndrome_matches[syndrome_name] = {
                        'confidence': syndrome_confidence,
                        'key_indicators_present': key_indicators_present,
                        'supporting_present': supporting_present,
                        'weight_multiplier': pattern['weight_multiplier']
                    }
        
        return syndrome_matches
    
    def _enhanced_match_rules(self, normalized_symptoms: List[str], syndrome_matches: Dict) -> List[Dict]:
        """Enhanced rule matching with syndrome weighting"""
        rule_matches = []
        
        for rule in self.kb.get_all_rules():
            rule_conditions = rule.get('conditions', [])
            matched_conditions = []
            
            # Count symptom matches
            for condition in rule_conditions:
                if any(condition in symptom or symptom in condition for symptom in normalized_symptoms):
                    matched_conditions.append(condition)
            
            if matched_conditions:
                # Base confidence calculation
                match_ratio = len(matched_conditions) / len(rule_conditions)
                base_confidence = rule.get('confidence', 0.5) * match_ratio
                
                # Apply syndrome weighting
                syndrome_boost = 1.0
                rule_name_lower = rule.get('name', '').lower()
                
                for syndrome_name, syndrome_data in syndrome_matches.items():
                    pattern = self.diagnostic_patterns[syndrome_name]
                    if any(assoc_condition in rule_name_lower for assoc_condition in pattern['associated_conditions']):
                        syndrome_boost = max(syndrome_boost, syndrome_data['weight_multiplier'] * syndrome_data['confidence'])
                
                # Calculate final confidence
                calculated_confidence = min(0.95, base_confidence * syndrome_boost)
                
                rule_match = {
                    'name': rule.get('name', 'Unknown'),
                    'id': rule.get('id', ''),
                    'matched_symptoms': len(matched_conditions),
                    'total_conditions': len(rule_conditions),
                    'match_ratio': match_ratio,
                    'base_confidence': base_confidence,
                    'syndrome_boost': syndrome_boost,
                    'calculated_confidence': calculated_confidence,
                    'severity': rule.get('severity', 'unknown'),
                    'recommendations': rule.get('recommendations', []),
                    'duration': rule.get('duration', 'unknown'),
                    'matched_conditions': matched_conditions
                }
                
                rule_matches.append(rule_match)
        
        # Sort by calculated confidence
        rule_matches.sort(key=lambda x: x['calculated_confidence'], reverse=True)
        return rule_matches
    
    def _filter_inappropriate_diagnoses(self, rule_matches: List[Dict], normalized_symptoms: List[str]) -> List[Dict]:
        """Filter out clinically inappropriate diagnoses"""
        filtered_matches = []
        
        for rule_match in rule_matches:
            rule_name_lower = rule_match['name'].lower()
            is_inappropriate = False
            penalty_factor = 1.0
            
            # Check for inappropriate combinations
            for symptom in normalized_symptoms:
                for (symptom_pattern, diagnosis_pattern), penalty in self.inappropriate_combinations.items():
                    if (symptom_pattern in symptom.lower() and diagnosis_pattern in rule_name_lower):
                        penalty_factor = min(penalty_factor, penalty)
                        if penalty < 0.2:  # Very inappropriate
                            is_inappropriate = True
                            break
                if is_inappropriate:
                    break
            
            if not is_inappropriate:
                # Apply penalty if somewhat inappropriate
                if penalty_factor < 1.0:
                    rule_match['calculated_confidence'] *= penalty_factor
                    rule_match['appropriateness_penalty'] = penalty_factor
                
                # Only include if confidence is still reasonable
                if rule_match['calculated_confidence'] > 0.1:
                    filtered_matches.append(rule_match)
        
        # Re-sort after penalty application
        filtered_matches.sort(key=lambda x: x['calculated_confidence'], reverse=True)
        return filtered_matches
    
    def _calculate_enhanced_assessment(self, rule_matches: List[Dict], emergency_matches: List[Dict], 
                                     system_involvement: Dict, syndrome_matches: Dict) -> Dict:
        """Calculate enhanced diagnostic assessment"""
        if emergency_matches:
            return {
                'urgency': 'emergency',
                'confidence': 'high',
                'primary_concern': emergency_matches[0]['name'],
                'recommendation': 'immediate_medical_attention'
            }
        
        if rule_matches:
            top_match = rule_matches[0]
            confidence_level = 'high' if top_match['calculated_confidence'] > 0.8 else \
                             'moderate' if top_match['calculated_confidence'] > 0.5 else 'low'
            
            # Determine urgency based on syndrome patterns and severity
            urgency = 'routine'
            if any('biliary' in syndrome or 'cardiac' in syndrome for syndrome in syndrome_matches.keys()):
                urgency = 'urgent'
            elif top_match.get('severity') in ['moderate_to_severe', 'severe']:
                urgency = 'moderate'
            
            return {
                'urgency': urgency,
                'confidence': confidence_level,
                'primary_concern': top_match['name'],
                'confidence_score': top_match['calculated_confidence'],
                'recommendation': self._get_urgency_recommendation(urgency)
            }
        
        return {
            'urgency': 'routine',
            'confidence': 'low',
            'primary_concern': 'Symptom evaluation needed',
            'recommendation': 'monitor_and_consult_if_needed'
        }
    
    def _get_urgency_recommendation(self, urgency: str) -> str:
        """Get recommendation based on urgency level"""
        recommendations = {
            'emergency': 'immediate_medical_attention',
            'urgent': 'seek_care_within_24_hours',
            'moderate': 'schedule_medical_appointment',
            'routine': 'monitor_and_consult_if_needed'
        }
        return recommendations.get(urgency, 'monitor_and_consult_if_needed')
    
    def _fallback_diagnosis(self, symptoms: List[str], error: str) -> Dict:
        """Fallback diagnosis when main process fails"""
        return {
            'error': error,
            'input_symptoms': symptoms,
            'normalized_symptoms': [self.kb.normalize_symptom(s) for s in symptoms],
            'emergency_conditions': [],
            'possible_diagnoses': [],
            'assessment': {
                'urgency': 'moderate',
                'confidence': 'low',
                'primary_concern': 'Unable to process symptoms',
                'recommendation': 'consult_healthcare_professional'
            },
            'inference_method': 'fallback'
        }

# Maintain backward compatibility
ForwardChaining = EnhancedForwardChaining
