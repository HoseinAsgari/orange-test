// A simple object to store chart instances to prevent duplicates
window.chartInstances = {};

window.chartInterop = {
    createScatterPlot: (canvasId, data, xLabel, yLabel) => {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;

        // If a chart already exists on this canvas, destroy it before creating a new one
        if (window.chartInstances[canvasId]) {
            window.chartInstances[canvasId].destroy();
        }

        const ctx = canvas.getContext('2d');

        const chart = new Chart(ctx, {
            type: 'scatter',
            data: {
                datasets: [{
                    label: `${yLabel} vs ${xLabel}`,
                    data: data, // Blazor sends data in {x: value, y: value} format
                    backgroundColor: 'rgba(233, 69, 96, 0.7)',
                    borderColor: 'rgba(233, 69, 96, 1)',
                    pointRadius: 5,
                    pointHoverRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#e0e0e0', // primary-text color
                            font: {
                                size: 14
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: xLabel,
                            color: '#e0e0e0',
                            font: { size: 16 }
                        },
                        ticks: { color: '#a0a0a0' }, // secondary-text
                        grid: { color: 'rgba(255, 255, 255, 0.1)' }
                    },
                    y: {
                        title: {
                            display: true,
                            text: yLabel,
                            color: '#e0e0e0',
                            font: { size: 16 }
                        },
                        ticks: { color: '#a0a0a0' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' }
                    }
                }
            }
        });

        // Store the new chart instance
        window.chartInstances[canvasId] = chart;
    },
    createRegressionPlot: (canvasId, scatterData, lineData, xLabel, yLabel) => {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;

        if (window.chartInstances[canvasId]) {
            window.chartInstances[canvasId].destroy();
        }

        const ctx = canvas.getContext('2d');

        const chart = new Chart(ctx, {
            type: 'scatter', // نوع اصلی نمودار
            data: {
                datasets: [
                    {
                        label: 'Data Points',
                        data: scatterData,
                        backgroundColor: 'rgba(233, 69, 96, 0.7)', // Accent color for points
                    },
                    {
                        label: 'Regression Line',
                        data: lineData,
                        type: 'line', // این دیتاست به صورت خطی نمایش داده می‌شود
                        fill: false,
                        borderColor: 'rgba(29, 233, 182, 1)', // A nice teal/green color for the line
                        borderWidth: 3,
                        pointRadius: 0, // No points on the line itself
                        tension: 0.1
                    }
                ]
            },
            options: {
                // ... (همان options مربوط به نمودار قبلی را کپی کنید) ...
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { labels: { color: '#e0e0e0', font: { size: 14 } } }
                },
                scales: {
                    x: {
                        title: { display: true, text: xLabel, color: '#e0e0e0', font: { size: 16 } },
                        ticks: { color: '#a0a0a0' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' }
                    },
                    y: {
                        title: { display: true, text: yLabel, color: '#e0e0e0', font: { size: 16 } },
                        ticks: { color: '#a0a0a0' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' }
                    }
                }
            }
        });

        window.chartInstances[canvasId] = chart;
    }

};