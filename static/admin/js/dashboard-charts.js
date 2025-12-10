/**
 * Narvest Admin - Dashboard Charts System
 * Donut charts and trend indicators
 */

(function() {
    'use strict';

    // ============================================
    // Color Palette
    // ============================================
    const colors = [
        '#1976d2', // Blue
        '#28a745', // Green
        '#ffc107', // Yellow
        '#dc3545', // Red
        '#17a2b8', // Cyan
        '#6f42c1', // Purple
        '#fd7e14', // Orange
        '#20c997', // Teal
    ];

    // ============================================
    // Create Donut Chart
    // ============================================
    const createDonutChart = function(container, data, options = {}) {
        const {
            size = 200,
            strokeWidth = 20,
            showLegend = true,
            showCenter = true
        } = options;

        // Clear container
        container.innerHTML = '';

        // Create SVG
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('class', 'dashboard-donut-chart');
        svg.setAttribute('width', size);
        svg.setAttribute('height', size);
        svg.setAttribute('viewBox', `0 0 ${size} ${size}`);

        const center = size / 2;
        const radius = (size - strokeWidth) / 2;
        const circumference = 2 * Math.PI * radius;

        // Calculate total
        const total = data.reduce((sum, item) => sum + item.value, 0);

        // Draw segments
        let currentAngle = 0;
        data.forEach((item, index) => {
            const percentage = item.value / total;
            const angle = percentage * 360;
            const strokeDasharray = `${circumference * percentage} ${circumference}`;
            const strokeDashoffset = -circumference * (currentAngle / 360);

            const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
            circle.setAttribute('class', 'dashboard-donut-segment');
            circle.setAttribute('cx', center);
            circle.setAttribute('cy', center);
            circle.setAttribute('r', radius);
            circle.setAttribute('fill', 'none');
            circle.setAttribute('stroke', colors[index % colors.length]);
            circle.setAttribute('stroke-width', strokeWidth);
            circle.setAttribute('stroke-dasharray', strokeDasharray);
            circle.setAttribute('stroke-dashoffset', strokeDashoffset);
            circle.setAttribute('data-label', item.label);
            circle.setAttribute('data-value', item.value);
            circle.setAttribute('data-percentage', (percentage * 100).toFixed(1));

            svg.appendChild(circle);
            currentAngle += angle;
        });

        // Create container for SVG and center text
        const chartContainer = document.createElement('div');
        chartContainer.className = 'dashboard-donut-container';
        chartContainer.style.width = size + 'px';
        chartContainer.style.height = size + 'px';

        chartContainer.appendChild(svg);

        // Add center text
        if (showCenter) {
            const centerDiv = document.createElement('div');
            centerDiv.className = 'dashboard-donut-center';
            
            const valueSpan = document.createElement('span');
            valueSpan.className = 'dashboard-donut-value';
            valueSpan.textContent = total.toLocaleString();
            
            const labelSpan = document.createElement('span');
            labelSpan.className = 'dashboard-donut-label';
            labelSpan.textContent = 'Total';
            
            centerDiv.appendChild(valueSpan);
            centerDiv.appendChild(labelSpan);
            chartContainer.appendChild(centerDiv);
        }

        container.appendChild(chartContainer);

        // Add legend
        if (showLegend) {
            const legend = document.createElement('div');
            legend.className = 'dashboard-chart-legend';

            data.forEach((item, index) => {
                const percentage = (item.value / total * 100).toFixed(1);
                const legendItem = document.createElement('div');
                legendItem.className = 'dashboard-legend-item';

                const colorDiv = document.createElement('div');
                colorDiv.className = 'dashboard-legend-color';
                colorDiv.style.backgroundColor = colors[index % colors.length];

                const labelSpan = document.createElement('span');
                labelSpan.className = 'dashboard-legend-label';
                labelSpan.textContent = item.label;

                const valueSpan = document.createElement('span');
                valueSpan.className = 'dashboard-legend-value';
                valueSpan.textContent = `${item.value.toLocaleString()} (${percentage}%)`;

                legendItem.appendChild(colorDiv);
                legendItem.appendChild(labelSpan);
                legendItem.appendChild(valueSpan);
                legend.appendChild(legendItem);
            });

            container.appendChild(legend);
        }

        // Add hover effects
        const segments = svg.querySelectorAll('.dashboard-donut-segment');
        segments.forEach(segment => {
            segment.addEventListener('mouseenter', function() {
                const label = this.getAttribute('data-label');
                const value = this.getAttribute('data-value');
                const percentage = this.getAttribute('data-percentage');
                
                if (showCenter) {
                    const valueSpan = container.querySelector('.dashboard-donut-value');
                    const labelSpan = container.querySelector('.dashboard-donut-label');
                    if (valueSpan) valueSpan.textContent = value;
                    if (labelSpan) labelSpan.textContent = label;
                }
            });

            segment.addEventListener('mouseleave', function() {
                if (showCenter) {
                    const valueSpan = container.querySelector('.dashboard-donut-value');
                    const labelSpan = container.querySelector('.dashboard-donut-label');
                    if (valueSpan) valueSpan.textContent = total.toLocaleString();
                    if (labelSpan) labelSpan.textContent = 'Total';
                }
            });
        });
    };

    // ============================================
    // Create Trend Chart
    // ============================================
    const createTrendChart = function(container, data, options = {}) {
        const {
            width = '100%',
            height = 200,
            color = '#1976d2',
            showArea = true
        } = options;

        // Clear container
        container.innerHTML = '';

        // Create SVG
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('class', 'dashboard-trend-chart');
        svg.setAttribute('width', width);
        svg.setAttribute('height', height);
        svg.setAttribute('viewBox', `0 0 ${container.offsetWidth || 800} ${height}`);

        const svgWidth = container.offsetWidth || 800;
        const svgHeight = height;
        const padding = 20;

        // Calculate scales
        const maxValue = Math.max(...data.map(d => d.value));
        const minValue = Math.min(...data.map(d => d.value));
        const valueRange = maxValue - minValue || 1;
        const xScale = (svgWidth - padding * 2) / (data.length - 1 || 1);
        const yScale = (svgHeight - padding * 2) / valueRange;

        // Create path for line
        let pathData = '';
        data.forEach((point, index) => {
            const x = padding + index * xScale;
            const y = svgHeight - padding - (point.value - minValue) * yScale;
            pathData += (index === 0 ? 'M' : 'L') + ` ${x} ${y}`;
        });

        // Draw area (if enabled)
        if (showArea) {
            const areaPath = pathData + ` L ${padding + (data.length - 1) * xScale} ${svgHeight - padding} L ${padding} ${svgHeight - padding} Z`;
            const area = document.createElementNS('http://www.w3.org/2000/svg', 'path');
            area.setAttribute('class', 'dashboard-trend-area');
            area.setAttribute('d', areaPath);
            area.setAttribute('fill', color);
            svg.appendChild(area);
        }

        // Draw line
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        line.setAttribute('class', 'dashboard-trend-line');
        line.setAttribute('d', pathData);
        line.setAttribute('stroke', color);
        line.setAttribute('fill', 'none');
        svg.appendChild(line);

        // Draw points
        data.forEach((point, index) => {
            const x = padding + index * xScale;
            const y = svgHeight - padding - (point.value - minValue) * yScale;

            const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
            circle.setAttribute('class', 'dashboard-trend-point');
            circle.setAttribute('cx', x);
            circle.setAttribute('cy', y);
            circle.setAttribute('r', 4);
            circle.setAttribute('fill', color);
            circle.setAttribute('stroke', '#ffffff');
            circle.setAttribute('data-value', point.value);
            circle.setAttribute('data-label', point.label || '');
            svg.appendChild(circle);
        });

        container.appendChild(svg);

        // Add tooltip on hover
        const points = svg.querySelectorAll('.dashboard-trend-point');
        points.forEach(point => {
            point.addEventListener('mouseenter', function(e) {
                const value = this.getAttribute('data-value');
                const label = this.getAttribute('data-label');
                
                // Create tooltip
                const tooltip = document.createElement('div');
                tooltip.className = 'dashboard-tooltip';
                tooltip.style.cssText = `
                    position: absolute;
                    background: rgba(0,0,0,0.9);
                    color: white;
                    padding: 8px 12px;
                    border-radius: 8px;
                    font-size: 12px;
                    pointer-events: none;
                    z-index: 1000;
                `;
                tooltip.textContent = `${label}: ${value}`;
                document.body.appendChild(tooltip);

                const rect = this.getBoundingClientRect();
                tooltip.style.left = (rect.left + rect.width / 2 - tooltip.offsetWidth / 2) + 'px';
                tooltip.style.top = (rect.top - tooltip.offsetHeight - 10) + 'px';

                this.addEventListener('mouseleave', function() {
                    tooltip.remove();
                }, { once: true });
            });
        });
    };

    // ============================================
    // Initialize Dashboard Charts
    // ============================================
    const initDashboardCharts = function() {
        // Find all chart containers
        const donutContainers = document.querySelectorAll('[data-chart="donut"]');
        const trendContainers = document.querySelectorAll('[data-chart="trend"]');

        // Initialize donut charts
        donutContainers.forEach(container => {
            try {
                const data = JSON.parse(container.getAttribute('data-chart-data') || '[]');
                const options = JSON.parse(container.getAttribute('data-chart-options') || '{}');
                createDonutChart(container, data, options);
            } catch (e) {
                console.error('Error creating donut chart:', e);
            }
        });

        // Initialize trend charts
        trendContainers.forEach(container => {
            try {
                const data = JSON.parse(container.getAttribute('data-chart-data') || '[]');
                const options = JSON.parse(container.getAttribute('data-chart-options') || '{}');
                createTrendChart(container, data, options);
            } catch (e) {
                console.error('Error creating trend chart:', e);
            }
        });
    };

    // ============================================
    // Add Dashboard Link to All Pages
    // ============================================
    const addDashboardLink = function() {
        // Check if already exists
        if (document.querySelector('.dashboard-link-container')) return;

        const container = document.createElement('div');
        container.className = 'dashboard-link-container';

        const link = document.createElement('a');
        link.className = 'dashboard-link-button';
        link.href = '/admin/';
        link.innerHTML = '<span>داشبورد</span>';

        container.appendChild(link);
        document.body.appendChild(container);
    };

    // ============================================
    // Initialize
    // ============================================
    const init = function() {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', init);
            return;
        }

        initDashboardCharts();
        addDashboardLink();

        // Re-initialize on dynamic content
        const observer = new MutationObserver(function() {
            initDashboardCharts();
        });

        const body = document.body;
        if (body) {
            observer.observe(body, { childList: true, subtree: true });
        }
    };

    // Export functions for global use
    window.DashboardCharts = {
        createDonutChart,
        createTrendChart,
        init: init
    };

    init();
})();

