// ----------------------
// Elements
// ----------------------

const clock = document.getElementById("clock");
const day = document.getElementById("day");
const date = document.getElementById("date");

const timezone = document.getElementById("timezone");
const format = document.getElementById("format");
const themeButton = document.getElementById("themeButton");

let currentTheme = savedTheme;


// ----------------------
// Clock Function
// ----------------------

function updateClock() {

    const now = new Date();

    const options = {
        timeZone: timezone.value,
        weekday: "long",
        year: "numeric",
        month: "long",
        day: "numeric",
        hour: "numeric",
        minute: "2-digit",
        second: "2-digit",
        hour12: format.value === "12"
    };

    const formatter = new Intl.DateTimeFormat("en-US", options);

    const parts = formatter.formatToParts(now);

    let hour = "";
    let minute = "";
    let second = "";
    let period = "";

    let weekday = "";
    let month = "";
    let dayNum = "";
    let year = "";

    parts.forEach(part => {

        switch(part.type){

            case "hour":
                hour = part.value;
                break;

            case "minute":
                minute = part.value;
                break;

            case "second":
                second = part.value;
                break;

            case "dayPeriod":
                period = part.value;
                break;

            case "weekday":
                weekday = part.value;
                break;

            case "month":
                month = part.value;
                break;

            case "day":
                dayNum = part.value;
                break;

            case "year":
                year = part.value;
                break;
        }

    });

    if(format.value === "12"){
        clock.innerHTML = `${hour}:${minute}:${second} ${period}`;
    }
    else{
        clock.innerHTML = `${hour}:${minute}:${second}`;
    }

    day.innerHTML = weekday;
    date.innerHTML = `${dayNum} ${month} ${year}`;

}


// ----------------------
// Save Settings
// ----------------------

function saveSettings(){

    fetch("/save_settings",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            theme:currentTheme,

            time_format:format.value,

            timezone:timezone.value

        })

    });

}


// ----------------------
// Timezone Change
// ----------------------

timezone.addEventListener("change",()=>{

    updateClock();

    saveSettings();

});


// ----------------------
// Format Change
// ----------------------

format.addEventListener("change",()=>{

    updateClock();

    saveSettings();

});


// ----------------------
// Theme Button
// ----------------------

themeButton.addEventListener("click",()=>{

    if(currentTheme==="dark"){

        currentTheme="light";

        document.body.classList.remove("dark");

        document.body.classList.add("light");

        themeButton.innerHTML="☀️ Light Mode";

    }

    else{

        currentTheme="dark";

        document.body.classList.remove("light");

        document.body.classList.add("dark");

        themeButton.innerHTML="🌙 Dark Mode";

    }

    saveSettings();

});


// ----------------------
// Start Clock
// ----------------------

updateClock();

setInterval(updateClock,1000);