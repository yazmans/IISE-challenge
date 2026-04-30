/**
 * Dashboard Charts - Chart.js Implementation
 * Renders all dashboard visualizations
 */

// Brand colors
const colors = {
    primary: '#14337d',
    accent: '#ef9131',
    success: '#28a745',
    warning: '#ffc107',
    danger: '#dc3545',
    gold: '#FFD700',
    silver: '#C0C0C0',
    bronze: '#CD7F32'
};

// Chart.js defaults
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.color = '#495057';

// ============================================================================
// 1. TOP DRIVERS CHART (Horizontal Bar)
// ============================================================================
const topDriversCtx = document.getElementById('topDriversChart');
if (topDriversCtx && dashboardData.topDrivers) {
    new Chart(topDriversCtx, {
        type: 'bar',
        data: {
            labels: dashboardData.topDrivers.map(d => d.nombre.split(' ').slice(0, 2).join(' ')),
            datasets: [{
                label: 'Eficiencia (L/100km)',
                data: dashboardData.topDrivers.map(d => d.avg_fuel_efficiency),
                backgroundColor: colors.success,
                borderColor: colors.success,
                borderWidth: 0,
                borderRadius: 6
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Eficiencia: ${context.parsed.x.toFixed(2)} L/100km`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: '#f1f3f5' },
                    title: {
                        display: true,
                        text: 'Litros por 100 km',
                        font: { weight: 600 }
                    }
                },
                y: {
                    grid: { display: false }
                }
            }
        }
    });
}

// ============================================================================
// 2. LEAGUE DISTRIBUTION (Donut Chart)
// ============================================================================
const leagueCtx = document.getElementById('leagueChart');
if (leagueCtx && dashboardData.leagueDist) {
    new Chart(leagueCtx, {
        type: 'doughnut',
        data: {
            labels: ['Oro', 'Plata', 'Bronce'],
            datasets: [{
                data: [
                    dashboardData.leagueDist.Oro || 0,
                    dashboardData.leagueDist.Plata || 0,
                    dashboardData.leagueDist.Bronce || 0
                ],
                backgroundColor: [colors.gold, colors.silver, colors.bronze],
                borderWidth: 3,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: { size: 13, weight: 600 }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const pct = ((context.parsed / total) * 100).toFixed(1);
                            return `${context.label}: ${context.parsed} (${pct}%)`;
                        }
                    }
                }
            }
        }
    });
}

// ============================================================================
// 3. LEADERBOARD (Horizontal Bar)
// ============================================================================
const leaderboardCtx = document.getElementById('leaderboardChart');
if (leaderboardCtx && dashboardData.leaderboard) {
    const top15 = dashboardData.leaderboard.slice(0, 15);

    // Determine color based on league
    const getLeagueColor = (points) => {
        const allPoints = dashboardData.leaderboard.map(d => d.total_points);
        allPoints.sort((a, b) => b - a);
        const goldCutoff = Math.floor(allPoints.length * 0.25);
        const silverCutoff = Math.floor(allPoints.length * 0.50);
        const rank = allPoints.indexOf(points);

        if (rank < goldCutoff) return colors.gold;
        if (rank < silverCutoff) return colors.silver;
        return colors.bronze;
    };

    new Chart(leaderboardCtx, {
        type: 'bar',
        data: {
            labels: top15.map(d => d.nombre.split(' ').slice(0, 2).join(' ')),
            datasets: [{
                label: 'Puntos Totales',
                data: top15.map(d => d.total_points),
                backgroundColor: top15.map(d => getLeagueColor(d.total_points)),
                borderRadius: 6,
                borderWidth: 0
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Puntos: ${context.parsed.x}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: '#f1f3f5' }
                },
                y: {
                    grid: { display: false }
                }
            }
        }
    });
}

// ============================================================================
// 4. INSPECTION STATUS (Donut Chart)
// ============================================================================
const inspectionCtx = document.getElementById('inspectionChart');
if (inspectionCtx && dashboardData.inspectionStatus) {
    new Chart(inspectionCtx, {
        type: 'doughnut',
        data: {
            labels: ['Bueno', 'Requiere Atención', 'Crítico'],
            datasets: [{
                data: [
                    dashboardData.inspectionStatus.Bueno || 0,
                    dashboardData.inspectionStatus['Requiere Atención'] || 0,
                    dashboardData.inspectionStatus['Crítico'] || 0
                ],
                backgroundColor: [colors.success, colors.warning, colors.danger],
                borderWidth: 3,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: { size: 13, weight: 600 }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const pct = ((context.parsed / total) * 100).toFixed(1);
                            return `${context.label}: ${context.parsed} (${pct}%)`;
                        }
                    }
                }
            }
        }
    });
}
