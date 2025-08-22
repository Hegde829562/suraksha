// Fetch rapid tips on homepage
document.addEventListener("DOMContentLoaded", () => {
  const tipsList = document.getElementById("rapid-tips");
  if (tipsList) {
    fetch("/api/tips").then(r => r.json()).then(tips => {
      tips.forEach(t => {
        const li = document.createElement("li");
        li.textContent = t;
        tipsList.appendChild(li);
      });
    });
  }

  // Simulator logic
  const result = document.getElementById("sim-result");
  document.querySelectorAll(".flag").forEach(btn => {
    btn.addEventListener("click", () => {
      const correct = btn.getAttribute("data-correct") === "true";
      if (result) {
        result.hidden = false;
        if (correct) {
          result.className = "notice ok";
          result.textContent = "Correct. Red flags spotted: urgency, suspicious link/QR, payment pressure.";
        } else {
          result.className = "notice bad";
          result.textContent = "Not safe. Re-check the sender, links, and requests (no OTP/UPI PIN sharing).";
        }
      }
    });
  });

  // Quiz logic
  const quizForm = document.getElementById("quiz-form");
  const quizResult = document.getElementById("quiz-result");
  if (quizForm) {
    quizForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const items = Array.from(document.querySelectorAll(".quiz-item"));
      let score = 0;
      items.forEach((li, idx) => {
        const answer = parseInt(li.dataset.answer, 10);
        const chosen = quizForm.querySelector(`input[name="q${idx}"]:checked`);
        if (chosen && parseInt(chosen.value, 10) === answer) score += 1;
      });
      const total = items.length;
      const persona = quizForm.querySelector('input[name="persona"]').value;

      quizResult.hidden = false;
      quizResult.className = "notice";
      quizResult.textContent = `You scored ${score}/${total}.`;
      try {
        await fetch("/api/score", {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify({ persona, score, total })
        });
      } catch (err) {
        console.warn("Score save failed (non-blocking).");
      }
    });
  }

  // Report flow
  const reportForm = document.getElementById("report-form");
  const nextSteps = document.getElementById("next-steps");
  if (reportForm) {
    reportForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const form = new FormData(reportForm);
      const payload = Object.fromEntries(form.entries());
      try {
        const res = await fetch("/api/report-scam", {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        nextSteps.hidden = false;
        nextSteps.innerHTML = `
          <h3>Recommended Next Steps</h3>
          <ol>${data.recommended_steps.map(s => `<li>${s}</li>`).join("")}</ol>
          <p class="muted">Keep evidence and file quickly—time matters for fund recall.</p>
        `;
      } catch (err) {
        nextSteps.hidden = false;
        nextSteps.innerHTML = `<p>Couldn’t load steps. Try again.</p>`;
      }
    });
  }
});
