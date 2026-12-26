// ----------------------------------
// SCORE PROGRESS LINE CHART
// ----------------------------------

const scoreCanvas = document.getElementById("scoreChart");

if (scoreCanvas && typeof Chart !== "undefined") {

    new Chart(scoreCanvas, {

        type: "line",

        data: {
            labels: scoreLabels,

            datasets: [{
                label: "Quiz Percentage",
                data: scoreValues,
                borderWidth: 3,
                tension: 0.3,
                fill: false
            }]
        },

        options: {
            responsive: true,

            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: "Percentage"
                    }
                },

                x: {
                    title: {
                        display: true,
                        text: "Quiz Attempts"
                    }
                }
            }
        }
    });
}


// ----------------------------------
// DIFFICULTY-WISE BAR CHART
// ----------------------------------

const difficultyCanvas = document.getElementById("difficultyChart");

if (difficultyCanvas && typeof Chart !== "undefined") {

    new Chart(difficultyCanvas, {

        type: "bar",

        data: {
            labels: difficultyLabels,

            datasets: [{
                label: "Average Percentage",
                data: difficultyValues,
                borderWidth: 1
            }]
        },

        options: {
            responsive: true,

            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: "Average Percentage"
                    }
                },

                x: {
                    title: {
                        display: true,
                        text: "Difficulty Level"
                    }
                }
            }
        }
    });
}