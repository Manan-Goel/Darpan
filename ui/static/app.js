/**
 * Darpan — Frontend Application
 * Handles query submission, response rendering, D3.js graph visualization,
 * and system interactions.
 */

// ── Configuration ────────────────────────────────────────────
const API_BASE = '';

// ── Node Color Map ───────────────────────────────────────────
const NODE_COLORS = {
    Country: '#6366f1',
    Organization: '#22d3ee',
    Person: '#34d399',
    Event: '#fb7185',
    Policy: '#fbbf24',
    Technology: '#a78bfa',
    Indicator: '#f97316',
    Entity: '#94a3b8',
};

// ── DOM Elements ─────────────────────────────────────────────
const queryInput = document.getElementById('query-input');
const btnQuery = document.getElementById('btn-query');
const btnIngest = document.getElementById('btn-ingest');
const btnStats = document.getElementById('btn-stats');
const resultsGrid = document.getElementById('results-grid');
const answerContent = document.getElementById('answer-content');
const confidenceBadge = document.getElementById('confidence-badge');
const sourcesList = document.getElementById('sources-list');
const graphLegend = document.getElementById('graph-legend');
const statsModal = document.getElementById('stats-modal');
const statsBody = document.getElementById('stats-body');
const closeStats = document.getElementById('close-stats');
const toastContainer = document.getElementById('toast-container');

// ── Event Listeners ──────────────────────────────────────────
queryInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') handleQuery();
});

btnQuery.addEventListener('click', handleQuery);
btnIngest.addEventListener('click', handleIngest);
btnStats.addEventListener('click', showStats);
closeStats.addEventListener('click', () => statsModal.style.display = 'none');

statsModal.addEventListener('click', (e) => {
    if (e.target === statsModal) statsModal.style.display = 'none';
});

// Example query buttons
document.querySelectorAll('.example-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        queryInput.value = btn.dataset.query;
        handleQuery();
    });
});

// Graph zoom controls
document.getElementById('btn-zoom-in').addEventListener('click', () => zoomGraph(1.3));
document.getElementById('btn-zoom-out').addEventListener('click', () => zoomGraph(0.7));
document.getElementById('btn-zoom-reset').addEventListener('click', () => resetGraphZoom());

// ── Query Handler ────────────────────────────────────────────
async function handleQuery() {
    const query = queryInput.value.trim();
    if (!query) return;

    // Show results grid and loading
    resultsGrid.style.display = 'grid';
    answerContent.innerHTML = `
        <div class="loading-indicator">
            <div class="pulse-ring"></div>
            <span>Analyzing global intelligence...</span>
        </div>`;
    sourcesList.innerHTML = '';
    confidenceBadge.className = 'confidence-badge';
    confidenceBadge.querySelector('.confidence-text').textContent = '—';

    try {
        const response = await fetch(`${API_BASE}/api/query`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query, top_k: 8 }),
        });

        const data = await response.json();
        renderAnswer(data);
        renderSources(data.sources || []);
        renderGraph(data.graph_data || { nodes: [], links: [] });
        updateConfidence(data.confidence || 'medium');

    } catch (error) {
        answerContent.innerHTML = `
            <div style="color: var(--accent-rose); padding: 2rem; text-align: center;">
                <p><strong>Connection Error</strong></p>
                <p style="margin-top: 0.5rem; font-size: 0.85rem;">
                    Unable to reach the Darpan server. Make sure it's running on port 8000.
                </p>
                <p style="margin-top: 0.5rem; font-size: 0.78rem; color: var(--text-muted);">
                    ${error.message}
                </p>
            </div>`;
        showToast('Connection failed. Is the server running?', 'error');
    }
}

// ── Render Answer ────────────────────────────────────────────
function renderAnswer(data) {
    if (data.error && !data.answer) {
        answerContent.innerHTML = `<p style="color: var(--accent-rose);">${data.error}</p>`;
        return;
    }

    const answer = data.answer || 'No answer available.';
    // Convert markdown-like formatting to HTML
    const html = formatAnswerText(answer);
    answerContent.innerHTML = html;
}

