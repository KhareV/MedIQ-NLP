import logging
from typing import Dict, List, Optional, Tuple
from .knowledge_base import MedicalKnowledgeBase

logger = logging.getLogger(__name__)

class BackwardChaining:
    """
    Backward chaining inference engine for medical diagnosis validation
    Hypothesis → Verify with symptoms and evidence
    """
    
    def __init__(self, knowledge_base: MedicalKnowledgeBase):
        self.kb = knowledge_base
    
    def validate_diagnosis(self, hypothesis: str, symptoms: List[str], evidence: Optional[Dict] = None) -> Dict:
        """
        Validate a diagnostic hypothesis using backward chaining
        
        Args:
            hypothesis (str): Proposed diagnosis to validate
            symptoms (List[str]): Patient's symptoms
            evidence (Optional[Dict]): Additional evidence/context
            
        Returns:
            Dict: Validation results
        """
        try:
            # Normalize inputs
            normalized_symptoms = [self.kb.normalize_symptom(s) for s in symptoms]
            
            # Find rules that could support this hypothesis
            supporting_rules = self._find_supporting_rules(hypothesis)
            
            if not supporting_rules:
                return {
                    'hypothesis': hypothesis,
                    'validation_result': 'no_rules_found',
                    'confidence': 0.0,
                    'explanation': f"No knowledge base rules found for '{hypothesis}'"
                }
            
            # Validate each supporting rule
            validations = []
            for rule in supporting_rules:
                validation = self._validate_rule(rule, normalized_symptoms, evidence)
                validations.append(validation)
            
            # Calculate overall validation
            overall_result = self._calculate_overall_validation(validations)
            
            result = {
                'hypothesis': hypothesis,
                'input_symptoms': symptoms,
                'normalized_symptoms': normalized_symptoms,
                'supporting_rules': len(supporting_rules),
                'rule_validations': validations,
                'overall_validation': overall_result,
                'inference_method': 'backward_chaining'
            }
            
            logger.info(f"Backward chaining validation completed for hypothesis: {hypothesis}")
            return result
            
        except Exception as e:
            logger.error(f"Error in backward chaining validation: {str(e)}")
            return {
                'hypothesis': hypothesis,
                'error': str(e),
                'validation_result': 'error',
                'confidence': 0.0
            }
    
    def validate_multiple_hypotheses(self, hypotheses: List[str], symptoms: List[str]) -> Dict:
        """
        Validate multiple diagnostic hypotheses
        
        Args:
            hypotheses (List[str]): List of proposed diagnoses
            symptoms (List[str]): Patient's symptoms
            
        Returns:
            Dict: Validation results for all hypotheses
        """
        results = {}
        
        for hypothesis in hypotheses:
            validation = self.validate_diagnosis(hypothesis, symptoms)
            results[hypothesis] = validation
        
        # Rank hypotheses by validation confidence
        ranked_hypotheses = sorted(
            results.items(),
            key=lambda x: x[1].get('overall_validation', {}).get('confidence', 0),
            reverse=True
        )
        
        return {
            'hypotheses_tested': len(hypotheses),
            'individual_validations': results,
            'ranked_hypotheses': ranked_hypotheses,
            'best_hypothesis': ranked_hypotheses[0] if ranked_hypotheses else None
        }
    
    def _find_supporting_rules(self, hypothesis: str) -> List[Dict]:
        """
        Find knowledge base rules that could support the hypothesis
        
        Args:
            hypothesis (str): Diagnostic hypothesis
            
        Returns:
            List[Dict]: Rules that might support this diagnosis
        """
        supporting_rules = []
        hypothesis_lower = hypothesis.lower()
        
        for rule in self.kb.get_all_rules():
            rule_name = rule.get('name', '').lower()
            rule_id = rule.get('id', '').lower()
            
            # Exact match
            if hypothesis_lower == rule_name or hypothesis_lower in rule_name:
                supporting_rules.append(rule)
            # Partial match in rule ID
            elif hypothesis_lower in rule_id or any(word in rule_name for word in hypothesis_lower.split()):
                supporting_rules.append(rule)
        
        return supporting_rules
    
    def _validate_rule(self, rule: Dict, symptoms: List[str], evidence: Optional[Dict] = None) -> Dict:
        """
        Validate a specific rule against symptoms and evidence
        
        Args:
            rule (Dict): Knowledge base rule
            symptoms (List[str]): Normalized symptoms
            evidence (Optional[Dict]): Additional evidence
            
        Returns:
            Dict: Rule validation result
        """
        rule_conditions = rule.get('conditions', [])
        rule_name = rule.get('name', 'Unknown')
        
        # Check which conditions are satisfied
        satisfied_conditions = [c for c in rule_conditions if c in symptoms]
        unsatisfied_conditions = [c for c in rule_conditions if c not in symptoms]
        
        # Calculate satisfaction ratio
        satisfaction_ratio = len(satisfied_conditions) / len(rule_conditions) if rule_conditions else 0
        
        # Determine validation level
        validation_level = self._determine_validation_level(satisfaction_ratio)
        
        # Calculate confidence
        base_confidence = rule.get('confidence', 0.5)
        validation_confidence = satisfaction_ratio * base_confidence
        
        # Apply evidence modifiers if available
        if evidence:
            validation_confidence = self._apply_evidence_modifiers(validation_confidence, evidence, rule)
        
        return {
            'rule_id': rule.get('id'),
            'rule_name': rule_name,
            'total_conditions': len(rule_conditions),
            'satisfied_conditions': satisfied_conditions,
            'unsatisfied_conditions': unsatisfied_conditions,
            'satisfaction_ratio': satisfaction_ratio,
            'validation_level': validation_level,
            'base_confidence': base_confidence,
            'validation_confidence': validation_confidence,
            'severity': rule.get('severity', 'unknown')
        }
    
    def _determine_validation_level(self, satisfaction_ratio: float) -> str:
        """
        Determine validation level based on condition satisfaction ratio
        
        Args:
            satisfaction_ratio (float): Ratio of satisfied conditions
            
        Returns:
            str: Validation level
        """
        if satisfaction_ratio >= 0.8:
            return 'strong_support'
        elif satisfaction_ratio >= 0.6:
            return 'moderate_support'
        elif satisfaction_ratio >= 0.4:
            return 'weak_support'
        elif satisfaction_ratio > 0:
            return 'minimal_support'
        else:
            return 'no_support'
    
    def _apply_evidence_modifiers(self, confidence: float, evidence: Dict, rule: Dict) -> float:
        """
        Apply evidence-based modifiers to confidence
        
        Args:
            confidence (float): Base confidence
            evidence (Dict): Additional evidence
            rule (Dict): Knowledge base rule
            
        Returns:
            float: Modified confidence
        """
        modified_confidence = confidence
        
        # Age-based modifiers
        age = evidence.get('age')
        if age:
            rule_name = rule.get('name', '').lower()
            if 'cold' in rule_name and age > 65:
                modified_confidence *= 0.9  # Older adults may have different presentations
            elif 'anxiety' in rule_name and 18 <= age <= 35:
                modified_confidence *= 1.1  # More common in younger adults
        
        # Duration modifiers
        duration = evidence.get('symptom_duration')
        if duration:
            if 'acute' in rule.get('duration', '') and duration > 14:
                modified_confidence *= 0.8  # Acute conditions shouldn't last long
            elif 'chronic' in rule.get('duration', '') and duration < 7:
                modified_confidence *= 0.7  # Chronic conditions take time
        
        # Severity modifiers
        reported_severity = evidence.get('severity')
        rule_severity = rule.get('severity', 'mild')
        
        if reported_severity and rule_severity:
            severity_match = self._match_severity_levels(reported_severity, rule_severity)
            modified_confidence *= severity_match
        
        return min(modified_confidence, 1.0)
    
    def _match_severity_levels(self, reported: str, rule_severity: str) -> float:
        """
        Match reported severity with rule severity
        
        Args:
            reported (str): Patient-reported severity
            rule_severity (str): Rule's expected severity
            
        Returns:
            float: Matching factor
        """
        severity_levels = {
            'mild': 1,
            'moderate': 2,
            'severe': 3,
            'critical': 4
        }
        
        reported_level = severity_levels.get(reported.lower(), 2)
        rule_level = severity_levels.get(rule_severity.lower(), 2)
        
        # Perfect match gets 1.0, one level off gets 0.9, etc.
        difference = abs(reported_level - rule_level)
        return max(0.6, 1.0 - (difference * 0.1))
    
    def _calculate_overall_validation(self, validations: List[Dict]) -> Dict:
        """
        Calculate overall validation result from individual rule validations
        
        Args:
            validations (List[Dict]): List of rule validation results
            
        Returns:
            Dict: Overall validation assessment
        """
        if not validations:
            return {
                'result': 'no_validation_possible',
                'confidence': 0.0,
                'explanation': 'No rules could be validated'
            }
        
        # Find best validation
        best_validation = max(validations, key=lambda x: x['validation_confidence'])
        
        # Calculate weighted average confidence
        total_confidence = sum(v['validation_confidence'] for v in validations)
        avg_confidence = total_confidence / len(validations)
        
        # Determine overall result
        best_level = best_validation['validation_level']
        
        if best_level in ['strong_support', 'moderate_support']:
            result = 'hypothesis_supported'
        elif best_level == 'weak_support':
            result = 'hypothesis_weakly_supported'
        else:
            result = 'hypothesis_not_supported'
        
        return {
            'result': result,
            'confidence': avg_confidence,
            'best_validation': best_validation,
            'total_rules_validated': len(validations),
            'explanation': self._generate_validation_explanation(validations, best_validation)
        }
    
    def _generate_validation_explanation(self, validations: List[Dict], best_validation: Dict) -> str:
        """
        Generate explanation for validation results
        
        Args:
            validations (List[Dict]): All validation results
            best_validation (Dict): Best validation result
            
        Returns:
            str: Human-readable explanation
        """
        rule_name = best_validation.get('rule_name', 'Unknown')
        confidence = best_validation.get('validation_confidence', 0) * 100
        satisfied = len(best_validation.get('satisfied_conditions', []))
        total = best_validation.get('total_conditions', 0)
        
        explanation = f"The hypothesis is best supported by the '{rule_name}' rule "
        explanation += f"with {confidence:.1f}% confidence. "
        explanation += f"Patient symptoms match {satisfied}/{total} expected conditions."
        
        if len(validations) > 1:
            explanation += f" Evaluated {len(validations)} total rules."
        
        return explanation