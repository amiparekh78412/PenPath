
/* =========================================
   PENPATH SIDEBAR
========================================= */

const sidebarToggle = document.getElementById("sidebarToggle");
const sidebar = document.getElementById("sidebar");

if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener("click", () => {
        sidebar.classList.toggle("show");
    });
}


/* =========================================
   PENPATH THEME MANAGEMENT
========================================= */

const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const themeLabel = document.getElementById("themeLabel");

function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);

    if (themeIcon && themeLabel) {
        if (theme === "dark") {
            themeIcon.className = "bi bi-sun";
            themeLabel.textContent = "Light Theme";
        } else {
            themeIcon.className = "bi bi-moon-stars";
            themeLabel.textContent = "Dark Theme";
        }
    }
}

// Load saved theme
let savedTheme = "dark";

try {
    savedTheme = localStorage.getItem("penpath-theme") || "dark";
} catch (error) {
    savedTheme = "dark";
}

applyTheme(savedTheme);

// Switch theme
if (themeToggle) {
    themeToggle.addEventListener("click", () => {

        const currentTheme =
            document.documentElement.getAttribute("data-theme") || "dark";

        const newTheme =
            currentTheme === "dark" ? "light" : "dark";

        applyTheme(newTheme);

        try {
            localStorage.setItem("penpath-theme", newTheme);
        } catch (error) {
            console.warn("Could not save theme preference.");
        }
    });
}
