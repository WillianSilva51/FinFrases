const hamburger = document.getElementById("header-classic-collapse");
const menu = document.getElementById("header-classic");
const openIcon = document.getElementById("header-classic-open");
const closeIcon = document.getElementById("header-classic-close")

export function toggleMenu() {
    if (!hamburger || !menu || !openIcon || !closeIcon) {
        console.error("Hamburger menu elements not found.");
        return;
    }

    hamburger.addEventListener("click", () => {
        hamburger.toggleAttribute("aria-expanded");
        menu.classList.toggle("hidden");
        openIcon.toggleAttribute("hidden");
        closeIcon.toggleAttribute("hidden");
    });
}