document.addEventListener("DOMContentLoaded", () => {
  const forms = document.querySelectorAll("form");

  forms.forEach((form) => {
    form.addEventListener("submit", () => {
      const submitBtn = form.querySelector("button[type='submit']");
      if (!submitBtn) {
        return;
      }

      submitBtn.disabled = true;
      submitBtn.classList.add("is-loading");
      const loadingText = submitBtn.getAttribute("data-loading-text");
      if (loadingText) {
        submitBtn.dataset.originalText = submitBtn.textContent;
        submitBtn.textContent = loadingText;
      }
    });
  });

  const cards = document.querySelectorAll(".card");
  cards.forEach((card, idx) => {
    card.style.animationDelay = `${Math.min(idx * 40, 200)}ms`;
  });
});
