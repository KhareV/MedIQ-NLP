#!/usr/bin/env python3
"""
Debug the actual output flow to see where the disconnect is
"""
from backend.expert_system.knowledge_base import MedicalKnowledgeBase
from backend.expert_system.forward_chaining import EnhancedForwardChaining
from backend.hybrid.consensus_engine import ConsensusEngine
from backend.hybrid.response_generator import ResponseGenerator
import json

def debug_output_flow():
    print("🔧 DEBUGGING OUTPUT FLOW")
    print("=" * 50)
    
    # Initialize components
    kb = MedicalKnowledgeBase()
    expert = EnhancedForwardChaining(kb)
    consensus_engine = ConsensusEngine()
    response_gen = ResponseGenerator()
    
    # User's exact symptoms that should trigger appendicitis emergency
    symptoms = [
        "sharp pain in lower right abdomen",
        "started near navel", 
        "now at McBurney's point",
        "fever 102°F",
        "no jaundice"
    ]
    
    print(f"Input symptoms: {symptoms}")
    
    # Step 1: Expert system analysis
    print(f"\n🔍 STEP 1: Expert System Analysis")
    expert_result = expert.diagnose(symptoms)
    print(f"Emergency conditions found: {len(expert_result['emergency_conditions'])}")
    for emergency in expert_result['emergency_conditions']:
        print(f"  - {emergency['name']} ({emergency['match_percentage']:.1%})")
    
    # Step 2: Mock Gemini analysis (since we don't have real Gemini here)
    print(f"\n🤖 STEP 2: Mock Gemini Analysis")
    mock_gemini = {
        "symptoms": [{"name": sym} for sym in symptoms],
        "diagnosis": {
            "condition": "Acute Appendicitis", 
            "reasoning": "Classic presentation with RLQ pain and McBurney point"
        },
        "urgency": {
            "urgency_level": "emergency",
            "recommendation": "immediate_medical_attention"
        }
    }
    
    # Step 3: Consensus building
    print(f"\n⚖️  STEP 3: Consensus Building")
    consensus_result = consensus_engine.build_consensus(mock_gemini, expert_result)
    
    print(f"Consensus urgency level: {consensus_result.get('consensus_urgency', {}).get('level', 'MISSING')}")
    print(f"Emergency flags: {len(consensus_result.get('emergency_flags', []))}")
    print(f"Overall confidence: {consensus_result.get('overall_confidence', 0):.2f}")
    
    # Step 4: Response generation
    print(f"\n📝 STEP 4: Response Generation")
    final_response = response_gen.generate_response(consensus_result)
    
    print(f"Final urgency level: {final_response.get('urgency_level', 'MISSING')}")
    print(f"Primary diagnosis: {final_response.get('primary_diagnosis', 'MISSING')}")
    print(f"Emergency warning: {final_response.get('emergency_warning', False)}")
    
    print(f"\n📋 Response Preview:")
    response_text = final_response.get('response_text', '')
    print(response_text[:200] + "..." if len(response_text) > 200 else response_text)
    
    # Debug: Check full consensus structure
    print(f"\n🔍 DEBUG: Full Consensus Structure")
    print(f"Keys in consensus: {list(consensus_result.keys())}")
    print(f"Consensus urgency: {consensus_result.get('consensus_urgency', 'MISSING')}")

if __name__ == "__main__":
    debug_output_flow()