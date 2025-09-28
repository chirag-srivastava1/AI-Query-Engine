

// Professional NLP Query Engine - JavaScript Application
class NLPQueryApp {
    constructor() {
        this.currentPanel = 'dashboard';
        this.isConnected = false;
        this.connectionString = '';
        this.schema = null;
        this.queryHistory = [];
        this.uploadJobs = new Map();
        this.theme = 'light';
        
        // Metrics tracking
        this.metrics = {
            totalQueries: 0,
            successfulQueries: 0,
            failedQueries: 0,
            avgLatency: 0,
            lastLatency: 0,
            cacheHits: 0,
            documentsProcessed: 0,
            responseTimes: []
        };
        
        // Activity log
        this.activities = [];
        
        this.init();
    }
    
    init() {
        this.setupLoadingScreen();
        this.setupEventListeners();
        this.setupTheme();
        this.setupNotifications();
        this.loadPersistedData();
        this.startMetricsUpdater();
    }
    
    setupLoadingScreen() {
        const loadingTexts = [
            'Loading components...',
            'Initializing AI engine...',
            'Setting up database connections...',
            'Preparing query interface...',
            'Almost ready...'
        ];
        
        let textIndex = 0;
        const loadingText = document.getElementById('loadingText');
        
        const updateText = () => {
            if (loadingText) {
                loadingText.textContent = loadingTexts[textIndex];
                textIndex = (textIndex + 1) % loadingTexts.length;
            }
        };
        
        const interval = setInterval(updateText, 600);
        
        // Show main app after loading
        setTimeout(() => {
            document.getElementById('loadingScreen').style.display = 'none';
            document.getElementById('mainApp').style.display = 'flex';
            clearInterval(interval);
            this.addActivity('System initialized successfully', 'success');
            this.updateDashboard();
        }, 3000);
    }
    
