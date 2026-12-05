(function () {
  "use strict";

  document.querySelectorAll(".toggle-pass").forEach(function (button) {
    button.addEventListener("click", function () {
      const input = document.getElementById(button.dataset.target);

      if (!input) return;

      const willShow = input.type === "password";

      input.type = willShow ? "text" : "password";

      button.setAttribute(
        "aria-label",
        willShow ? "Hide password" : "Show password"
      );

      button.querySelector("span").textContent = willShow ? "◉" : "○";
    });
  });

  const form = document.getElementById("loginForm");
  const button = document.getElementById("loginButton");

  let submitted = false;

  if (form && button) {
    form.addEventListener("submit", function (event) {
      if (submitted) {
        event.preventDefault();
        return;
      }

      if (!form.checkValidity()) return;

      submitted = true;

      button.classList.add("loading");
      button.querySelector(".button-text").textContent = "Signing in…";
      button.setAttribute("aria-disabled", "true");
    });
  }

  document
    .querySelectorAll("input:not([type=checkbox])")
    .forEach(function (input) {
      input.addEventListener("input", function () {
        input.classList.remove("input-error");
      });
    });
}());