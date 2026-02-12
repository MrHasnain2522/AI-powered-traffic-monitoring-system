// Simple dashboard refresh animation
document.addEventListener("DOMContentLoaded", () => {
    const refreshBtn = document.getElementById("refresh-dashboard");
    if (refreshBtn) {
        refreshBtn.addEventListener("click", () => {
            refreshBtn.innerText = "Refreshing...";
            setTimeout(() => {
                refreshBtn.innerText = "🔄 Refresh Dashboard";
            }, 1500);
        });
    }

    // Smooth fade-in animation for results
    const results = document.querySelectorAll(".result-box");
    results.forEach((box) => {
        box.style.opacity = 0;
        setTimeout(() => {
            box.style.transition = "opacity 1s";
            box.style.opacity = 1;
        }, 500);
    });
});
