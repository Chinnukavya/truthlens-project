import joblib
import re
import os

# Get the base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load models with correct path
spam_model = joblib.load(os.path.join(BASE_DIR, "models", "spam_model.pkl"))
spam_vectorizer = joblib.load(os.path.join(BASE_DIR, "models", "spam_vectorizer.pkl"))

def clean_text(text):
    """Clean and preprocess text"""
    text = str(text)
    text = text.lower()
    text = re.sub(r"http\S+", "", text)  # Remove URLs
    text = re.sub(r"[^a-zA-Z\s]", "", text)  # Remove special characters
    text = re.sub(r'\s+', ' ', text)  # Remove extra whitespace
    return text.strip()


def analyze_spam_indicators(text):
    """Analyze text for spam indicators and return explanations"""
    
    indicators = []
    tips = []
    
    text_lower = text.lower()
    
    # Check for common spam patterns
    spam_keywords = ['free', 'win', 'winner', 'cash', 'prize', 'congratulations', 
                     'claim', 'urgent', 'act now', 'limited time', 'offer',
                     'click here', 'subscribe', 'buy now', 'discount']
    
    found_keywords = [word for word in spam_keywords if word in text_lower]
    if found_keywords:
        indicators.append(f"• Contains spam keywords: {', '.join(found_keywords[:5])}")
        tips.append("Legitimate messages rarely use excessive promotional language")
    
    # Check for excessive punctuation
    exclamation_count = text.count('!')
    if exclamation_count > 2:
        indicators.append(f"• Excessive exclamation marks ({exclamation_count})")
        tips.append("Multiple exclamation marks are a common spam tactic to create urgency")
    
    # Check for all caps
    caps_words = [word for word in text.split() if word.isupper() and len(word) > 1]
    if len(caps_words) > 2:
        indicators.append(f"• Multiple words in ALL CAPS ({len(caps_words)} words)")
        tips.append("Spammers use CAPS to grab attention")
    
    # Check for urgency language
    urgency_phrases = ['urgent', 'immediately', 'act now', 'hurry', 'limited time', 
                       'expires', 'today only', 'don\'t miss']
    found_urgency = [phrase for phrase in urgency_phrases if phrase in text_lower]
    if found_urgency:
        indicators.append(f"• Uses urgency tactics: {', '.join(found_urgency[:3])}")
        tips.append("Creating false urgency is a classic spam technique")
    
    # Check for money mentions
    money_terms = ['$', 'money', 'cash', 'dollars', 'free', 'prize', 'win', 'won']
    if any(term in text_lower for term in money_terms):
        indicators.append("• References money, prizes, or financial incentives")
        tips.append("Be suspicious of unsolicited messages offering money or prizes")
    
    # Check for suspicious links/actions
    action_words = ['click', 'subscribe', 'download', 'install', 'verify', 'confirm']
    found_actions = [word for word in action_words if word in text_lower]
    if found_actions:
        indicators.append(f"• Requests action: {', '.join(found_actions)}")
        tips.append("Don't click links or download files from unknown sources")
    
    return indicators, tips


def generate_spam_explanation(text, prediction, confidence):
    """Generate detailed explanation for spam detection"""
    
    indicators, immediate_tips = analyze_spam_indicators(text)
    
    if prediction == 1:  # SPAM
        reasons = ["**Classification: Likely Spam**"]
        
        if indicators:
            reasons.extend(indicators)
        else:
            reasons.append("• Pattern matches known spam characteristics")
        
        how_to_avoid = [
            "**How to Identify Spam:**",
            "1. Be skeptical of unsolicited messages offering prizes or money",
            "2. Don't click on links from unknown senders",
            "3. Check the sender's email address or phone number carefully",
            "4. Look for poor grammar, spelling errors, or generic greetings",
            "5. Legitimate companies won't ask for sensitive info via text/email",
            "6. If it sounds too good to be true, it probably is"
        ]
        
        protection_tips = [
            "**How to Protect Yourself:**",
            "• Never share personal information (passwords, SSN, bank details) via text/email",
            "• Don't call phone numbers provided in suspicious messages",
            "• Block the sender and report as spam",
            "• Enable spam filters on your email and messaging apps",
            "• Use two-factor authentication on important accounts",
            "• Keep your software and antivirus updated",
            "• Verify requests by contacting the company directly through official channels"
        ]
        
    else:  # NOT SPAM
        reasons = ["**Classification: Likely Legitimate**"]
        
        # Positive indicators
        legitimate_signs = []
        
        text_lower = text.lower()
        
        if not any(word in text_lower for word in ['free', 'win', 'cash', 'prize']):
            legitimate_signs.append("• No promotional spam keywords detected")
        
        if text.count('!') <= 1:
            legitimate_signs.append("• Appropriate punctuation usage")
        
        if sum(1 for word in text.split() if word.isupper() and len(word) > 1) <= 1:
            legitimate_signs.append("• Normal capitalization pattern")
        
        if legitimate_signs:
            reasons.extend(legitimate_signs)
        else:
            reasons.append("• Pattern consistent with legitimate messages")
        
        how_to_avoid = [
            "**Still Be Cautious:**",
            "1. Even legitimate-looking messages can be phishing attempts",
            "2. Verify sender identity if the message requests action",
            "3. Don't click links if you're unsure about the sender",
            "4. Look for signs of spoofing (slight misspellings in domain names)",
            "5. When in doubt, contact the company/person through official channels"
        ]
        
        protection_tips = [
            "**General Security Tips:**",
            "• Use strong, unique passwords for each account",
            "• Enable two-factor authentication wherever possible",
            "• Keep your contact list updated to identify known senders",
            "• Regularly review and update privacy settings",
            "• Be cautious about sharing your contact information online",
            "• Trust your instincts - if something feels off, investigate further"
        ]
    
    awareness = [
        "**Spam Awareness:**",
        "• Spam evolves constantly - stay informed about new tactics",
        "• Common spam types: phishing, scams, malware distribution, unwanted marketing",
        "• Report spam to help improve filters for everyone",
        "• Educate family members, especially elderly, about spam risks",
        "• Never respond to spam - it confirms your contact is active"
    ]
    
    return {
        "reasons": reasons,
        "how_to_avoid": how_to_avoid,
        "protection_tips": protection_tips,
        "awareness": awareness,
        "immediate_tips": immediate_tips if immediate_tips else ["Message appears safe, but always verify sender before taking action"]
    }


def detect_spam(text):
    """
    Main spam detection function with detailed explanation
    
    Args:
        text (str): Message text to analyze
        
    Returns:
        dict: Detection result with explanation
    """
    # Clean text
    cleaned_text = clean_text(text)
    
    # Vectorize
    text_vec = spam_vectorizer.transform([cleaned_text])
    
    # Predict
    prediction = spam_model.predict(text_vec)[0]
    confidence = spam_model.predict_proba(text_vec)[0]
    
    # Generate explanation
    explanation = generate_spam_explanation(text, prediction, confidence)
    
    # Build result
    result = {
        "result": "spam" if prediction == 1 else "not spam",
        "confidence": float(confidence[1] if prediction == 1 else confidence[0]),
        "analysis": {
            "original_text": text,
            "word_count": len(text.split()),
            "character_count": len(text)
        },
        "explanation": explanation["reasons"],
        "how_to_identify": explanation["how_to_avoid"],
        "protection_tips": explanation["protection_tips"],
        "awareness_info": explanation["awareness"],
        "immediate_tips": explanation["immediate_tips"]
    }
    
    return result