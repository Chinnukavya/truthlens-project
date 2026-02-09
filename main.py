from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.fake_news_service import detect_fake_news
from app.services.spam_service import detect_spam

# ======== DATABASE INTEGRATION ========
try:
    from app.models.database import get_db
    DATABASE_ENABLED = True
except ImportError:
    DATABASE_ENABLED = False
    print("⚠️  Database not available. Running without database.")
# ======================================

app = Flask(__name__)
CORS(app)


@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "message": "TruthLens API Server", 
        "version": "2.2",
        "endpoints": [
            "GET /",
            "GET /api/health",
            "POST /api/detect/fake-news",
            "POST /api/detect/spam",
            "POST /api/analyze-with-report (supports AI)",
            "POST /api/download-report (PDF download)"
        ]
    }), 200


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route('/api/detect/fake-news', methods=['POST'])
def check_fake_news():
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "No text provided"}), 400
        
        text = data.get('text', '').strip()
        if not text:
            return jsonify({"error": "Empty text"}), 400
        if len(text) < 10:
            return jsonify({"error": "Text too short (minimum 10 characters)"}), 400
        
        enable_verification = data.get('enable_verification', False)
        result = detect_fake_news(text, enable_verification=enable_verification)
        
        # ======== DATABASE LOGGING ========
        if DATABASE_ENABLED:
            try:
                db = get_db()
                user_id = request.headers.get('X-User-ID', 'anonymous')
                store_preview = data.get('store_preview', False)
                
                db.add_search(
                    text=text,
                    detection_result=result,
                    metadata={
                        'text_length': len(text),
                        'word_count': len(text.split()),
                        'verification_enabled': enable_verification,
                        'ai_enabled': False
                    },
                    user_id=user_id,
                    store_preview=store_preview
                )
            except Exception as db_error:
                print(f"Database error: {db_error}")
        # ==================================
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/detect/spam', methods=['POST'])
def check_spam():
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "No text provided"}), 400
        
        text = data.get('text', '').strip()
        if not text:
            return jsonify({"error": "Empty text"}), 400
        
        result = detect_spam(text)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/analyze-with-report', methods=['POST'])
def analyze_with_report():
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "No text provided"}), 400
        
        text = data.get('text', '').strip()
        if not text:
            return jsonify({"error": "Empty text"}), 400
        if len(text) < 10:
            return jsonify({"error": "Text too short (minimum 10 characters)"}), 400
        
        # Step 1: Run ML detection
        enable_verification = data.get('enable_verification', False)
        detection_result = detect_fake_news(text, enable_verification=enable_verification)
        
        # Step 2: Check if user wants AI report
        use_ai = data.get('use_ai_report', True)
        
        if use_ai:
            try:
                from app.services.groq_service import generate_ai_report, generate_fallback_report
                ai_report = generate_ai_report(text, detection_result)
                
                if not ai_report.get("success"):
                    ai_report = {
                        "success": False,
                        "report": generate_fallback_report(detection_result),
                        "model": "Basic (AI Failed)",
                        "error": ai_report.get('error', 'Unknown error')
                    }
            except Exception as e:
                ai_report = {
                    "success": False,
                    "error": str(e),
                    "report": generate_basic_report(detection_result),
                    "model": "Basic (Error)"
                }
        else:
            ai_report = {
                "success": True,
                "report": generate_basic_report(detection_result),
                "model": "Basic (No AI)"
            }
        
        metadata = {
            "text_length": len(text),
            "word_count": len(text.split()),
            "ai_enabled": use_ai
        }
        
        final_result = {
            "ml_analysis": detection_result,
            "ai_report": ai_report,
            "metadata": metadata
        }
        
        # ======== DATABASE LOGGING ========
        if DATABASE_ENABLED:
            try:
                db = get_db()
                user_id = request.headers.get('X-User-ID', 'anonymous')
                store_preview = data.get('store_preview', False)
                
                metadata_with_verification = metadata.copy()
                metadata_with_verification['verification_enabled'] = enable_verification
                
                db.add_search(
                    text=text,
                    detection_result=detection_result,
                    metadata=metadata_with_verification,
                    user_id=user_id,
                    store_preview=store_preview
                )
            except Exception as db_error:
                print(f"Database error: {db_error}")
        # ==================================
        
        return jsonify(final_result), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/download-report', methods=['POST'])