function formatAnswerText(text) {
    // Convert markdown bold
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Convert markdown headers
    text = text.replace(/^### (.*$)/gm, '<h4>$1</h4>');
    text = text.replace(/^## (.*$)/gm, '<h3>$1</h3>');
    // Convert markdown lists
    text = text.replace(/^- (.*$)/gm, '<li>$1</li>');
    text = text.replace(/^(\d+)\. (.*$)/gm, '<li>$2</li>');
    // Wrap consecutive li elements in ul
    text = text.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');
    // Convert newlines to paragraphs
    text = text.split('\n\n').map(p => {
        p = p.trim();
        if (!p) return '';
        if (p.startsWith('<h') || p.startsWith('<ul') || p.startsWith('<ol')) return p;
        return `<p>${p}</p>`;
    }).join('');
    // Clean up remaining newlines
    text = text.replace(/\n/g, '<br>');

    return text;
}

// ── Render Sources ───────────────────────────────────────────
function renderSources(sources) {
    if (!sources.length) {
        sourcesList.innerHTML = `<p style="color: var(--text-muted); text-align: center; padding: 1rem;">
            No supporting sources found.</p>`;
        return;
    }

    sourcesList.innerHTML = sources.map(s => `
        <div class="source-card">
            <span class="source-score">relevance: ${(s.score || 0).toFixed(3)}</span>
            <p class="source-text">${escapeHtml(s.text || '')}</p>
        </div>
    `).join('');
}

// ── Update Confidence Badge ──────────────────────────────────
function updateConfidence(level) {
    const validLevels = ['high', 'medium', 'low'];
    const normalizedLevel = validLevels.includes(level) ? level : 'medium';
    confidenceBadge.className = `confidence-badge ${normalizedLevel}`;
    confidenceBadge.querySelector('.confidence-text').textContent =
        normalizedLevel.charAt(0).toUpperCase() + normalizedLevel.slice(1) + ' Confidence';
}

// ── Graph Visualization (D3.js) ──────────────────────────────
let graphSimulation = null;
let graphZoom = null;

function renderGraph(graphData) {
    const container = document.getElementById('graph-container');
    const svg = d3.select('#graph-svg');
    svg.selectAll('*').remove();

    const { nodes, links } = graphData;
    if (!nodes || !nodes.length) {
        svg.append('text')
            .attr('x', '50%').attr('y', '50%')
            .attr('text-anchor', 'middle')
            .attr('fill', '#64748b')
            .attr('font-size', '14px')
            .text('No graph data available');
        updateGraphLegend([]);
        return;
    }

    const width = container.clientWidth;
    const height = container.clientHeight || 400;

    // Zoom behavior
    graphZoom = d3.zoom()
        .scaleExtent([0.2, 5])
        .on('zoom', (event) => g.attr('transform', event.transform));

    svg.attr('viewBox', `0 0 ${width} ${height}`)
        .call(graphZoom);

    const g = svg.append('g');

    // Arrow markers for directed edges
    svg.append('defs').selectAll('marker')
        .data(['arrow'])
        .enter().append('marker')
        .attr('id', 'arrow')
        .attr('viewBox', '0 -5 10 10')
        .attr('refX', 25)
        .attr('refY', 0)
        .attr('markerWidth', 6)
        .attr('markerHeight', 6)
        .attr('orient', 'auto')
        .append('path')
        .attr('d', 'M0,-5L10,0L0,5')
        .attr('fill', '#4b5563');

    // Simulation
    graphSimulation = d3.forceSimulation(nodes)
        .force('link', d3.forceLink(links).id(d => d.id).distance(120))
        .force('charge', d3.forceManyBody().strength(-300))
        .force('center', d3.forceCenter(width / 2, height / 2))
        .force('collision', d3.forceCollide().radius(30));

    // Links
    const link = g.append('g')
        .selectAll('line')
        .data(links)
        .enter().append('line')
        .attr('stroke', '#374151')
        .attr('stroke-width', d => Math.max(1, (d.confidence || 0.5) * 3))
        .attr('stroke-opacity', 0.6)
        .attr('marker-end', 'url(#arrow)');

    // Link labels
    const linkLabel = g.append('g')
        .selectAll('text')
        .data(links)
        .enter().append('text')
        .text(d => d.relationship || '')
        .attr('fill', '#6b7280')
        .attr('font-size', '9px')
        .attr('text-anchor', 'middle')
        .attr('font-family', "'JetBrains Mono', monospace");

    // Nodes
    const node = g.append('g')
        .selectAll('g')
        .data(nodes)
        .enter().append('g')
        .call(d3.drag()
            .on('start', dragStarted)
            .on('drag', dragged)
            .on('end', dragEnded));

    // Node circles
    node.append('circle')
        .attr('r', d => d.id === nodes[0]?.id ? 14 : 10)
        .attr('fill', d => NODE_COLORS[d.type] || NODE_COLORS.Entity)
        .attr('stroke', d => {
            const color = NODE_COLORS[d.type] || NODE_COLORS.Entity;
            return color;
        })
        .attr('stroke-width', 2)
        .attr('stroke-opacity', 0.3)
        .attr('fill-opacity', 0.85)
        .style('cursor', 'pointer')
        .on('mouseover', function () {
            d3.select(this).transition().duration(200).attr('r', 16).attr('fill-opacity', 1);
        })
        .on('mouseout', function (event, d) {
            d3.select(this).transition().duration(200)
                .attr('r', d.id === nodes[0]?.id ? 14 : 10).attr('fill-opacity', 0.85);
        });

    // Node labels
    node.append('text')
        .text(d => d.id.length > 18 ? d.id.substring(0, 16) + '…' : d.id)
        .attr('dy', -16)
        .attr('text-anchor', 'middle')
        .attr('fill', '#cbd5e1')
        .attr('font-size', '11px')
        .attr('font-weight', '500')
        .attr('pointer-events', 'none');

    // Tick
    graphSimulation.on('tick', () => {
        link
            .attr('x1', d => d.source.x)
            .attr('y1', d => d.source.y)
            .attr('x2', d => d.target.x)
            .attr('y2', d => d.target.y);

        linkLabel
            .attr('x', d => (d.source.x + d.target.x) / 2)
            .attr('y', d => (d.source.y + d.target.y) / 2 - 5);

        node.attr('transform', d => `translate(${d.x},${d.y})`);
    });

    // Update legend
    const types = [...new Set(nodes.map(n => n.type))];
    updateGraphLegend(types);
}

function updateGraphLegend(types) {
    graphLegend.innerHTML = types.map(t => `
        <div class="legend-item">
            <span class="legend-dot" style="background: ${NODE_COLORS[t] || NODE_COLORS.Entity}"></span>
            <span>${t}</span>
        </div>
    `).join('');
}

function dragStarted(event) {
    if (!event.active) graphSimulation.alphaTarget(0.3).restart();
    event.subject.fx = event.subject.x;
    event.subject.fy = event.subject.y;
}

function dragged(event) {
    event.subject.fx = event.x;
    event.subject.fy = event.y;
}

function dragEnded(event) {
    if (!event.active) graphSimulation.alphaTarget(0);
    event.subject.fx = null;
    event.subject.fy = null;
}

function zoomGraph(factor) {
    const svg = d3.select('#graph-svg');
    svg.transition().duration(300).call(graphZoom.scaleBy, factor);
}

function resetGraphZoom() {
    const svg = d3.select('#graph-svg');
    svg.transition().duration(500).call(graphZoom.transform, d3.zoomIdentity);
}

// ── Ingest Handler ───────────────────────────────────────────
async function handleIngest() {
    try {
        const response = await fetch(`${API_BASE}/api/ingest`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ skip_llm: false }),
        });

        if (response.ok) {
            showToast('Data ingestion started in the background', 'success');
        } else {
            showToast('Failed to start ingestion', 'error');
        }
    } catch (error) {
        showToast('Server unreachable', 'error');
    }
}

