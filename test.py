import os
import asyncio
import sys
from dotenv import load_dotenv

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

load_dotenv()

def test_api_keys():
    """Test API key configuration"""
    print("🔑 API Key Configuration Test")
    print("=" * 35)
    
    groq_key = os.getenv("GROQ_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")
    
    if groq_key:
        print(f"✅ GROQ API Key: {groq_key[:10]}...{groq_key[-4:] if len(groq_key) > 14 else groq_key}")
    else:
        print("❌ GROQ API Key: Not configured")
    
    if gemini_key:
        print(f"✅ Gemini API Key: {gemini_key[:10]}...{gemini_key[-4:] if len(gemini_key) > 14 else gemini_key}")
    else:
        print("❌ Gemini API Key: Not configured")
    
    if not groq_key and not gemini_key:
        print("\n⚠️  No API keys configured!")
        print("Please add keys to your .env file:")
        print("GEMINI_API_KEY=your_gemini_key")
        print("GROQ_API_KEY=your_groq_key")
        return False
    
    return True

async def test_hybrid_system():
    """Test the hybrid medical system"""
    if not test_api_keys():
        return
    
    print("\n🧪 Hybrid Medical System Test")
    print("=" * 35)
    
    try:
        from backend.hybrid.hybrid_engine import HybridMedicalEngine
        
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GROQ_API_KEY")
        hybrid_engine = HybridMedicalEngine(api_key)
        
        print("✅ Hybrid engine initialized")
        
        # Test system status
        status = hybrid_engine.get_system_status()
        print(f"✅ System ready: {status['system_ready']}")
        print(f"   - Knowledge base rules: {status['knowledge_base_rules']}")
        
        # Test a simple medical query
        test_query = "I have a mild headache"
        test_session = "test-session"
        
        print(f"\n🩺 Testing medical query: '{test_query}'")
        result = await hybrid_engine.process_consultation(test_query, test_session)
        
        if result.get('processing_successful'):
            response = result['response']
            print("✅ Medical consultation successful!")
            print(f"   - Urgency: {response.get('urgency_level')}")
            print(f"   - Confidence: {response.get('confidence_level')}")
            print(f"   - Primary diagnosis: {response.get('primary_diagnosis') or 'Multiple possibilities'}")
        else:
            print(f"❌ Medical consultation failed: {result.get('error')}")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure dependencies are installed: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ System test failed: {e}")

async def test_legacy_functionality():
    """Test legacy image analysis functionality"""
    print("\n🖼️  Legacy Image Analysis Test")
    print("=" * 35)
    
    try:
        from main import process_image
        
        # Check if test image exists
        test_images = ["test1.png", "test2.jpg", "test3.png"]
        available_image = None
        
        for img in test_images:
            if os.path.exists(img):
                available_image = img
                break
        
        if available_image:
            print(f"✅ Found test image: {available_image}")
            result = process_image(available_image, "Analyze this medical image")
            
            if "error" in result:
                print(f"❌ Image analysis failed: {result['error']}")
            else:
                print("✅ Image analysis successful!")
                for model, response in result.items():
                    if isinstance(response, str) and len(response) > 100:
                        print(f"   - {model}: {response[:100]}...")
                    else:
                        print(f"   - {model}: {response}")
        else:
            print("⚠️  No test images found, skipping image analysis test")
            print(f"   Looked for: {', '.join(test_images)}")
        
    except ImportError as e:
        print(f"❌ Legacy functionality import error: {e}")
    except Exception as e:
        print(f"❌ Legacy functionality test failed: {e}")

async def main():
    """Run all tests"""
    print("🧪 MedIQ System Integration Test")
    print("=" * 40)
    
    # Test hybrid medical system
    await test_hybrid_system()
    
    # Test legacy functionality
    await test_legacy_functionality()
    
    print("\n" + "=" * 40)
    print("🎉 Test Suite Complete!")
    print("\nNext steps:")
    print("1. Start the server: python app.py")
    print("2. Test medical chat: http://localhost:8000")
    print("3. Try CLI tool: python main.py")

if __name__ == "__main__":
    asyncio.run(main())