def download_report():
    """Generate and download PDF report"""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "No text provided"}), 400
        
        text = data.get('text', '').strip()
        if not text:
            return jsonify({"error": "Empty text"}), 400
        if len(text) < 10:
            return jsonify({"error": "Text too short"}), 400
        
        # Run analysis
        enable_verification = data.get('enable_verification', False)
        detection_result = detect_fake_news(text, enable_verification=enable_verification)
        
        use_ai = data.get('use_ai_report', True)
        
        if use_ai:
            try:
                from app.services.groq_service import generate_ai_report, generate_fallback_report
                ai_report = generate_ai_report(text, detection_result)
                
                if not ai_report.get("success"):
                    ai_report = {
                        "success": False,
                        "report": generate_fallback_report(detection_result),
                        "model": "Basic (AI Failed)"
                    }
            except Exception as e:
                ai_report = {
                    "success": False,
                    "report": generate_basic_report(detection_result),
                    "model": "Basic (Error)"
                }
        else:
            ai_report = {
                "success": True,
                "report": generate_basic_report(detection_result),
                "model": "Basic (No AI)"
            }
        
        metadata = {
            "text_length": len(text),
            "word_count": len(text.split()),
            "ai_enabled": use_ai
        }
        
        # Generate PDF
        from app.services.pdf_generator import generate_pdf_report
        pdf_buffer = generate_pdf_report(text, detection_result, ai_report, metadata)
        
        # ======== DATABASE LOGGING ========
        if DATABASE_ENABLED:
            try:
                db = get_db()
                user_id = request.headers.get('X-User-ID', 'anonymous')
                store_preview = data.get('store_preview', False)
                
                metadata_with_verification = metadata.copy()
                metadata_with_verification['verification_enabled'] = enable_verification
                
                db.add_search(
                    text=text,
                    detection_result=detection_result,
                    metadata=metadata_with_verification,
                    user_id=user_id,
                    store_preview=store_preview
                )
            except Exception as db_error:
                print(f"Database error: {db_error}")
        # ==================================
        
        # Send file
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='truthlens_report.pdf'
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ======== DATABASE ENDPOINTS ========
@app.route('/api/history', methods=['GET'])
def get_history():
    """Get user's search history"""
    if not DATABASE_ENABLED:
        return jsonify({"error": "Database not enabled"}), 503
    
    try:
        user_id = request.headers.get('X-User-ID', 'anonymous')
        limit = request.args.get('limit', 10, type=int)
        
        db = get_db()
        history = db.get_user_history(user_id, limit=limit)
        
        return jsonify({
            "success": True,
            "history": history,
            "count": len(history)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get anonymous statistics"""
    if not DATABASE_ENABLED:
        return jsonify({"error": "Database not enabled"}), 503
    
    try:
        db = get_db()
        stats = db.get_statistics()
        
        return jsonify({
            "success": True,
            "statistics": stats
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/privacy/delete-data', methods=['DELETE'])
def delete_user_data():
    """Delete all user data (GDPR compliance)"""
    if not DATABASE_ENABLED:
        return jsonify({"error": "Database not enabled"}), 503
    
    try:
        user_id = request.headers.get('X-User-ID', 'anonymous')
        
        if user_id == 'anonymous':
            return jsonify({"error": "Cannot delete anonymous data"}), 400
        
        db = get_db()
        db.delete_user_data(user_id)
        
        return jsonify({
            "success": True,
            "message": "All your data has been deleted"
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/privacy/delete-search/<int:search_id>', methods=['DELETE'])
def delete_single_search(search_id):
    """Delete a specific search by ID"""
    if not DATABASE_ENABLED:
        return jsonify({
            "success": False,
            "error": "Database not available"
        }), 503
    
    try:
        db = get_db()
        deleted = db.delete_search_by_id(search_id)
        
        if deleted:
            return jsonify({
                "success": True,
                "message": f"Search #{search_id} deleted successfully"
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": f"Search #{search_id} not found"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
# ====================================


def generate_basic_report(detection_result):
    """Basic report without AI"""
    result_type = detection_result.get('result', 'unknown')
    confidence = detection_result.get('confidence', 0)
    explanation = detection_result.get('explanation', [])
    tips = detection_result.get('immediate_tips', [])
    verify_steps = detection_result.get('how_to_verify', [])
    
    report = f"""ANALYSIS REPORT
================

CLASSIFICATION: {result_type.upper()}
Confidence: {confidence * 100:.1f}%

KEY FINDINGS:
{chr(10).join('- ' + str(item) for item in explanation)}

IMMEDIATE TIPS:
{chr(10).join('- ' + str(item) for item in tips)}

HOW TO VERIFY:
{chr(10).join('- ' + str(item) for item in verify_steps)}

RISK LEVEL: {'HIGH - Do not share' if result_type == 'fake' else 'LOW - Appears legitimate'}

RECOMMENDATION: {'This content shows signs of misinformation. Verify before sharing.' if result_type == 'fake' else 'This content appears credible, but always verify important claims.'}
"""
    return report


if __name__ == '__main__':
    print("=" * 70)
    print("🚀 TruthLens API Server v2.2 (with AI + PDF Download + Database)")
    print("=" * 70)
    print("Server starting on http://localhost:5000")
    print("\nAvailable Endpoints:")
    print("  - GET  /")
    print("  - GET  /api/health")
    print("  - POST /api/detect/fake-news")
    print("  - POST /api/detect/spam")
    print("  - POST /api/analyze-with-report  ⭐ (AI-Powered)")
    print("  - POST /api/download-report  📄 (PDF Download)")
    if DATABASE_ENABLED:
        print("\n🔒 Privacy-Protected Database:")
        print("  - GET    /api/history")
        print("  - GET    /api/statistics")
        print("  - DELETE /api/privacy/delete-data")
        print("  - DELETE /api/privacy/delete-search/<id>")
    print("=" * 70)
    print("\nPress CTRL+C to stop the server\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)