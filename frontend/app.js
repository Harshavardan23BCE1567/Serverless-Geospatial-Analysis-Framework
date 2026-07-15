// Configuration - Update with your API Gateway URL after deployment
const API_URL = 'YOUR_API_GATEWAY_URL'; // Will be updated after deployment

// State
let currentDatasetId = null;
let statusCheckInterval = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeUpload();
    initializeButtons();
    loadJobsList();
});

// Upload functionality
function initializeUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const uploadBtn = document.getElementById('uploadBtn');

    // Click to upload
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    uploadBtn.addEventListener('click', handleUpload);
}

function handleFileSelect(file) {
    const uploadBtn = document.getElementById('uploadBtn');
    const statusMsg = document.getElementById('uploadStatus');
    
    // Validate file type
    const validExtensions = ['.geojson', '.json', '.tif', '.tiff', '.geotiff'];
    const fileExt = '.' + file.name.split('.').pop().toLowerCase();
    
    if (!validExtensions.includes(fileExt)) {
        showStatus('error', 'Invalid file type. Please upload GeoJSON or GeoTIFF files.');
        uploadBtn.disabled = true;
        return;
    }

    // Validate file size (1 MB limit)
    if (file.size > 1048576) {
        showStatus('error', 'File size exceeds 1 MB limit.');
        uploadBtn.disabled = true;
        return;
    }

    uploadBtn.disabled = false;
    showStatus('success', `File selected: ${file.name} (${(file.size / 1024).toFixed(2)} KB)`);
}

async function handleUpload() {
    const fileInput = document.getElementById('fileInput');
    const uploadBtn = document.getElementById('uploadBtn');
    const statusMsg = document.getElementById('uploadStatus');

    if (!fileInput.files.length) {
        showStatus('error', 'Please select a file first.');
        return;
    }

    const file = fileInput.files[0];
    uploadBtn.disabled = true;
    showStatus('success', 'Uploading...');

    try {
        // Generate dataset ID
        const datasetId = `demo-${Date.now()}`;
        currentDatasetId = datasetId;

        // Read file as base64
        const fileContent = await readFileAsBase64(file);

        // Upload via API
        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                datasetId: datasetId,
                fileName: file.name,
                fileType: file.name.endsWith('.geojson') || file.name.endsWith('.json') ? 'geojson' : 'geotiff',
                fileContent: fileContent,
            }),
        });

        if (!response.ok) {
            throw new Error(`Upload failed: ${response.statusText}`);
        }

        const data = await response.json();
        showStatus('success', `Upload successful! Dataset ID: ${datasetId}`);
        
        // Show status section and start polling
        document.getElementById('statusSection').style.display = 'block';
        document.getElementById('datasetId').textContent = datasetId;
        startStatusPolling(datasetId);
        
        // Refresh jobs list
        loadJobsList();

    } catch (error) {
        showStatus('error', `Upload failed: ${error.message}`);
        uploadBtn.disabled = false;
    }
}