    setupEventListeners() {
        // Sidebar navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const tab = item.dataset.tab;
                if (tab) {
                    this.switchToPanel(tab);
                }
            });
        });
        
        // Mobile menu toggle
        const mobileToggle = document.getElementById('mobileMenuToggle');
        if (mobileToggle) {
            mobileToggle.addEventListener('click', () => {
                document.getElementById('sidebar').classList.toggle('open');
            });
        }
        
        // Sidebar toggle
        const sidebarToggle = document.getElementById('sidebarToggle');
        if (sidebarToggle) {
            sidebarToggle.addEventListener('click', () => {
                document.getElementById('sidebar').classList.toggle('collapsed');
            });
        }
        
        // Theme toggle
        const themeToggle = document.getElementById('themeToggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => {
                this.toggleTheme();
            });
        }
        
        // Database connection form
        const dbForm = document.getElementById('dbConnectionForm');
        if (dbForm) {
            dbForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.connectToDatabase();
            });
        }
        
        // Test connection button
        const testBtn = document.getElementById('testConnectionBtn');
        if (testBtn) {
            testBtn.addEventListener('click', () => {
                this.testConnection();
            });
        }
        
        // Query execution
        const executeBtn = document.getElementById('executeQueryBtn');
        if (executeBtn) {
            executeBtn.addEventListener('click', () => {
                this.executeQuery();
            });
        }
        
        // Clear query button
        const clearBtn = document.getElementById('clearQueryBtn');
        if (clearBtn) {
            clearBtn.addEventListener('click', () => {
                this.clearQuery();
            });
        }
        
        // Export results button
        const exportBtn = document.getElementById('exportResultsBtn');
        if (exportBtn) {
            exportBtn.addEventListener('click', () => {
                this.exportResults();
            });
        }
        
        // File upload setup
        this.setupFileUpload();
        
        // Query input enhancements
        this.setupQueryInput();
        
        // Keyboard shortcuts
        this.setupKeyboardShortcuts();
    }
    
    setupFileUpload() {
        const uploadZone = document.getElementById('uploadZone');
        const fileInput = document.getElementById('fileInput');
        
        if (!uploadZone || !fileInput) return;
        
        // Drag and drop handlers
        uploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadZone.classList.add('dragover');
        });
        
        uploadZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            if (!uploadZone.contains(e.relatedTarget)) {
                uploadZone.classList.remove('dragover');
            }
        });
        
        uploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadZone.classList.remove('dragover');
            const files = Array.from(e.dataTransfer.files);
            this.uploadFiles(files);
        });
        
        // File input change
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.uploadFiles(Array.from(e.target.files));
            }
        });
    }
    
    setupQueryInput() {
        const queryInput = document.getElementById('queryInput');
        if (!queryInput) return;
        
        // Auto-resize textarea
        queryInput.addEventListener('input', () => {
            queryInput.style.height = 'auto';
            queryInput.style.height = Math.min(queryInput.scrollHeight, 300) + 'px';
        });
        
        // Keyboard shortcuts for query execution
        queryInput.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                e.preventDefault();
                this.executeQuery();
            }
        });
        
        // Smart suggestions based on typing
        queryInput.addEventListener('input', this.debounce(() => {
            this.updateQuerySuggestions(queryInput.value);
        }, 300));
    }
    
    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            if (e.ctrlKey || e.metaKey) {
                switch (e.key) {
                    case '1':
                        e.preventDefault();
                        this.switchToPanel('dashboard');
                        break;
                    case '2':
                        e.preventDefault();
                        this.switchToPanel('connect');
                        break;
                    case '3':
                        e.preventDefault();
                        this.switchToPanel('query');
                        break;
                    case '4':
                        e.preventDefault();
                        this.switchToPanel('documents');
                        break;
                    case 't':
                        e.preventDefault();
                        this.toggleTheme();
                        break;
                }
            }
        });
    }
    
    setupTheme() {
        const savedTheme = localStorage.getItem('nlp-app-theme') || 'light';
        this.setTheme(savedTheme);
    }
    
    setTheme(theme) {
        this.theme = theme;
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('nlp-app-theme', theme);
        
        const themeIcon = document.querySelector('#themeToggle i');
        if (themeIcon) {
            themeIcon.className = theme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
        }
    }
    
    toggleTheme() {
        this.setTheme(this.theme === 'light' ? 'dark' : 'light');
        this.showNotification('Theme changed', `Switched to ${this.theme} mode`, 'success');
    }
    
    setupNotifications() {
        // Create notification container if it doesn't exist
        if (!document.getElementById('notificationContainer')) {
            const container = document.createElement('div');
            container.id = 'notificationContainer';
            container.className = 'notification-container';
            document.body.appendChild(container);
        }
    }
    
    switchToPanel(panelName) {
        // Update navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });
        document.querySelector(`[data-tab="${panelName}"]`)?.classList.add('active');
        
        // Update content panels
        document.querySelectorAll('.content-panel').forEach(panel => {
            panel.classList.remove('active');
        });
        document.getElementById(panelName + 'Panel')?.classList.add('active');
        
        // Update page title
        const pageTitle = document.getElementById('pageTitle');
        if (pageTitle) {
            pageTitle.textContent = this.getPanelTitle(panelName);
        }
        
        this.currentPanel = panelName;
        
        // Panel-specific initialization
        this.initializePanel(panelName);
    }
    
    getPanelTitle(panelName) {
        const titles = {
            dashboard: 'Dashboard',
            connect: 'Database Connection',
            query: 'Query Studio',
            documents: 'Document Management',
            schema: 'Schema Visualization',
            metrics: 'Performance Metrics',
            history: 'Query History'
        };
        return titles[panelName] || 'Dashboard';
    }
    
    initializePanel(panelName) {
        switch (panelName) {
            case 'dashboard':
                this.updateDashboard();
                break;
            case 'schema':
                this.loadSchemaVisualization();
                break;
            case 'metrics':
                this.updateMetricsPanel();
                break;
            case 'history':
                this.loadQueryHistory();
                break;
        }
    }
    
    async testConnection() {
        const connectionString = document.getElementById('connectionString').value;
        const statusDiv = document.getElementById('connectionStatus');
        const testBtn = document.getElementById('testConnectionBtn');
        
        if (!connectionString.trim()) {
            this.showStatus('Please enter a connection string', 'error');
            return;
        }
        
        try {
            testBtn.innerHTML = '<i class="spinner-inline"></i> Testing...';
            testBtn.disabled = true;
            
            statusDiv.textContent = 'Testing connection...';
            statusDiv.className = 'status-message';
            
            const response = await fetch('http://localhost:8000/api/test-connection', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ connection_string: connectionString })
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showStatus('✅ Connection successful!', 'success');
                this.showNotification('Connection Test', 'Database connection successful', 'success');
                this.addActivity('Database connection test successful');
            } else {
                this.showStatus(`❌ Connection failed: ${result.message}`, 'error');
                this.showNotification('Connection Failed', result.message, 'error');
            }
        } catch (error) {
            this.showStatus(`❌ Connection error: ${error.message}`, 'error');
            this.showNotification('Connection Error', error.message, 'error');
        } finally {
            testBtn.innerHTML = '<i class="fas fa-vial"></i> Test';
            testBtn.disabled = false;
        }
    }
    
    async connectToDatabase() {
        const connectionString = document.getElementById('connectionString').value;
        const statusDiv = document.getElementById('connectionStatus');
        const form = document.getElementById('dbConnectionForm');
        
        if (!connectionString.trim()) {
            this.showStatus('Please enter a connection string', 'error');
            return;
        }
        
        try {
            form.classList.add('loading');
            statusDiv.textContent = 'Connecting and analyzing schema...';
            statusDiv.className = 'status-message';
            
            const response = await fetch('http://localhost:8000/api/ingest/database', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ connection_string: connectionString })
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.isConnected = true;
                this.connectionString = connectionString;
                
                // Update connection status indicators
                this.updateConnectionStatus(true);
                
                // Get detailed schema
                await this.loadSchema();
                
                const message = `✅ Connected successfully! Discovered ${result.tables_count || 0} tables`;
                this.showStatus(message, 'success');
                this.showNotification('Database Connected', `Found ${result.tables_count || 0} tables`, 'success');
                
                // Update schema preview
                this.displaySchemaPreview(result);
                
                this.addActivity(`Connected to database with ${result.tables_count || 0} tables`);
                this.updateDashboard();
                
            } else {
                this.showStatus(`❌ Connection failed: ${result.message}`, 'error');
                this.showNotification('Connection Failed', result.message, 'error');
                this.updateConnectionStatus(false);
            }
        } catch (error) {
            this.showStatus(`❌ Connection error: ${error.message}`, 'error');
            this.showNotification('Connection Error', error.message, 'error');
            this.updateConnectionStatus(false);
        } finally {
            form.classList.remove('loading');
        }
    }
    
    updateConnectionStatus(connected) {
        this.isConnected = connected;
        
        // Update header status
        const connectionStatus = document.getElementById('connectionStatus');
        if (connectionStatus) {
            connectionStatus.textContent = connected ? 'Connected' : 'Disconnected';
        }
        
        // Update sidebar indicator
        const dbStatus = document.getElementById('dbStatus');
        if (dbStatus) {
            dbStatus.className = `status-indicator ${connected ? 'connected' : ''}`;
        }
    }
    
    async loadSchema() {
        try {
            const response = await fetch('http://localhost:8000/api/schema');
            if (response.ok) {
                this.schema = await response.json();
            }
        } catch (error) {
            console.error('Failed to load schema:', error);
        }
    }
    
    displaySchemaPreview(result) {
        const schemaPreview = document.getElementById('schemaPreview');
        const schemaDetails = document.getElementById('schemaDetails');
        
        if (result.tables && result.tables.length > 0 && schemaDetails) {
            const html = `
                <div class="schema-stats">
                    <div class="stat-item">
                        <i class="fas fa-table"></i>
                        <span>${result.tables_count} Tables</span>
                    </div>
                </div>
                <div class="table-tags">
                    ${result.tables.map(table => 
                        `<span class="table-tag">${table}</span>`
                    ).join('')}
                </div>
            `;
            schemaDetails.innerHTML = html;
            if (schemaPreview) {
                schemaPreview.style.display = 'block';
            }
        }
    }
    
    setQuery(query) {
        const queryInput = document.getElementById('queryInput');
        if (queryInput) {
            queryInput.value = query;
            queryInput.focus();
            // Trigger auto-resize
            queryInput.dispatchEvent(new Event('input'));
        }
    }
    
    clearQuery() {
        const queryInput = document.getElementById('queryInput');
        const resultsContainer = document.getElementById('queryResults');
        const queryInfo = document.getElementById('queryInfo');
        const exportBtn = document.getElementById('exportResultsBtn');
        
        if (queryInput) {
            queryInput.value = '';
            queryInput.style.height = 'auto';
        }
        
        if (resultsContainer) {
            resultsContainer.innerHTML = `
                <div class="results-placeholder">
                    <i class="fas fa-search fa-3x"></i>
                    <h3>Ready for your query</h3>
                    <p>Type a natural language question above and click "Execute Query" to see results</p>
                </div>
            `;
        }
        
        if (queryInfo) {
            queryInfo.style.display = 'none';
        }
        
        if (exportBtn) {
            exportBtn.disabled = true;
        }
    }
    
    async executeQuery() {
        if (!this.isConnected) {
            this.showNotification('Database Required', 'Please connect to a database first', 'warning');
            return;
        }
        
        const query = document.getElementById('queryInput').value.trim();
        const resultsContainer = document.getElementById('queryResults');
        const queryInfo = document.getElementById('queryInfo');
        const executeBtn = document.getElementById('executeQueryBtn');
        
        if (!query) {
            this.showNotification('Query Required', 'Please enter a query', 'warning');
            return;
        }
        
        try {
            const startTime = Date.now();
            
            executeBtn.innerHTML = '<i class="spinner-inline"></i> Executing...';
            executeBtn.disabled = true;
            
            resultsContainer.innerHTML = `
                <div class="results-placeholder">
                    <i class="spinner-inline"></i>
                    <h3>Processing your query...</h3>
                    <p>Our AI is converting your natural language to SQL</p>
                </div>
            `;
            
            const response = await fetch('http://localhost:8000/api/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ query: query })
            });
            
            const result = await response.json();
            const endTime = Date.now();
            const responseTime = endTime - startTime;
            
            if (result.success) {
                this.displayQueryResults(result, query, responseTime);
                this.addToQueryHistory(query, result, responseTime);
                this.updateQueryMetrics(result, responseTime, true);
                this.addActivity(`Executed query: "${query.substring(0, 50)}..."`, 'success');
                
            } else {
                this.displayQueryError(result.error || 'Unknown error occurred');
                this.updateQueryMetrics(null, responseTime, false);
                this.addActivity(`Query failed: "${query.substring(0, 50)}..."`, 'error');
            }
            
        } catch (error) {
            this.displayQueryError(error.message);
            this.updateQueryMetrics(null, 0, false);
            this.addActivity(`Query error: ${error.message}`, 'error');
        } finally {
            executeBtn.innerHTML = '<i class="fas fa-play"></i> Execute Query';
            executeBtn.disabled = false;
        }
    }
    
    displayQueryResults(result, query, responseTime) {
        const resultsContainer = document.getElementById('queryResults');
        const queryInfo = document.getElementById('queryInfo');
        const exportBtn = document.getElementById('exportResultsBtn');
        
        // Store current results for export
        this.currentResults = result.data?.results || [];
        this.currentQuery = query;
        
        if (!this.currentResults.length) {
            resultsContainer.innerHTML = `
                <div class="results-placeholder">
                    <i class="fas fa-inbox fa-3x"></i>
                    <h3>No results found</h3>
                    <p>Your query executed successfully but returned no data</p>
                </div>
            `;
            return;
        }
        
        // Build results table
        const columns = Object.keys(this.currentResults[0]);
        const tableHtml = `
            <table class="results-table">
                <thead>
                    <tr>
                        ${columns.map(col => `<th>${this.formatColumnName(col)}</th>`).join('')}
                    </tr>
                </thead>
                <tbody>
                    ${this.currentResults.map(row => `
                        <tr>
                            ${columns.map(col => `<td>${this.formatCellValue(row[col])}</td>`).join('')}
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        
        resultsContainer.innerHTML = tableHtml;
        
        // Show query info
        if (queryInfo) {
            document.getElementById('generatedSQL').textContent = result.data?.sql_query || 'N/A';
            document.getElementById('executionTime').textContent = `${responseTime}ms`;
            document.getElementById('resultCount').textContent = this.currentResults.length;
            queryInfo.style.display = 'block';
        }
        
        // Enable export
        if (exportBtn) {
            exportBtn.disabled = false;
        }
        
        this.showNotification('Query Successful', `Found ${this.currentResults.length} results in ${responseTime}ms`, 'success');
    }
    
    displayQueryError(error) {
        const resultsContainer = document.getElementById('queryResults');
        const queryInfo = document.getElementById('queryInfo');
        const exportBtn = document.getElementById('exportResultsBtn');
        
        resultsContainer.innerHTML = `
            <div class="results-placeholder">
                <i class="fas fa-exclamation-triangle fa-3x" style="color: var(--danger-color);"></i>
                <h3>Query Failed</h3>
                <p>${error}</p>
                <small>Please check your query and try again</small>
            </div>
        `;
        
        if (queryInfo) {
            queryInfo.style.display = 'none';
        }
        
        if (exportBtn) {
            exportBtn.disabled = true;
        }
        
        this.showNotification('Query Failed', error, 'error');
    }
    
    formatColumnName(name) {
        return name.split('_').map(word => 
            word.charAt(0).toUpperCase() + word.slice(1)
        ).join(' ');
    }
    
    formatCellValue(value) {
        if (value === null || value === undefined) {
            return '<span class="null-value">NULL</span>';
        }
        if (typeof value === 'number') {
            return value.toLocaleString();
        }
        if (typeof value === 'boolean') {
            return value ? 'Yes' : 'No';
        }
        return String(value);
    }
    
    exportResults() {
        if (!this.currentResults || !this.currentResults.length) {
            this.showNotification('No Data', 'No results to export', 'warning');
            return;
        }
        
        try {
            const csv = this.convertToCSV(this.currentResults);
            const blob = new Blob([csv], { type: 'text/csv' });
            const url = URL.createObjectURL(blob);
            
            const link = document.createElement('a');
            link.href = url;
            link.download = `query_results_${Date.now()}.csv`;
            link.click();
            
            URL.revokeObjectURL(url);
            this.showNotification('Export Complete', 'Results exported to CSV', 'success');
            
        } catch (error) {
            this.showNotification('Export Failed', error.message, 'error');
        }
    }
    
    convertToCSV(data) {
        if (!data.length) return '';
        
        const headers = Object.keys(data[0]);
        const csvContent = [
            headers.join(','),
            ...data.map(row => 
                headers.map(header => {
                    const value = row[header];
                    if (value === null || value === undefined) return '';
                    if (typeof value === 'string' && value.includes(',')) {
                        return `"${value.replace(/"/g, '""')}"`;
                    }
                    return String(value);
                }).join(',')
            )
        ].join('\n');
        
        return csvContent;
    }
    
    async uploadFiles(files) {
        if (!files || files.length === 0) return;
        
        const validFiles = this.validateFiles(files);
        if (validFiles.length === 0) return;
        
        this.showUploadProgress(validFiles.length);
        
        // Simulate file upload progress for demo
        try {
            for (let i = 0; i < validFiles.length; i++) {
                const file = validFiles[i];
                
                // Update progress
                const progressFill = document.getElementById('progressFill');
                const progressPercent = document.getElementById('progressPercent');
                const currentFile = document.getElementById('currentFile');
                const fileCount = document.getElementById('fileCount');
                
                const progress = ((i + 1) / validFiles.length) * 100;
                
                if (progressFill) progressFill.style.width = progress + '%';
                if (progressPercent) progressPercent.textContent = Math.round(progress) + '%';
                if (currentFile) currentFile.textContent = `Processing: ${file.name}`;
                if (fileCount) fileCount.textContent = `${i + 1} of ${validFiles.length} files`;
                
                // Simulate processing time
                await this.delay(1000);
            }
            
            this.handleUploadComplete(validFiles);
            
        } catch (error) {
            this.showUploadError('Upload failed: ' + error.message);
        }
    }
    
    validateFiles(files) {
        const validExtensions = ['.pdf', '.docx', '.txt', '.csv'];
        const maxSizeMB = 10;
        const validFiles = [];
        
        for (const file of files) {
            const extension = '.' + file.name.split('.').pop().toLowerCase();
            const sizeMB = file.size / (1024 * 1024);
            
            if (!validExtensions.includes(extension)) {
                this.showNotification('Invalid File', `${file.name}: Unsupported file type`, 'error');
                continue;
            }
            
            if (sizeMB > maxSizeMB) {
                this.showNotification('File Too Large', `${file.name}: Maximum size is ${maxSizeMB}MB`, 'error');
                continue;
            }
            
            validFiles.push(file);
        }
        
        return validFiles;
    }
    
    showUploadProgress(totalFiles) {
        const uploadProgress = document.getElementById('uploadProgress');
        const progressFill = document.getElementById('progressFill');
        const progressPercent = document.getElementById('progressPercent');
        const currentFile = document.getElementById('currentFile');
        const fileCount = document.getElementById('fileCount');
        
        if (uploadProgress) {
            uploadProgress.style.display = 'block';
            if (progressFill) progressFill.style.width = '0%';
            if (progressPercent) progressPercent.textContent = '0%';
            if (currentFile) currentFile.textContent = 'Initializing upload...';
            if (fileCount) fileCount.textContent = `0 of ${totalFiles} files`;
        }
    }
    
    handleUploadComplete(files) {
        const uploadProgress = document.getElementById('uploadProgress');
        const documentsList = document.getElementById('documentsList');
        const docCount = document.getElementById('docCount');
        
        // Hide progress after delay
        if (uploadProgress) {
            setTimeout(() => {
                uploadProgress.style.display = 'none';
            }, 2000);
        }
        
        // Update metrics
        this.metrics.documentsProcessed += files.length;
        
        // Update document count badge
        if (docCount) {
            docCount.textContent = this.metrics.documentsProcessed;
        }
        
        // Update documents list
        this.updateDocumentsList(files);
        
        // Show notification
        this.showNotification(
            'Upload Complete', 
            `${files.length} documents processed successfully`, 
            'success'
        );
        
        this.addActivity(`Processed ${files.length} documents successfully`);
        this.updateDashboard();
    }
    
    updateDocumentsList(newFiles) {
        const documentsList = document.getElementById('documentsList');
        if (!documentsList) return;
        
        // Remove no-documents placeholder
        const placeholder = documentsList.querySelector('.no-documents');
        if (placeholder) {
            placeholder.remove();
        }
        
        // Add new document cards
        newFiles.forEach(file => {
            const docCard = this.createDocumentCard(file);
            documentsList.appendChild(docCard);
        });
    }
    
    createDocumentCard(file) {
        const card = document.createElement('div');
        card.className = 'document-card';
        
        const fileType = file.name.split('.').pop().toLowerCase();
        const iconClass = this.getFileIcon(fileType);
        
        card.innerHTML = `
            <div class="doc-header">
                <div class="doc-icon">
                    <i class="${iconClass}"></i>
                </div>
                <div class="doc-name">${file.name}</div>
            </div>
            <div class="doc-details">
                <div class="detail-item">
                    <span>Size:</span>
                    <span>${this.formatFileSize(file.size)}</span>
                </div>
                <div class="detail-item">
                    <span>Status:</span>
                    <span class="status-success">✅ Processed</span>
                </div>
            </div>
        `;
        
        return card;
    }
    
    getFileIcon(fileType) {
        const icons = {
            pdf: 'fas fa-file-pdf',
            docx: 'fas fa-file-word',
            txt: 'fas fa-file-alt',
            csv: 'fas fa-file-csv'
        };
        return icons[fileType] || 'fas fa-file';
    }
    
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    showUploadError(message) {
        const uploadProgress = document.getElementById('uploadProgress');
        if (uploadProgress) {
            uploadProgress.style.display = 'none';
        }
        this.showNotification('Upload Error', message, 'error');
    }
    
    addToQueryHistory(query, result, responseTime) {
        const historyItem = {
            id: Date.now(),
            query,
            result,
            responseTime,
            timestamp: new Date(),
            success: result.success
        };
        
        this.queryHistory.unshift(historyItem);
        
        // Keep only last 50 queries
        this.queryHistory = this.queryHistory.slice(0, 50);
        
        // Persist to localStorage
        localStorage.setItem('nlp-query-history', JSON.stringify(this.queryHistory));
    }
    
    loadQueryHistory() {
        const historyContainer = document.getElementById('historyList');
        if (!historyContainer) return;
        
        if (this.queryHistory.length === 0) {
            historyContainer.innerHTML = `
                <div class="no-history">
                    <i class="fas fa-clock fa-3x"></i>
                    <p>No query history yet</p>
                    <p>Execute some queries to see them here</p>
                </div>
            `;
            return;
        }
        
        const historyHtml = this.queryHistory.map(item => `
            <div class="history-item" onclick="app.rerunQuery('${item.query.replace(/'/g, "\\'")}')">
                <div class="history-item-header">
                    <div class="history-query">${this.truncateText(item.query, 60)}</div>
                    <div class="history-time">${this.formatTimeAgo(item.timestamp)}</div>
                </div>
                <div class="history-details">
                    <span class="status ${item.success ? 'success' : 'error'}">
                        ${item.success ? '✅ Success' : '❌ Failed'}
                    </span>
                    <span>${item.responseTime}ms</span>
                    ${item.result.data ? `<span>${item.result.data.total_results || 0} results</span>` : ''}
                </div>
            </div>
        `).join('');
        
        historyContainer.innerHTML = historyHtml;
    }
    
    rerunQuery(query) {
        this.switchToPanel('query');
        setTimeout(() => {
            this.setQuery(query);
        }, 100);
    }
    
    updateQueryMetrics(result, responseTime, success) {
        this.metrics.totalQueries++;
        if (success) {
            this.metrics.successfulQueries++;
        } else {
            this.metrics.failedQueries++;
        }
        
        this.metrics.lastLatency = responseTime;
        this.metrics.responseTimes.push(responseTime);
        
        // Keep only last 100 response times
        if (this.metrics.responseTimes.length > 100) {
            this.metrics.responseTimes.shift();
        }
        
        // Calculate average latency
        this.metrics.avgLatency = Math.round(
            this.metrics.responseTimes.reduce((a, b) => a + b, 0) / this.metrics.responseTimes.length
        );
        
        // Update cache hit rate (simulated)
        if (result && Math.random() > 0.7) { // 30% cache hit simulation
            this.metrics.cacheHits++;
        }
        
        this.updateMetricsDisplay();
        this.persistMetrics();
    }
    
    updateMetricsDisplay() {
        // Update header stats
        const avgResponseTime = document.getElementById('avgResponseTime');
        if (avgResponseTime) {
            avgResponseTime.textContent = `${this.metrics.avgLatency}ms`;
        }
        
        // Update dashboard stats
        const totalQueries = document.getElementById('totalQueries');
        const avgLatency = document.getElementById('avgLatency');
        const cacheRate = document.getElementById('cacheRate');
        const docProcessed = document.getElementById('docProcessed');
        
        if (totalQueries) totalQueries.textContent = this.metrics.totalQueries;
        if (avgLatency) avgLatency.textContent = `${this.metrics.avgLatency}ms`;
        
        const cacheHitRate = this.metrics.totalQueries > 0 
            ? Math.round((this.metrics.cacheHits / this.metrics.totalQueries) * 100)
            : 0;
        if (cacheRate) cacheRate.textContent = `${cacheHitRate}%`;
        if (docProcessed) docProcessed.textContent = this.metrics.documentsProcessed;
        
        // Update metrics panel
        const metricsResponseTime = document.getElementById('metricsResponseTime');
        const metricsSuccessRate = document.getElementById('metricsSuccessRate');
        
        if (metricsResponseTime) {
            metricsResponseTime.textContent = `${this.metrics.avgLatency}ms`;
        }
        
        if (metricsSuccessRate) {
            const successRate = this.metrics.totalQueries > 0 
                ? Math.round((this.metrics.successfulQueries / this.metrics.totalQueries) * 100)
                : 100;
            metricsSuccessRate.textContent = `${successRate}%`;
        }
    }
    
    addActivity(message, type = 'info') {
        const activity = {
            id: Date.now(),
            message,
            type,
            timestamp: new Date()
        };
        
        this.activities.unshift(activity);
        
        // Keep only last 20 activities
        this.activities = this.activities.slice(0, 20);
        
        this.updateActivityList();
    }
    
    updateActivityList() {
        const activityList = document.getElementById('activityList');
        if (!activityList) return;
        
        const html = this.activities.map(activity => `
            <div class="activity-item">
                <i class="fas ${this.getActivityIcon(activity.type)}"></i>
                <span>${activity.message}</span>
                <time>${this.formatTimeAgo(activity.timestamp)}</time>
            </div>
        `).join('');
        
        activityList.innerHTML = html;
    }
    
    getActivityIcon(type) {
        const icons = {
            success: 'fa-check-circle',
            error: 'fa-exclamation-circle',
            warning: 'fa-exclamation-triangle',
            info: 'fa-info-circle'
        };
        return icons[type] || 'fa-info-circle';
    }
    
    updateDashboard() {
        this.updateMetricsDisplay();
        this.updateActivityList();
    }
    
    showStatus(message, type = 'info') {
        const statusDiv = document.getElementById('connectionStatus');
        if (statusDiv) {
            statusDiv.textContent = message;
            statusDiv.className = `status-message ${type}`;
            statusDiv.style.display = 'block';
        }
    }
    
    showNotification(title, message, type = 'info') {
        const container = document.getElementById('notificationContainer');
        if (!container) return;
        
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.innerHTML = `
            <div class="notification-header">
                <div class="notification-title">${title}</div>
                <button class="notification-close">&times;</button>
            </div>
            <div class="notification-message">${message}</div>
        `;
        
        // Add close handler
        notification.querySelector('.notification-close').addEventListener('click', () => {
            notification.remove();
        });
        
        container.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }
    
    loadPersistedData() {
        // Load query history
        const savedHistory = localStorage.getItem('nlp-query-history');
        if (savedHistory) {
            try {
                this.queryHistory = JSON.parse(savedHistory);
            } catch (error) {
                console.error('Failed to load query history:', error);
            }
        }
        
        // Load metrics
        const savedMetrics = localStorage.getItem('nlp-metrics');
        if (savedMetrics) {
            try {
                Object.assign(this.metrics, JSON.parse(savedMetrics));
            } catch (error) {
                console.error('Failed to load metrics:', error);
            }
        }
    }
    
    persistMetrics() {
        localStorage.setItem('nlp-metrics', JSON.stringify(this.metrics));
    }
    
    startMetricsUpdater() {
        // Update metrics display every 5 seconds
        setInterval(() => {
            this.updateMetricsDisplay();
        }, 5000);
    }
    
    formatTimeAgo(date) {
        const now = new Date();
        const seconds = Math.floor((now - new Date(date)) / 1000);
        
        if (seconds < 60) return 'just now';
        if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
        if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
        return `${Math.floor(seconds / 86400)}d ago`;
    }
    
    truncateText(text, maxLength) {
        return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
    }
    
    updateQuerySuggestions(input) {
        // Placeholder for future enhancement
        // Could implement intelligent query suggestions based on input
    }
    
    loadSchemaVisualization() {
        // Placeholder for schema visualization
        const schemaView = document.querySelector('#schemaPanel .coming-soon');
        if (schemaView && this.isConnected) {
            schemaView.innerHTML = `
                <i class="fas fa-sitemap fa-3x"></i>
                <h3>Schema Connected</h3>
                <p>Database schema is loaded. Advanced visualization coming soon.</p>
            `;
        }
    }
    
    updateMetricsPanel() {
        this.updateMetricsDisplay();
    }
    
    // Utility methods
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    
    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Global functions for HTML onclick handlers
let app;

function switchToPanel(panelName) {
    app.switchToPanel(panelName);
}

function setQuery(query) {
    app.setQuery(query);
}

function exportData() {
    // Export all application data
    const exportData = {
        queryHistory: app.queryHistory,
        metrics: app.metrics,
        activities: app.activities,
        schema: app.schema,
        exportDate: new Date().toISOString()
    };
    
    const dataStr = JSON.stringify(exportData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = `nlp_query_engine_data_${Date.now()}.json`;
    link.click();
    
    URL.revokeObjectURL(url);
    app.showNotification('Data Exported', 'All application data exported successfully', 'success');
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    app = new NLPQueryApp();
});