import joblib
import re
import numpy as np
from scipy.sparse import hstack
import os

# Get the base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load trained models
fake_model = joblib.load(os.path.join(BASE_DIR, "models", "fake_model.pkl"))
fake_vectorizer = joblib.load(os.path.join(BASE_DIR, "models", "fake_vectorizer.pkl"))
feature_cols = joblib.load(os.path.join(BASE_DIR, "models", "fake_feature_cols.pkl"))


def clean_text(text):
    """Clean and preprocess text"""
    text = str(text)
    text = text.lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", "", text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def extract_features(text):
    """Extract engineered features from text"""
    features = {}
    
    features['text_length'] = len(str(text))
    features['word_count'] = len(str(text).split())
    features['exclamation_count'] = str(text).count('!')
    features['question_count'] = str(text).count('?')
    features['uppercase_ratio'] = sum(1 for c in str(text) if c.isupper()) / (len(str(text)) + 1)
    features['all_caps_words'] = sum(1 for word in str(text).split() if word.isupper() and len(word) > 1)
    
    sensational_words = ['shocking', 'unbelievable', 'amazing', 'won\'t believe', 
                        'this is why', 'what happened', 'breaking', 'urgent',
                        'secret', 'truth', 'exposed', 'revealed']
    features['sensational_score'] = sum(word in str(text).lower() for word in sensational_words)
    
    emotional_words = ['outrage', 'shocking', 'disgusting', 'unbelievable', 
                      'horrifying', 'amazing', 'incredible']
    features['emotional_score'] = sum(word in str(text).lower() for word in emotional_words)
    
    return np.array([features[col] for col in feature_cols]).reshape(1, -1)


def generate_explanation(text, prediction, base_confidence, feature_values, verification_results=None):
    """Generate human-readable explanation with verification results"""
    
    reasons = []
    tips = []
    
    # Extract feature values
    text_length = feature_values[0][0]
    word_count = feature_values[0][1]
    exclamation_count = feature_values[0][2]
    question_count = feature_values[0][3]
    uppercase_ratio = feature_values[0][4]
    all_caps_words = feature_values[0][5]
    sensational_score = feature_values[0][6]
    emotional_score = feature_values[0][7]
    
    # Start with base confidence as a float
    adjusted_confidence = float(base_confidence)
    
    # Adjust confidence based on verification
    if verification_results is not None and isinstance(verification_results, dict):
        confidence_adj = verification_results.get('confidence_adjustment', 0)
        if confidence_adj != 0:
            adjustment = float(confidence_adj) / 100.0
            if prediction == 1:  # If classified as fake
                adjusted_confidence = max(0.0, adjusted_confidence - adjustment)
            else:  # If classified as real
                adjusted_confidence = min(1.0, adjusted_confidence + adjustment)
    
    if prediction == 1:  # FAKE NEWS
        reasons.append("**Classification: Potentially Fake News**")
        
        if sensational_score > 0:
            reasons.append(f"• Contains {int(sensational_score)} sensational/clickbait words (e.g., 'shocking', 'unbelievable', 'breaking')")
            tips.append("Be cautious of headlines that use exaggerated language to grab attention")
        
        if emotional_score > 0:
            reasons.append(f"• Uses {int(emotional_score)} highly emotional words designed to provoke strong reactions")
            tips.append("Emotional language is often used to bypass critical thinking")
        
        if exclamation_count > 1:
            reasons.append(f"• Excessive punctuation ({int(exclamation_count)} exclamation marks) suggests sensationalism")
            tips.append("Credible news sources rarely use multiple exclamation marks")
        
        if all_caps_words > 1:
            reasons.append(f"• Contains {int(all_caps_words)} fully capitalized words (SHOUTING)")
            tips.append("ALL CAPS words are common in misinformation to create urgency or fear")
        
        if uppercase_ratio > 0.15:
            reasons.append(f"• High capitalization ratio ({uppercase_ratio:.1%}) indicates aggressive tone")
            tips.append("Professional journalism uses standard capitalization")
        
        if len(reasons) == 1:
            reasons.append("• Pattern analysis suggests characteristics typical of misinformation")
        
        verification_steps = [
            "**How to Verify:**",
            "1. Check the original source - Is it from a reputable news organization?",
            "2. Look for the author's credentials and expertise",
            "3. Search for the same story on established news sites (Reuters, AP, BBC)",
            "4. Check fact-checking websites (Snopes, FactCheck.org, PolitiFact)",
            "5. Examine the publication date - Is this old news being recycled?",
            "6. Look for supporting evidence, citations, or expert quotes"
        ]
        
    else:  # REAL NEWS
        reasons.append("**Classification: Likely Legitimate News**")
        
        if sensational_score == 0:
            reasons.append("• Uses neutral, objective language without sensationalism")
        
        if emotional_score == 0:
            reasons.append("• Maintains professional tone without emotional manipulation")
        
        if exclamation_count <= 1:
            reasons.append("• Appropriate punctuation usage consistent with professional journalism")
        
        if uppercase_ratio < 0.1:
            reasons.append("• Standard capitalization typical of credible news sources")
        
        if all_caps_words == 0:
            reasons.append("• No excessive emphasis or attention-grabbing techniques")
        
        if len(reasons) == 1:
            reasons.append("• Pattern matches characteristics of legitimate journalism")
        
        verification_steps = [
            "**Still Practice Media Literacy:**",
            "1. Verify the source is a known, reputable news organization",
            "2. Check if other credible sources are reporting the same information",
            "3. Look for clear attribution and sources within the article",
            "4. Be aware of your own biases when reading news",
            "5. Consider the difference between news reporting and opinion pieces",
            "6. Check the 'About Us' page of the news site"
        ]
    
    # Add verification results to explanation
    if verification_results is not None and isinstance(verification_results, dict):
        scholar_sources = verification_results.get('scholar_sources', [])
        if scholar_sources and len(scholar_sources) > 0:
            reasons.append("\n**Academic Verification:**")
            reasons.append(f"• Found {len(scholar_sources)} related scholarly sources")
            for i, source in enumerate(scholar_sources[:2]):
                title = source.get('title', 'Unknown')
                year = source.get('year', 'Unknown')
                citations = source.get('citations', 0)
                reasons.append(f"  - {title} ({year}) - {citations} citations")
        
        source_analysis = verification_results.get('source_analysis', {})
        if isinstance(source_analysis, dict):
            has_source = source_analysis.get('has_reputable_source', False)
            if has_source:
                reasons.append("\n**Source Analysis:**")
                sources = source_analysis.get('sources_found', [])
                if sources and len(sources) > 0:
                    reasons.append(f"• Mentions reputable sources: {', '.join(sources[:3])}")
        
        recommendations = verification_results.get('recommendations', [])
        if recommendations and len(recommendations) > 0:
            verification_steps.append("\n**Verification Findings:**")
            for rec in recommendations:
                verification_steps.append(f"• {rec}")
    
    awareness_tips = [
        "**General Awareness Tips:**",
        "• Fake news often appeals to emotions rather than facts",
        "• Verify before sharing - misinformation spreads through social media",
        "• Check multiple sources before forming opinions",
        "• Be skeptical of headlines that seem too shocking to be true",
        "• Look for transparency: credible sources cite their information",
        "• Consider the motivation: Why was this story published?",
        "• Use browser extensions like NewsGuard for source reliability ratings"
    ]
    
    return {
        "reasons": reasons,
        "verification_steps": verification_steps,
        "awareness_tips": awareness_tips,
        "tips": tips if tips else ["Continue practicing critical thinking when consuming news"],
        "adjusted_confidence": float(adjusted_confidence)
    }


