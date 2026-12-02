
document.addEventListener("DOMContentLoaded", function () {
    const themeToggle = document.getElementById("themeToggle");
    const root = document.documentElement;

    function getSavedTheme() {
        try {
            return localStorage.getItem("fruitscan-theme") === "dark"
                ? "dark"
                : "light";
        } catch (error) {
            return "light";
        }
    }

    function applyTheme(theme) {
        const selectedTheme = theme === "dark" ? "dark" : "light";

        root.setAttribute("data-theme", selectedTheme);

        try {
            localStorage.setItem("fruitscan-theme", selectedTheme);
        } catch (error) {
            console.warn("Unable to save theme preference.");
        }

        if (themeToggle) {
            themeToggle.textContent =
                selectedTheme === "dark"
                    ? "☀️ Light Mode"
                    : "🌙 Dark Mode";

            themeToggle.setAttribute(
                "aria-label",
                selectedTheme === "dark"
                    ? "Switch to light mode"
                    : "Switch to dark mode"
            );
        }
    }

    applyTheme(getSavedTheme());

    if (themeToggle) {
        themeToggle.addEventListener("click", function () {
            const currentTheme = root.getAttribute("data-theme");

            const newTheme =
                currentTheme === "dark" ? "light" : "dark";

            applyTheme(newTheme);
        });
    }
});