function readFileAsBase64(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => {
            const base64 = e.target.result.split(',')[1]; // Remove data URL prefix
            resolve(base64);
        };
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

// Status polling
function startStatusPolling(datasetId) {
    // Clear existing interval
    if (statusCheckInterval) {
        clearInterval(statusCheckInterval);
    }

    // Check immediately
    checkStatus(datasetId);

    // Then check every 3 seconds
    statusCheckInterval = setInterval(() => {
        checkStatus(datasetId);
    }, 3000);
}

async function checkStatus(datasetId) {
    try {
        const response = await fetch(`${API_URL}/status/${datasetId}`);
        if (!response.ok) {
            throw new Error('Failed to fetch status');
        }

        const data = await response.json();
        updateStatusDisplay(data);

        // Stop polling if completed or failed
        if (data.status === 'COMPLETED' || data.status === 'FAILED') {
            if (statusCheckInterval) {
                clearInterval(statusCheckInterval);
                statusCheckInterval = null;
            }

            // Show results if completed
            if (data.status === 'COMPLETED' && data.result) {
                showResults(data.result);
            }
        }
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

function updateStatusDisplay(data) {
    document.getElementById('datasetId').textContent = data.datasetId || '-';
    document.getElementById('status').textContent = data.status || '-';
    document.getElementById('status').className = `value status-badge ${data.status || ''}`;
    document.getElementById('fileName').textContent = data.fileName || '-';
    document.getElementById('createdAt').textContent = data.createdAt ? 
        new Date(data.createdAt).toLocaleString() : '-';
}

function showResults(result) {
    const resultsSection = document.getElementById('resultsSection');
    const resultsDiv = document.getElementById('results');
    
    resultsSection.style.display = 'block';

    // Format results in user-friendly way
    const summary = result.summary || result;
    
    let html = '<div class="results-grid">';
    
    if (summary.pointCount !== undefined) {
        html += `
            <div class="result-card">
                <h3>Points</h3>
                <div class="value">${summary.pointCount}</div>
                <div class="label">Total point features</div>
            </div>
        `;
    }
    
    if (summary.polygonCount !== undefined) {
        html += `
            <div class="result-card">
                <h3>Polygons</h3>
                <div class="value">${summary.polygonCount}</div>
                <div class="label">Total polygon features</div>
            </div>
        `;
    }
    
    if (summary.polygonArea !== undefined) {
        html += `
            <div class="result-card">
                <h3>Area</h3>
                <div class="value">${summary.polygonArea.toFixed(6)}</div>
                <div class="label">Total polygon area</div>
            </div>
        `;
    }
    
    if (summary.bbox) {
        html += `
            <div class="result-card">
                <h3>Bounding Box</h3>
                <div class="value">[${summary.bbox.map(v => v.toFixed(4)).join(', ')}]</div>
                <div class="label">[minX, minY, maxX, maxY]</div>
            </div>
        `;
    }
    
    if (summary.pointCentroid) {
        html += `
            <div class="result-card">
                <h3>Centroid</h3>
                <div class="value">[${summary.pointCentroid.map(v => v.toFixed(4)).join(', ')}]</div>
                <div class="label">Point centroid coordinates</div>
            </div>
        `;
    }
    
    html += '</div>';
    
    // Add detailed JSON view
    html += `
        <details style="margin-top: 20px;">
            <summary style="cursor: pointer; font-weight: 600; padding: 10px; background: white; border-radius: 5px;">
                View Full JSON Results
            </summary>
            <pre style="margin-top: 10px; padding: 15px; background: white; border-radius: 5px; overflow-x: auto;">${JSON.stringify(result, null, 2)}</pre>
        </details>
    `;
    
    resultsDiv.innerHTML = html;
}

// Jobs list
async function loadJobsList() {
    const jobsList = document.getElementById('jobsList');
    jobsList.innerHTML = '<p class="loading">Loading jobs...</p>';

    try {
        const response = await fetch(`${API_URL}/jobs`);
        if (!response.ok) {
            throw new Error('Failed to fetch jobs');
        }

        const data = await response.json();
        displayJobsList(data.jobs || []);
    } catch (error) {
        jobsList.innerHTML = `<p class="loading">Error loading jobs: ${error.message}</p>`;
    }
}

function displayJobsList(jobs) {
    const jobsList = document.getElementById('jobsList');
    
    if (jobs.length === 0) {
        jobsList.innerHTML = '<p class="loading">No jobs found</p>';
        return;
    }

    // Sort by creation date (newest first)
    jobs.sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));

    let html = '';
    jobs.forEach(job => {
        html += `
            <div class="job-item" onclick="viewJob('${job.datasetId}')">
                <div class="job-item-info">
                    <div class="job-item-id">${job.datasetId}</div>
                    <div class="job-item-meta">
                        ${job.fileName || 'Unknown file'} • 
                        ${new Date(job.createdAt).toLocaleString()}
                    </div>
                </div>
                <span class="status-badge ${job.status}">${job.status}</span>
            </div>
        `;
    });

    jobsList.innerHTML = html;
}

function viewJob(datasetId) {
    currentDatasetId = datasetId;
    document.getElementById('statusSection').style.display = 'block';
    document.getElementById('datasetId').textContent = datasetId;
    startStatusPolling(datasetId);
    
    // Scroll to status section
    document.getElementById('statusSection').scrollIntoView({ behavior: 'smooth' });
}

// Button handlers
function initializeButtons() {
    document.getElementById('refreshBtn').addEventListener('click', () => {
        if (currentDatasetId) {
            checkStatus(currentDatasetId);
        }
    });

    document.getElementById('refreshJobsBtn').addEventListener('click', () => {
        loadJobsList();
    });
}

// Utility functions
function showStatus(type, message) {
    const statusMsg = document.getElementById('uploadStatus');
    statusMsg.textContent = message;
    statusMsg.className = `status-message ${type}`;
}

// Export API URL setter (to be called after deployment)
function setApiUrl(url) {
    window.API_URL = url;
    // Update in this file if needed
}

// Check if API_URL is set
if (API_URL === 'YOUR_API_GATEWAY_URL') {
    console.warn('Please update API_URL in app.js with your API Gateway URL');
    document.addEventListener('DOMContentLoaded', () => {
        setTimeout(() => {
            alert('Please update the API_URL in app.js with your API Gateway URL from the deployment outputs.');
        }, 1000);
    });
}

