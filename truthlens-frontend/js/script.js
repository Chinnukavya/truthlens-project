// ============================================================
// SECTION 1: API Configuration
// ============================================================
const API_URL = 'http://localhost:5000/api';


// ============================================================
// SECTION 2: Main Analysis Function
// ============================================================
async function checkNews() {
    const text = document.getElementById('newsText').value;
    const resultDiv = document.getElementById('result');
    
    if (!text) {
        alert('Please enter some text!');
        return;
    }
    
    resultDiv.innerHTML = 'Analyzing...';
    
    try {
        const response = await fetch(`${API_URL}/analyze-with-report`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text: text })
        });
        
        const result = await response.json();
        
        // Display result with download button
        resultDiv.innerHTML = `
            <div class="result-card">
                <h3>Analysis Result:</h3>
                <p><strong>Prediction:</strong> ${result.prediction}</p>
                <p><strong>Confidence:</strong> ${result.confidence}%</p>
                
                <h4>AI Analysis:</h4>
                <p>${result.ai_analysis}</p>
                
                <h4>Detailed Report:</h4>
                <p>${result.detailed_report}</p>
                
                <button onclick="downloadPDF('${result.report_id}')" class="download-btn">
                    📄 Download PDF Report
                </button>
            </div>
        `;
        
    } catch (error) {
        console.error('Error:', error);
        resultDiv.innerHTML = `
            <div class="error">
                Error connecting to server! Make sure backend is running.
            </div>
        `;
    }
}


// ============================================================
// SECTION 3: PDF Download Function
// ============================================================
async function downloadPDF(reportId) {
    try {
        const response = await fetch(`${API_URL}/download-report`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ report_id: reportId })
        });
        
        if (!response.ok) {
            throw new Error('Failed to download report');
        }
        
        // Get the PDF as a blob
        const blob = await response.blob();
        
        // Create a download link
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `truthlens_report_${reportId}.pdf`;
        document.body.appendChild(a);
        a.click();
        
        // Cleanup
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        alert('PDF downloaded successfully!');
        
    } catch (error) {
        console.error('Error downloading PDF:', error);
        alert('Failed to download PDF report!');
    }
}