def detect_fake_news(text, enable_verification=True):
    """
    Main detection function with optional fact verification
    
    Args:
        text (str): News article or headline to analyze
        enable_verification (bool): Whether to perform external verification
        
    Returns:
        dict: Detection result with explanation and verification
    """
    # Clean text
    cleaned_text = clean_text(text)
    
    # TF-IDF features
    text_vec = fake_vectorizer.transform([cleaned_text])
    
    # Engineered features
    eng_features = extract_features(text)
    
    # Combine features
    combined_features = hstack([text_vec, eng_features])
    
    # Predict
    prediction = int(fake_model.predict(combined_features)[0])
    confidence_array = fake_model.predict_proba(combined_features)[0]
    
    # Convert confidence to float immediately
    base_confidence = float(confidence_array[1] if prediction == 1 else confidence_array[0])
    
    # Perform fact verification if enabled
    verification_results = None
    if enable_verification and len(text.split()) > 5:
        try:
            from app.services.fact_verification_service import enhanced_fact_check
            verification_results = enhanced_fact_check(text)
        except ImportError:
            print("Verification service not available")
            verification_results = None
        except Exception as e:
            print(f"Verification error: {e}")
            verification_results = None
    
    # Generate explanation
    explanation = generate_explanation(text, prediction, base_confidence, eng_features, verification_results)
    
    # Get final confidence
    final_confidence = float(explanation.get('adjusted_confidence', base_confidence))
    
    # Build result
    result = {
        "result": "fake" if prediction == 1 else "real",
        "confidence": final_confidence,
        "style_based_confidence": base_confidence,
        "analysis": {
            "original_text": text,
            "word_count": len(text.split()),
            "character_count": len(text)
        },
        "explanation": explanation["reasons"],
        "how_to_verify": explanation["verification_steps"],
        "awareness_tips": explanation["awareness_tips"],
        "immediate_tips": explanation["tips"]
    }
    
    # Add verification details if available
    if verification_results is not None and isinstance(verification_results, dict):
        scholar_sources = verification_results.get('scholar_sources', [])
        source_analysis = verification_results.get('source_analysis', {})
        
        result["verification"] = {
            "performed": True,
            "summary": verification_results.get('verification_summary', ''),
            "claims_extracted": verification_results.get('claims_extracted', []),
            "scholar_sources_count": len(scholar_sources) if scholar_sources else 0,
            "scholar_sources": scholar_sources if scholar_sources else [],
            "reputable_sources_mentioned": source_analysis.get('sources_found', []) if isinstance(source_analysis, dict) else []
        }
    else:
        result["verification"] = {
            "performed": False,
            "reason": "Text too short or verification disabled"
        }
    
    return result