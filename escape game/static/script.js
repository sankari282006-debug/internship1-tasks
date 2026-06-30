// ===============================
// Galaxy Escape Room
// script.js
// ===============================

document.addEventListener("DOMContentLoaded", function () {

    // --------------------------
    // Theme Toggle
    // --------------------------

    const themeBtn = document.getElementById("theme-btn");

    if (localStorage.getItem("theme") === "light") {
        document.body.classList.add("light");
    }
    // --------------------------
// Live Timer
// --------------------------

const timer = document.getElementById("timer");

if (timer) {

    let minutes = Number(timer.dataset.mins);

    let seconds = Number(timer.dataset.secs);

    setInterval(function () {

        seconds++;

        if (seconds >= 60) {

            minutes++;
            seconds = 0;

        }

        const m = String(minutes).padStart(2, "0");

        const s = String(seconds).padStart(2, "0");

        timer.textContent = `${m}:${s}`;

    }, 1000);

}

    if (themeBtn) {

        themeBtn.addEventListener("click", function () {

            document.body.classList.toggle("light");

            if (document.body.classList.contains("light")) {
                localStorage.setItem("theme", "light");
            } else {
                localStorage.setItem("theme", "dark");
            }

        });

    }

    // --------------------------
    // Progress Bar
    // --------------------------

    const progressBar = document.getElementById("progress-bar");

    if (progressBar) {

        const level = Number(progressBar.dataset.level);
        const total = Number(progressBar.dataset.total);

        const percent = (level / total) * 100;

        progressBar.style.width = percent + "%";
    }

    // --------------------------
    // Wrong Answer Animation
    // --------------------------

    const wrongCard = document.querySelector(".wrong");

    if (wrongCard) {

        wrongCard.animate([
            { transform: "translateX(-10px)" },
            { transform: "translateX(10px)" },
            { transform: "translateX(-10px)" },
            { transform: "translateX(10px)" },
            { transform: "translateX(0)" }
        ], {
            duration: 500
        });

    }

    // --------------------------
    // Success Animation
    // --------------------------

    const success = document.querySelector(".success");

    if (success) {

        success.animate([
            { transform: "scale(.9)" },
            { transform: "scale(1.03)" },
            { transform: "scale(1)" }
        ], {
            duration: 700
        });

    }

    // --------------------------
    // Confetti
    // --------------------------

    const complete = document.querySelector(".complete");

    if (complete) {

        for (let i = 0; i < 40; i++) {

            const piece = document.createElement("span");

            piece.className = "confetti";

            piece.style.left = Math.random() * 100 + "%";

            piece.style.animationDelay = Math.random() * 2 + "s";

            complete.appendChild(piece);

        }

    }

    console.log(" Galaxy Escape Room Loaded");

});