const loginForm = document.querySelector("#login-form");

if (loginForm) {
    loginForm.addEventListener("submit", (event) => {
        event.preventDefault();
        window.location.assign(loginForm.dataset.nextUrl);
    });
}

const addPlantForm = document.querySelector("#add-plant-form");

if (addPlantForm) {
    let submissionStarted = false;
    const submitButton = addPlantForm.querySelector('button[type="submit"]');

    addPlantForm.addEventListener("submit", (event) => {
        if (submissionStarted) {
            event.preventDefault();
            return;
        }

        submissionStarted = true;
        addPlantForm.setAttribute("aria-busy", "true");

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "جارٍ الحفظ...";
        }
    });
}
