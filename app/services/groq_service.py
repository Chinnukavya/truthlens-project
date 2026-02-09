from groq import Groq
import os

# Try to get API key from environment
api_key = os.getenv("GROQ_API_KEY")

# If not in environment, try loading from .env
if not api_key:
    try:
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("GROQ_API_KEY")
    except:
        pass

# Initialize Groq client
if api_key:
    client = Groq(api_key=api_key)
    print(f"✅ Groq API Key loaded successfully")
else:
    client = None
    print("❌ WARNING: GROQ_API_KEY not found!")


def generate_ai_report(text, detection_result):
    """Generate detailed AI report using Groq (FREE)"""
    
    if not client:
        return {
            "success": False,
            "error": "Groq API key not configured"
        }
    
    result = detection_result.get("result", "unknown")
    confidence = detection_result.get("confidence", 0)
    explanation = detection_result.get("explanation", [])
    
    prompt = f"""You are a fact-checking expert. Analyze this content:

CONTENT: {text}

AI DETECTION:
- Classification: {result.upper()}
- Confidence: {confidence * 100:.1f}%

KEY FINDINGS:
{chr(10).join(str(e) for e in explanation)}

Generate a clear, helpful report with:

1. EXECUTIVE SUMMARY (2-3 sentences)
   - What is this content?
   - Why was it flagged as {result}?

2. DETAILED ANALYSIS (4-5 points)
   - Writing style assessment
   - Red flags or positive indicators
   - Credibility signals

3. RISK ASSESSMENT
   - Risk level: LOW/MEDIUM/HIGH
   - Potential harm if shared

4. RECOMMENDATIONS (3-4 actionable steps)
   - What should the user do?
   - How to verify this?
   - Safe to share or not?

5. MEDIA LITERACY TIPS
   - How to spot similar content
   - Warning signs to watch for

Keep it clear and educational."""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # ✅ UPDATED MODEL
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert fact-checker helping people identify misinformation."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        return {
            "success": True,
            "report": response.choices[0].message.content,
            "model": "Llama 3.3 70B (Groq)",
            "cost": "FREE"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def generate_fallback_report(detection_result):
    """Fallback if AI fails"""
    result = detection_result.get("result", "unknown")
    confidence = detection_result.get("confidence", 0)
    explanation = detection_result.get("explanation", [])
    tips = detection_result.get("immediate_tips", [])
    
    return f"""BASIC ANALYSIS REPORT
=====================

CLASSIFICATION: {result.upper()}
Confidence: {confidence * 100:.1f}%

KEY FINDINGS:
{chr(10).join('- ' + str(e) for e in explanation)}

IMMEDIATE TIPS:
{chr(10).join('- ' + str(t) for t in tips)}

This is a basic report generated without AI. For a more detailed analysis, please ensure the Groq API key is configured correctly."""
