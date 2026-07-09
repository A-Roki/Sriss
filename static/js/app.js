// SwissSecAgent — Dashboard interactions
document.addEventListener('DOMContentLoaded', () => {

    // --- Sidebar active link ---
    const currentPath = window.location.pathname;
    document.querySelectorAll('.sidebar-nav a').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

    // --- Animate stat numbers ---
    document.querySelectorAll('.stat-value[data-count]').forEach(el => {
        const target = parseInt(el.getAttribute('data-count'));
        if (isNaN(target)) return;
        let current = 0;
        const duration = 1200;
        const step = Math.max(1, Math.floor(target / (duration / 20)));
        const timer = setInterval(() => {
            current += step;
            if (current >= target) { current = target; clearInterval(timer); }
            el.textContent = current.toLocaleString();
        }, 20);
    });

    // --- Clock in header ---
    const clock = document.getElementById('header-clock');
    if (clock) {
        setInterval(() => {
            clock.textContent = new Date().toLocaleString('zh-CN');
        }, 1000);
    }

});
