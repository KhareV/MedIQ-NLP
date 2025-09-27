# MedIQ Medical AI System - Hybrid Architecture

## 🏥 Project Overview

MedIQ is an advanced hybrid medical consultation system that combines the power of Google Gemini AI with traditional expert system logic to provide comprehensive medical analysis and guidance.

## 🏗️ Architecture

The system employs a hybrid approach:

- **Gemini AI Engine**: Advanced natural language processing and medical text analysis
- **Expert System**: Rule-based medical knowledge with forward/backward chaining
- **Consensus Engine**: Merges AI and expert system results for unified diagnosis
- **Real-time Chat Interface**: WebSocket-based medical consultation chat

## 📁 Project Structure

```
nlp/
├── backend/
│   ├── gemini_engine/
│   │   ├── gemini_client.py          # Google Gemini API wrapper
│   │   ├── medical_analyzer.py       # Medical text analysis
│   │   └── conversation_manager.py   # Context management
│   ├── expert_system/
│   │   ├── forward_chaining.py       # Symptoms → Diagnosis
│   │   ├── backward_chaining.py      # Diagnosis validation
│   │   └── knowledge_base.py         # Medical rules database
│   ├── hybrid/
│   │   ├── consensus_engine.py       # Merge AI + Logic results
│   │   ├── response_generator.py     # Final response creation
│   │   └── hybrid_engine.py          # Main orchestration
│   └── api/
│       └── main.py                   # FastAPI server with WebSocket
├── templates/
│   └── index.html                    # Real-time chat interface
├── app.py                           # Application entry point
├── requirements.txt                 # Dependencies
├── README.md                        # This file
└── .env.template                    # Environment configuration template
```

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Clone the repository and navigate to directory
cd d:\nlp

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate    # Windows PowerShell

# Install dependencies
pip install -r requirements.txt
```

### 2. API Key Configuration

```bash
# Copy the environment template
copy .env.template .env

# Edit .env and add your API keys:
# GEMINI_API_KEY=your_actual_gemini_api_key_here
# GROQ_API_KEY=your_groq_api_key_here (optional backup)
```

### 3. Run the Application

```bash
# Start the server
python app.py

# Or run directly with uvicorn
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Access the Interface

Open your browser and navigate to: `http://localhost:8000`

## 🩺 Medical Knowledge Base

The system includes comprehensive medical knowledge covering:

- **Common Conditions**: Cold, flu, headaches, digestive issues
- **Emergency Conditions**: Heart attack, stroke, allergic reactions
- **Body Systems**: Cardiovascular, respiratory, neurological, etc.
- **Symptom Mapping**: Normalized symptom vocabulary
- **Treatment Recommendations**: Evidence-based guidance

## 🔒 Safety & Disclaimers

### Important Medical Disclaimers

⚠️ **CRITICAL NOTICE**: This system is for educational and informational purposes only.

- **NOT a substitute** for professional medical advice
- **Always consult** qualified healthcare professionals
- **Call emergency services** for urgent medical situations
- **Do not delay** seeking appropriate medical care

## 🧪 Testing the System

### Basic Functionality Test

1. **Start the server**: `python app.py`
2. **Open browser**: Navigate to `http://localhost:8000`
3. **Test connection**: Verify WebSocket connection is established
4. **Send message**: Try "I have a headache and feel nauseous"
5. **Check response**: Verify hybrid analysis and recommendations

---

**⚠️ MEDICAL DISCLAIMER**: This AI assistant provides health information for educational purposes only. It is not intended to replace professional medical advice, diagnosis, or treatment. Always seek the advice of qualified healthcare providers with questions about medical conditions.