// ── Stats Handler ────────────────────────────────────────────
async function showStats() {
    statsModal.style.display = 'flex';
    statsBody.innerHTML = `<div class="loading-indicator"><div class="pulse-ring"></div><span>Loading stats...</span></div>`;

    try {
        const response = await fetch(`${API_BASE}/api/stats`);
        const data = await response.json();

        const graphNodes = data.graph?.nodes || 0;
        const graphRels = data.graph?.relationships || 0;
        const vectors = data.vectors || 0;
        const totalDocs = data.documents?.total_documents || data.documents?.total || 0;
        const processedDocs = data.documents?.processed_documents || data.documents?.processed || 0;

        statsBody.innerHTML = `
            <div class="stat-grid">
                <div class="stat-card">
                    <div class="stat-value">${graphNodes.toLocaleString()}</div>
                    <div class="stat-label">Graph Nodes</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${graphRels.toLocaleString()}</div>
                    <div class="stat-label">Relationships</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${vectors.toLocaleString()}</div>
                    <div class="stat-label">Vector Embeddings</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${totalDocs.toLocaleString()}</div>
                    <div class="stat-label">Documents (${processedDocs} processed)</div>
                </div>
            </div>
            <p style="margin-top: 1rem; font-size: 0.78rem; color: var(--text-muted); text-align: center;">
                Status: ${data.status || 'unknown'} • Updated: ${new Date().toLocaleTimeString()}
            </p>`;
    } catch (error) {
        statsBody.innerHTML = `<p style="color: var(--accent-rose); text-align: center;">
            Unable to fetch stats. Is the server running?</p>`;
    }
}

// ── Toast Notifications ──────────────────────────────────────
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    toastContainer.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

// ── Utility ──────────────────────────────────────────────────
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ── Initial Health Check ─────────────────────────────────────
(async function checkHealth() {
    const statusDot = document.querySelector('.status-dot');
    const statusText = document.querySelector('.status-text');
    try {
        const resp = await fetch(`${API_BASE}/api/health`);
        if (resp.ok) {
            statusDot.style.background = 'var(--accent-emerald)';
            statusText.textContent = 'Online';
            statusText.style.color = 'var(--accent-emerald)';
        }
    } catch {
        statusDot.style.background = 'var(--accent-rose)';
        statusText.textContent = 'Offline';
        statusText.style.color = 'var(--accent-rose)';
    }
})();
