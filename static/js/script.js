let currentQuizDifficulty = "Easy";
let quizTimerInterval = null;
let isSubmitting = false;


// ----------------------------------
// HTML ESCAPING FUNCTION
// ----------------------------------

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, function(char) {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[char];

    });

}


// ----------------------------------
// GENERATE QUIZ
// ----------------------------------

async function generateQuiz() {

    clearInterval(quizTimerInterval);

    isSubmitting = false;

    const topic = document.getElementById("topic").value.trim();
    const difficulty = document.getElementById("difficulty").value;
    const allowedDifficulties = ["Easy", "Medium", "Hard"];

if (!allowedDifficulties.includes(difficulty)) {
    result.textContent = "Please select a valid difficulty.";
    return;
}
    const number = document.getElementById("number").value;

    const result = document.getElementById("result");

   if (!topic) {
    result.textContent = "Please enter a quiz topic.";
    return;
}

if (topic.length > 100) {
    result.textContent = "Topic must not exceed 100 characters.";
    return;
}

   const questionCount = Number(number);

if (
    !Number.isInteger(questionCount) ||
    questionCount < 1 ||
    questionCount > 10
) {
    result.textContent = "Choose a whole number between 1 and 10.";
    return;
}

    result.textContent = "Generating quiz...";

    try {

        const response = await fetch("/generate_quiz", {

            method: "POST",

            headers: {
    "Content-Type": "application/json",
    "X-CSRFToken": document.querySelector(
        'meta[name="csrf-token"]'
    ).getAttribute("content")
},
            body: JSON.stringify({
                topic: topic,
                difficulty: difficulty,
                number: questionCount
            })

        });

        const data = await response.json();

        if (!response.ok || !Array.isArray(data.questions)) {

            result.textContent =
                data.error || "Unable to generate quiz.";

            return;
        }

        currentQuizDifficulty = data.difficulty;

        let html = `

            <h2>${escapeHTML(data.topic)} Quiz</h2>

            <h3>Difficulty: ${escapeHTML(data.difficulty)}</h3>

            <h3 id="timer">Time Left: Loading...</h3>

            <form id="quizForm">

        `;


        // DISPLAY QUESTIONS

        data.questions.forEach((q, index) => {

            html += `

                <div class="question-card">

                    <h3>
                        ${index + 1}. ${escapeHTML(q.question)}
                    </h3>

            `;

            // DISPLAY ALL OPTIONS

            q.options.forEach((option, optionIndex) => {

                html += `

                    <label>

                        <input
                            type="radio"
                            name="question${index}"
                            value="${escapeHTML(option)}"
                        >

                        ${escapeHTML(option)}

                    </label>

                `;

            });

            html += `</div>`;

        });


        html += `

                <button
                    type="button"
                    onclick="submitQuiz()"
                    class="submit-button">

                    Submit Quiz

                </button>

            </form>

        `;

        result.innerHTML = html;


        // START TIMER

        startQuizTimer(data.questions.length * 30);

    }

    catch (error) {

        console.error(error);

        result.textContent =
            "Something went wrong. Check the terminal.";

    }

}


// ----------------------------------
// COUNTDOWN TIMER
// ----------------------------------

function startQuizTimer(seconds) {

    clearInterval(quizTimerInterval);

    let timeLeft = seconds;

    const timerDisplay = document.getElementById("timer");

    if (!timerDisplay) return;


    function updateTimer() {

        const minutes = Math.floor(timeLeft / 60);

        const remainingSeconds = timeLeft % 60;

        timerDisplay.textContent =
            "Time Left: " +
            String(minutes).padStart(2, "0") +
            ":" +
            String(remainingSeconds).padStart(2, "0");

    }

    updateTimer();


    quizTimerInterval = setInterval(() => {

        timeLeft--;

        if (timeLeft <= 0) {

            clearInterval(quizTimerInterval);

            timerDisplay.textContent = "Time's Up!";

            submitQuiz();

            return;

        }

        updateTimer();

    }, 1000);

}


// ----------------------------------
// SUBMIT QUIZ
// ----------------------------------

async function submitQuiz() {

    if (isSubmitting) return;

    isSubmitting = true;

    clearInterval(quizTimerInterval);

    const result = document.getElementById("result");

    const answers = [];

    const questionCards =
        result.querySelectorAll(".question-card");


    // COLLECT ANSWERS

    questionCards.forEach((card, index) => {

        const selected = card.querySelector(
            'input[type="radio"]:checked'
        );

        answers[index] = selected ? selected.value : null;

    });


    // DISABLE SUBMIT BUTTONS

    const submitButton = document.querySelector(".submit-button");

    if (submitButton) {
        submitButton.disabled = true;
    }


    try {

        const response = await fetch("/submit_quiz", {

            method: "POST",

            headers: {
    "Content-Type": "application/json",
    "X-CSRFToken": document.querySelector(
        'meta[name="csrf-token"]'
    ).getAttribute("content")
},

            body: JSON.stringify({
                answers: answers
            })

        });

        const data = await response.json();

        if (!response.ok) {

            result.textContent =
                data.error || "Unable to submit quiz.";

            isSubmitting = false;

            return;

        }


        // DISPLAY SCORE

        let html = `

            <div class="score-card">

                <h2>Quiz Completed!</h2>

                <p class="score-number">
                    ${data.score}/${data.total}
                </p>

                <p class="percentage">
                    ${data.percentage}%
                </p>

                <p class="performance">
                    Next Difficulty:
                    ${escapeHTML(data.next_difficulty)}
                </p>

            </div>

            <h2>Answer Review</h2>

        `;


        // DISPLAY ANSWER REVIEW

        data.results.forEach((item, index) => {

            html += `

                <div class="question-card ${
                    item.is_correct ? "correct" : "incorrect"
                }">

                    <h3>
                        ${index + 1}. ${escapeHTML(item.question)}
                    </h3>

                    <p>
                        Your answer:
                        ${escapeHTML(item.selected ?? "Not answered")}
                    </p>

                    <p>
    Correct answer:
    ${escapeHTML(item.correct)}
</p>

<p class="answer-explanation">
    <strong>Explanation:</strong>
    ${escapeHTML(
        item.explanation || "Explanation is not available yet."
    )}
</p>

                    <p class="answer-status">
                        ${item.is_correct ? "Correct" : "Incorrect"}
                    </p>

                </div>

            `;

        });


        // NAVIGATION BUTTONS

        html += `

            <button onclick="location.reload()">
                Try Again
            </button>

            <button onclick="location.href='/dashboard'">
                View Dashboard
            </button>

            <button onclick="location.href='/quiz_history'">
                Quiz History
            </button>

            <button onclick="location.href='/analytics'">
                Performance Analytics
            </button>

        `;

        result.innerHTML = html;

    }

    catch (error) {

        console.error(error);

        result.textContent =
            "Submission failed. Try again.";

        isSubmitting = false;

    }

}