import requests
from scholarly import scholarly
import re
from datetime import datetime
import time


def extract_key_claims(text):
    """
    Extract potential factual claims from text
    Returns: List of searchable claims
    """
    # Remove common fake news phrases
    text = re.sub(r'(SHOCKING|BREAKING|URGENT|YOU WON\'T BELIEVE)', '', text, flags=re.IGNORECASE)
    
    # Extract sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
    
    # Extract potential claims
    claims = []
    
    for sentence in sentences:
        if re.search(r'\d{4}', sentence):  # Contains year
            claims.append(sentence)
        elif re.search(r'\d+%', sentence):  # Contains percentage
            claims.append(sentence)
        elif re.search(r'study|research|scientist|according to', sentence, re.IGNORECASE):
            claims.append(sentence)
    
    return claims[:3]


def search_google_scholar(claim, max_results=3):
    """
    Search Google Scholar for academic sources
    Returns: List of relevant papers/sources
    """
    try:
        search_query = claim[:200]
        search_results = scholarly.search_pubs(search_query)
        
        sources = []
        count = 0
        
        for result in search_results:
            if count >= max_results:
                break
                
            try:
                source = {
                    'title': result.get('bib', {}).get('title', 'Unknown'),
                    'author': result.get('bib', {}).get('author', 'Unknown'),
                    'year': result.get('bib', {}).get('pub_year', 'Unknown'),
                    'venue': result.get('bib', {}).get('venue', 'Unknown'),
                    'citations': result.get('num_citations', 0),
                    'url': result.get('pub_url', ''),
                    'relevance': 'high' if count == 0 else 'medium'
                }
                sources.append(source)
                count += 1
                
            except Exception as e:
                continue
            
            time.sleep(1)
        
        return sources
        
    except Exception as e:
        print(f"Scholar search error: {e}")
        return []


def verify_news_source(text):
    """
    Check if text mentions reputable news sources
    """
    reputable_sources = [
        'reuters', 'associated press', 'ap news', 'bbc', 'nbc', 'cbs', 'abc news',
        'the guardian', 'new york times', 'washington post', 'wall street journal',
        'npr', 'pbs', 'cnn', 'bloomberg', 'financial times', 'the economist',
        'nature', 'science', 'plos', 'lancet', 'nejm', 'harvard', 'mit', 'stanford'
    ]
    
    text_lower = text.lower()
    found_sources = [source for source in reputable_sources if source in text_lower]
    
    return {
        'has_reputable_source': len(found_sources) > 0,
        'sources_found': found_sources,
        'credibility_boost': len(found_sources) > 0
    }


def enhanced_fact_check(text):
    """
    Main enhanced fact-checking function
    Combines multiple verification methods
    """
    results = {
        'verification_performed': True,
        'claims_extracted': [],
        'scholar_sources': [],
        'fact_checks': [],
        'source_analysis': {},
        'verification_summary': '',
        'confidence_adjustment': 0,
        'recommendations': []
    }
    
    # Extract claims
    claims = extract_key_claims(text)
    results['claims_extracted'] = claims
    
    if not claims:
        results['verification_summary'] = "No specific factual claims detected to verify"
        return results
    
    # Search Google Scholar for first claim
    if len(claims) > 0:
        scholar_results = search_google_scholar(claims[0])
        results['scholar_sources'] = scholar_results
        
        if scholar_results:
            results['confidence_adjustment'] += 10
            results['recommendations'].append(
                f"Found {len(scholar_results)} academic sources related to this topic"
            )
        else:
            results['recommendations'].append(
                "No academic sources found - claim may be unverified or too recent"
            )
    
    # Check for reputable sources mentioned
    source_check = verify_news_source(text)
    results['source_analysis'] = source_check
    
    if source_check['has_reputable_source']:
        results['confidence_adjustment'] += 5
        results['recommendations'].append(
            f"Mentions reputable sources: {', '.join(source_check['sources_found'])}"
        )
    
    # Generate summary
    if results['scholar_sources']:
        results['verification_summary'] = f"Academic verification found {len(results['scholar_sources'])} related scholarly sources"
    elif source_check['has_reputable_source']:
        results['verification_summary'] = "Content mentions reputable news/academic sources"
    else:
        results['verification_summary'] = "Limited external verification available"
    
    return results