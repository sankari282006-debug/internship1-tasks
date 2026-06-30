// ==============================
// Theme Toggle
// ==============================

function toggleTheme() {

    document.body.classList.toggle("light");

    if (document.body.classList.contains("light")) {

        localStorage.setItem("theme", "light");

    } else {

        localStorage.setItem("theme", "dark");

    }

}

// ==============================
// Load Saved Theme
// ==============================

window.onload = function () {

    let theme = localStorage.getItem("theme");

    if (theme === "light") {

        document.body.classList.add("light");

    }

};

// ==============================
// Welcome Message
// ==============================

console.log(" AI Study Planner Loaded Successfully!");

// ==============================
// Progress Animation
// ==============================

document.addEventListener("DOMContentLoaded", function () {

    const bars = document.querySelectorAll(".progress-bar");

    bars.forEach(bar => {

        let width = bar.style.width;

        bar.style.width = "0%";

        setTimeout(() => {

            bar.style.width = width;

        }, 300);

    });

});

// ==============================
// Delete Confirmation
// ==============================

function confirmDelete() {

    return confirm("Are you sure you want to delete this item?");

}

// ==============================
// Simple Confetti
// ==============================

function celebrate() {

    alert(" Congratulations! Great Job!");

}