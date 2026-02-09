// ============================================================
// API Configuration
// ============================================================
const API_URL = 'http://localhost:5000/api';

console.log('🚀 TruthLens Frontend v2.2 Starting...');

// ============================================================
// Main Application Logic
// ============================================================
window.addEventListener('load', function() {
    console.log('✅ Page Loaded');

    // Get DOM elements
    const textInput = document.getElementById('textInput');
    const charCount = document.getElementById('charCount');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const aiReportCheckbox = document.getElementById('aiReport');
    const sampleBtn = document.getElementById('sampleBtn');
    const clearBtn = document.getElementById('clearBtn');

    // ============================================
    // Character Counter
    // ============================================
    textInput.addEventListener('input', function() {
        charCount.textContent = this.value.length;
        charCount.style.color = this.value.length < 10 || this.value.length > 5000 ? '#ef4444' : '#10b981';
    });

    // ============================================
    // Sample Button
    // ============================================
    sampleBtn.addEventListener('click', function() {
        const sample = "BREAKING NEWS: Scientists have discovered a miracle cure that reverses aging! Click here to learn more about this revolutionary treatment that doctors don't want you to know about!";
        textInput.value = sample;
        charCount.textContent = sample.length;
        charCount.style.color = '#10b981';
    });

    // ============================================
    // Clear Button
    // ============================================
    clearBtn.addEventListener('click', function() {
        textInput.value = '';
        charCount.textContent = '0';
        document.getElementById('resultsSection').classList.add('hidden');
        document.getElementById('errorMessage').classList.add('hidden');
    });

    // ============================================
    // Tab Switching
    // ============================================
    document.querySelectorAll('.tab-btn').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const tabName = this.getAttribute('data-tab');
            
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            document.getElementById(tabName + '-tab').classList.add('active');
        });
    });

    // ============================================
    // Detection Tab Switching
    // ============================================
    document.querySelectorAll('.detection-tab-btn').forEach(function(tab) {
        tab.addEventListener('click', function() {
            const type = this.getAttribute('data-type');
            
            document.querySelectorAll('.detection-tab-btn').forEach(t => t.classList.remove('active'));
            this.classList.add('active');
            
            if (type === 'fake-news') {
                document.getElementById('fake-news-card').classList.add('active');
                document.getElementById('spam-card').classList.remove('active');
            } else {
                document.getElementById('fake-news-card').classList.remove('active');
                document.getElementById('spam-card').classList.add('active');
            }
        });
    });

    // ============================================
    // ANALYZE BUTTON - MAIN FUNCTION
    // ============================================
    analyzeBtn.addEventListener('click', async function() {
        const text = textInput.value.trim();
        const useAIReport = aiReportCheckbox.checked;
        
        console.log('🔍 Analysis Started');
        console.log('   Text length:', text.length);
        console.log('   AI Report:', useAIReport);
        
        // Validation
        if (text.length < 10) {
            showError('Please enter at least 10 characters');
            return;
        }
        
        if (text.length > 5000) {
            showError('Text exceeds 5000 characters');
            return;
        }
        
        // Show loading
        document.getElementById('loadingSpinner').classList.remove('hidden');
        document.getElementById('resultsSection').classList.add('hidden');
        document.getElementById('errorMessage').classList.add('hidden');
        analyzeBtn.disabled = true;
        
        try {
            if (useAIReport) {
                // Call AI-powered endpoint
                console.log('📊 Calling /api/analyze-with-report...');
                
                const response = await fetch(`${API_URL}/analyze-with-report`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        text: text,
                        use_ai_report: true,
                        enable_verification: false
                    })
                });
                
                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.error || `HTTP ${response.status}`);
                }
                
                const result = await response.json();
                console.log('✅ Backend Response:', result);
                
                // Store text for PDF download
                window.currentAnalysisText = text;
                
                // Display results with AI report
                displayResultsWithAI(result);
                
            } else {
                // Call basic detection
                console.log('📊 Calling /api/detect/fake-news...');
                
                const response = await fetch(`${API_URL}/detect/fake-news`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        text: text,
                        enable_verification: false
                    })
                });
                
                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.error || `HTTP ${response.status}`);
                }
                
                const result = await response.json();
                console.log('✅ Backend Response:', result);
                
                window.currentAnalysisText = null;
                
                // Display basic results
                displayBasicResults(result);
            }
            
        } catch (error) {
            console.error('❌ Error:', error);
            showError(`Cannot connect to backend! Error: ${error.message}`);
        } finally {
            document.getElementById('loadingSpinner').classList.add('hidden');
            analyzeBtn.disabled = false;
        }
    });

    // ============================================
    // DISPLAY RESULTS WITH AI REPORT
    // ============================================
    function displayResultsWithAI(data) {
        console.log('📊 Displaying AI-powered results');
        
        const mlAnalysis = data.ml_analysis;
        const aiReport = data.ai_report;
        const metadata = data.metadata;
        
        // Show results section
        document.getElementById('resultsSection').classList.remove('hidden');
        
        // Classification
        const result = mlAnalysis.result || mlAnalysis.prediction;
        const isReal = result.toLowerCase() === 'real';
        const confidence = Math.round((mlAnalysis.confidence || 0) * 100);
        
        // Update badge
        const badge = document.getElementById('classificationBadge');
        badge.className = `classification-badge ${isReal ? 'real' : 'fake'}`;
        badge.innerHTML = `
            <h3>
                <i class="fas fa-${isReal ? 'check-circle' : 'times-circle'}"></i>
                <span>${isReal ? 'LIKELY REAL NEWS' : 'LIKELY FAKE NEWS'}</span>
            </h3>
            <p>${isReal ? 'This content appears credible' : 'This content shows signs of misinformation'}</p>
        `;
        
        // Update confidence
        document.getElementById('confidenceValue').textContent = confidence + '%';
        document.getElementById('confidenceProgress').style.width = confidence + '%';
        
        // Update Overview Tab
        const explanation = mlAnalysis.explanation || [];
        let overviewHTML = '<h4><i class="fas fa-lightbulb"></i> Key Findings</h4><ul>';
        explanation.forEach(item => {
            overviewHTML += `<li>${item}</li>`;
        });
        overviewHTML += '</ul>';
        
        const tips = mlAnalysis.immediate_tips || [];
        if (tips.length > 0) {
            overviewHTML += '<h4 style="margin-top: 20px;"><i class="fas fa-exclamation-circle"></i> Immediate Tips</h4><ul>';
            tips.forEach(tip => {
                overviewHTML += `<li>${tip}</li>`;
            });
            overviewHTML += '</ul>';
        }
        
        const verifySteps = mlAnalysis.how_to_verify || [];
        if (verifySteps.length > 0) {
            overviewHTML += '<h4 style="margin-top: 20px;"><i class="fas fa-list-check"></i> How to Verify</h4><ul>';
            verifySteps.forEach(step => {
                overviewHTML += `<li>${step}</li>`;
            });
            overviewHTML += '</ul>';
        }
        
        document.getElementById('keyFindings').innerHTML = overviewHTML;
        
        // Update AI Analysis Tab
        if (aiReport && aiReport.report) {
            console.log('📄 Displaying AI Report');
            
            document.getElementById('aiReportContent').innerHTML = `
                <div class="ai-analysis-text">
                    <div style="background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%); color: white; padding: 20px; border-radius: 10px; margin-bottom: 25px;">
                        <h4 style="color: white; margin: 0; font-size: 1.4rem;">
                            <i class="fas fa-robot"></i> AI-Generated Analysis Report
                        </h4>
                        <p style="margin: 10px 0 0 0; opacity: 0.9;">Model: ${aiReport.model || 'AI Analysis'}</p>
                    </div>
                    
                    <div style="white-space: pre-wrap; line-height: 1.8; font-size: 1rem; color: #333;">
${aiReport.report}
                    </div>
                    
                    <div style="text-align: center; margin-top: 35px; padding-top: 25px; border-top: 2px solid #e2e8f0;">
                        <button class="btn download-pdf-btn" onclick="downloadPDF()">
                            <i class="fas fa-download"></i> Download PDF Report
                        </button>
                        <p style="margin-top: 15px; color: #666; font-size: 0.9rem;">
                            <i class="fas fa-info-circle"></i> Includes ML analysis + AI insights
                        </p>
                    </div>
                </div>
            `;
        } else {
            document.getElementById('aiReportContent').innerHTML = `
                <div style="text-align: center; padding: 3rem; color: #666;">
                    <i class="fas fa-exclamation-circle" style="font-size: 3rem; color: #f59e0b; margin-bottom: 1rem; display: block;"></i>
                    <p><strong>AI Report Generation Failed</strong></p>
                    <p>Using basic report instead. ${aiReport?.error || ''}</p>
                </div>
            `;
        }
        
        // Update Details Tab
        document.getElementById('detailsContent').innerHTML = `
            <div class="detail-card">
                <h4><i class="fas fa-tag"></i> Classification</h4>
                <p>${result}</p>
            </div>
            <div class="detail-card">
                <h4><i class="fas fa-percent"></i> Confidence</h4>
                <p>${confidence}%</p>
            </div>
            <div class="detail-card">
                <h4><i class="fas fa-file-lines"></i> Text Length</h4>
                <p>${metadata.text_length} chars</p>
            </div>
            <div class="detail-card">
                <h4><i class="fas fa-language"></i> Word Count</h4>
                <p>${metadata.word_count} words</p>
            </div>
        `;
        
        // Scroll to results
        document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    // ============================================
    // DISPLAY BASIC RESULTS
    // ============================================
    function displayBasicResults(data) {
        console.log('📊 Displaying basic results');
        
        // Show results section
        document.getElementById('resultsSection').classList.remove('hidden');
        
        const result = data.result || data.prediction;
        const isReal = result.toLowerCase() === 'real';
        const confidence = Math.round((data.confidence || 0) * 100);
        
        // Update badge
        const badge = document.getElementById('classificationBadge');
        badge.className = `classification-badge ${isReal ? 'real' : 'fake'}`;
        badge.innerHTML = `
            <h3>
                <i class="fas fa-${isReal ? 'check-circle' : 'times-circle'}"></i>
                <span>${isReal ? 'LIKELY REAL NEWS' : 'LIKELY FAKE NEWS'}</span>
            </h3>
            <p>${isReal ? 'This content appears credible' : 'This content shows signs of misinformation'}</p>
        `;
        
        // Update confidence
        document.getElementById('confidenceValue').textContent = confidence + '%';
        document.getElementById('confidenceProgress').style.width = confidence + '%';
        
        // Update Overview
        const explanation = data.explanation || [];
        let overviewHTML = '<h4><i class="fas fa-lightbulb"></i> Key Findings</h4><ul>';
        explanation.forEach(item => {
            overviewHTML += `<li>${item}</li>`;
        });
        overviewHTML += '</ul>';
        
        document.getElementById('keyFindings').innerHTML = overviewHTML;
        
        // Update AI tab - show message
        document.getElementById('aiReportContent').innerHTML = `
            <div style="text-align: center; padding: 3rem; color: #666;">
                <i class="fas fa-info-circle" style="font-size: 3rem; margin-bottom: 1rem; display: block;"></i>
                <p><strong>AI Report Not Generated</strong></p>
                <p>Check "AI-Generated Report" checkbox to get detailed analysis and PDF download.</p>
            </div>
        `;
        
        // Update Details
        document.getElementById('detailsContent').innerHTML = `
            <div class="detail-card">
                <h4><i class="fas fa-tag"></i> Classification</h4>
                <p>${result}</p>
            </div>
            <div class="detail-card">
                <h4><i class="fas fa-percent"></i> Confidence</h4>
                <p>${confidence}%</p>
            </div>
            <div class="detail-card">
                <h4><i class="fas fa-file-lines"></i> Text Length</h4>
                <p>${textInput.value.length} chars</p>
            </div>
        `;
        
        document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    // ============================================
    // SPAM DETECTION
    // ============================================
    const spamTextInput = document.getElementById('spamTextInput');
    const spamCharCount = document.getElementById('spamCharCount');
    
    spamTextInput.addEventListener('input', function() {
        spamCharCount.textContent = this.value.length;
        spamCharCount.style.color = this.value.length < 10 ? '#ef4444' : '#10b981';
    });
    
    document.getElementById('analyzeSpamBtn').addEventListener('click', async function() {
        const text = spamTextInput.value.trim();
        
        if (text.length < 10) {
            showSpamError('Please enter at least 10 characters');
            return;
        }
        
        document.getElementById('spamLoadingSpinner').classList.remove('hidden');
        document.getElementById('spamResultsSection').classList.add('hidden');
        document.getElementById('spamErrorMessage').classList.add('hidden');
        this.disabled = true;
        
        try {
            const response = await fetch(`${API_URL}/detect/spam`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: text })
            });
            
            if (!response.ok) throw new Error('Spam detection failed');
            
            const result = await response.json();
            
            document.getElementById('spamLoadingSpinner').classList.add('hidden');
            this.disabled = false;
            document.getElementById('spamResultsSection').classList.remove('hidden');
            
            const prediction = result.result || result.prediction;
            const isSpam = prediction.toLowerCase() === 'spam';
            const confidence = Math.round((result.confidence || 0) * 100);
            
            const badge = document.getElementById('spamClassificationBadge');
            badge.className = `classification-badge ${isSpam ? 'spam' : 'not-spam'}`;
            badge.innerHTML = `
                <h3>
                    <i class="fas fa-${isSpam ? 'exclamation-triangle' : 'shield-check'}"></i>
                    <span>${isSpam ? 'SPAM DETECTED' : 'NOT SPAM'}</span>
                </h3>
                <p>${isSpam ? 'This content appears to be spam' : 'This content appears legitimate'}</p>
            `;
            
            document.getElementById('spamConfidenceValue').textContent = confidence + '%';
            document.getElementById('spamConfidenceProgress').style.width = confidence + '%';
            
            document.getElementById('spamDetailsContent').innerHTML = `
                <div class="detail-card">
                    <h4><i class="fas fa-tag"></i> Classification</h4>
                    <p>${prediction}</p>
                </div>
                <div class="detail-card">
                    <h4><i class="fas fa-percent"></i> Confidence</h4>
                    <p>${confidence}%</p>
                </div>
                <div class="detail-card">
                    <h4><i class="fas fa-file-lines"></i> Text Length</h4>
                    <p>${spamTextInput.value.length} chars</p>
                </div>
            `;
            
        } catch (error) {
            console.error('Error:', error);
            document.getElementById('spamLoadingSpinner').classList.add('hidden');
            this.disabled = false;
            showSpamError('Cannot connect to backend!');
        }
    });
    
    document.getElementById('clearSpamBtn').addEventListener('click', function() {
        spamTextInput.value = '';
        spamCharCount.textContent = '0';
        document.getElementById('spamResultsSection').classList.add('hidden');
        document.getElementById('spamErrorMessage').classList.add('hidden');
    });

    // ============================================
    // ERROR FUNCTIONS
    // ============================================
    function showError(message) {
        document.getElementById('errorText').textContent = message;
        document.getElementById('errorMessage').classList.remove('hidden');
        setTimeout(() => {
            document.getElementById('errorMessage').classList.add('hidden');
        }, 5000);
    }

    function showSpamError(message) {
        document.getElementById('spamErrorText').textContent = message;
        document.getElementById('spamErrorMessage').classList.remove('hidden');
        setTimeout(() => {
            document.getElementById('spamErrorMessage').classList.add('hidden');
        }, 5000);
    }

    // ============================================
    // LOGOUT
    // ============================================
    document.getElementById('logoutBtn').addEventListener('click', function(e) {
        e.preventDefault();
        if (confirm('Are you sure you want to logout?')) {
            localStorage.clear();
            sessionStorage.clear();
            window.location.href = 'login.html';
        }
    });

    console.log('✅ All event listeners initialized');
});

// ============================================================
// PDF DOWNLOAD FUNCTION (GLOBAL)
// ============================================================
async function downloadPDF() {
    console.log('📥 PDF Download initiated');
    
    if (!window.currentAnalysisText) {
        alert('❌ No analysis data available. Please run analysis first.');
        return;
    }
    
    const btn = event.target.closest('button');
    const originalHTML = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating PDF...';
    btn.disabled = true;
    
    try {
        console.log('📤 Requesting PDF from backend...');
        
        const response = await fetch(`${API_URL}/download-report`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: window.currentAnalysisText,
                use_ai_report: true,
                enable_verification: false
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
            throw new Error(errorData.error || 'PDF download failed');
        }
        
        console.log('✅ PDF received');
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `truthlens_report_${Date.now()}.pdf`;
        document.body.appendChild(a);
        a.click();
        
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        console.log('✅ PDF downloaded successfully!');
        alert('✅ PDF Report downloaded successfully!');
        
    } catch (error) {
        console.error('❌ PDF download error:', error);
        alert(`❌ Failed to download PDF: ${error.message}`);
    } finally {
        btn.innerHTML = originalHTML;
        btn.disabled = false;
    }
}

window.downloadPDF = downloadPDF;