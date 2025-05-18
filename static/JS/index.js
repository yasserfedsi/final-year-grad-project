import { initializeApp } from "https://www.gstatic.com/firebasejs/9.22.2/firebase-app.js";
import {
  getAuth,
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
} from "https://www.gstatic.com/firebasejs/9.22.2/firebase-auth.js";

import { loadFirebaseConfig } from "./config/firebase.config.js";

let auth;

loadFirebaseConfig()
  .then((config) => {
    const app = initializeApp(config);
    auth = getAuth(app);
    setupFormValidations(); // Init after Firebase is ready
  })
  .catch((err) => {
    console.error("Firebase config failed:", err);
  });

// DOM Elements
const signUpButton = document.getElementById("signUp");
const signInButton = document.getElementById("signIn");
const container = document.getElementById("container");

signUpButton.addEventListener("click", () => {
  container.classList.add("right-panel-active");
  resetForm("signinForm");
});

signInButton.addEventListener("click", () => {
  container.classList.remove("right-panel-active");
  resetForm("signupForm");
});

// Validation helpers
function validateEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
}

function validatePassword(password) {
  return (
    password.length >= 6 &&
    /[0-9]/.test(password) &&
    /[!@#$%^&*]/.test(password)
  );
}

function showError(input, errorElement) {
  input.classList.add("error-input");
  errorElement.style.visibility = "visible";
}

function hideError(input, errorElement) {
  input.classList.remove("error-input");
  errorElement.style.visibility = "hidden";
}

function resetForm(formId) {
  const form = document.getElementById(formId);
  form.reset();
  const inputs = form.querySelectorAll("input");
  const errors = form.querySelectorAll(".error");
  inputs.forEach((input) => input.classList.remove("error-input"));
  errors.forEach((error) => (error.style.visibility = "hidden"));
}

function setupInputValidation(inputId, errorId, validationFn) {
  const input = document.getElementById(inputId);
  const errorElement = document.getElementById(errorId);

  input.addEventListener("input", () =>
    validateField(input, errorElement, validationFn)
  );
  input.addEventListener("blur", () => {
    if (input.value) validateField(input, errorElement, validationFn);
  });

  return { input, errorElement };
}

function validateField(input, errorElement, validationFn) {
  const isValid = validationFn(input.value);
  if (input.value && !isValid) {
    showError(input, errorElement);
    return false;
  } else {
    hideError(input, errorElement);
    return true;
  }
}

function setupFormValidations() {
  const nameValidation = setupInputValidation(
    "signupName",
    "signupNameError",
    (value) => value.trim().length >= 2
  );
  const signupEmailValidation = setupInputValidation(
    "signupEmail",
    "signupEmailError",
    validateEmail
  );
  const signupPasswordValidation = setupInputValidation(
    "signupPassword",
    "signupPasswordError",
    validatePassword
  );
  const signinEmailValidation = setupInputValidation(
    "signinEmail",
    "signinEmailError",
    validateEmail
  );
  const signinPasswordValidation = setupInputValidation(
    "signinPassword",
    "signinPasswordError",
    (value) => value.trim().length > 0
  );

  document
    .getElementById("signupForm")
    .addEventListener("submit", function (event) {
      event.preventDefault();

      const nameValid = validateField(
        nameValidation.input,
        nameValidation.errorElement,
        (value) => value.trim().length >= 2
      );
      const emailValid = validateField(
        signupEmailValidation.input,
        signupEmailValidation.errorElement,
        validateEmail
      );
      const passwordValid = validateField(
        signupPasswordValidation.input,
        signupPasswordValidation.errorElement,
        validatePassword
      );

      if (nameValid && emailValid && passwordValid) {
        createUserWithEmailAndPassword(
          auth,
          signupEmailValidation.input.value,
          signupPasswordValidation.input.value
        )
          .then(() => {
            alert("Signup successful!");
            resetForm("signupForm");
            container.classList.remove("right-panel-active");
          })
          .catch((error) => {
            alert("Signup failed: " + error.message);
          });
      }
    });

  document
    .getElementById("signinForm")
    .addEventListener("submit", function (event) {
      event.preventDefault();

      const emailValid = validateField(
        signinEmailValidation.input,
        signinEmailValidation.errorElement,
        validateEmail
      );
      const passwordValid = validateField(
        signinPasswordValidation.input,
        signinPasswordValidation.errorElement,
        (value) => value.trim().length > 0
      );

      if (emailValid && passwordValid) {
        signInWithEmailAndPassword(
          auth,
          signinEmailValidation.input.value,
          signinPasswordValidation.input.value
        )
          .then((userCredential) => {
            return userCredential.user;
          })
          .then(() => {
            return fetch("/verify_token", {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
              },
              body: JSON.stringify({ idToken }),
            });
          })
          .then((res) => res.json())
          .then((data) => {
            if (data.status === "success") {
              window.location.href = "/camera";
            } else {
              alert("Token verification failed");
            }
          })
          .catch((err) => {
            alert("Login failed: " + err.message);
          });
      }
    });
}
