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

const myPlantsPage = document.querySelector("#my-plants-page");

if (myPlantsPage) {
    const loadingState = document.querySelector("#plants-loading");
    const emptyState = document.querySelector("#plants-empty");
    const errorState = document.querySelector("#plants-error");
    const resultsState = document.querySelector("#plants-results");
    const plantList = document.querySelector("#plant-list");
    const retryButton = document.querySelector("#plants-retry");
    const apiUrl = myPlantsPage.dataset.apiUrl;
    const detailsUrl = myPlantsPage.dataset.detailsUrl;

    function showPlantsState(state) {
        loadingState.hidden = state !== "loading";
        emptyState.hidden = state !== "empty";
        errorState.hidden = state !== "error";
        resultsState.hidden = state !== "results";
        myPlantsPage.setAttribute("aria-busy", String(state === "loading"));
    }

    function createPlantCard(plant) {
        const card = document.createElement("article");
        card.className = "plant-card";

        const imagePlaceholder = document.createElement("div");
        imagePlaceholder.className = "plant-image-placeholder";
        imagePlaceholder.setAttribute("role", "img");
        imagePlaceholder.setAttribute("aria-label", "لا تتوفر صورة للنبتة");
        imagePlaceholder.textContent = "🌱";
        card.append(imagePlaceholder);

        const content = document.createElement("div");
        content.className = "plant-card-content";

        const title = document.createElement("h2");
        const detailsLink = document.createElement("a");
        const plantId = Number(plant.id);
        if (!Number.isSafeInteger(plantId) || plantId < 1) {
            throw new Error("Invalid plant record.");
        }
        detailsLink.href = `${detailsUrl}/${plantId}`;
        detailsLink.textContent = String(plant.name ?? "");
        title.append(detailsLink);
        content.append(title);

        const registeredAt = document.createElement("p");
        registeredAt.className = "plant-meta";
        registeredAt.textContent = `تاريخ التسجيل: ${String(
            plant.registered_at_display ?? "تاريخ التسجيل غير متاح"
        )}`;
        content.append(registeredAt);

        if (plant.notes) {
            const notes = document.createElement("p");
            notes.className = "plant-notes";
            notes.textContent = String(plant.notes);
            content.append(notes);
        }

        const detailsAction = document.createElement("a");
        detailsAction.className = "text-link";
        detailsAction.href = detailsLink.href;
        detailsAction.textContent = "عرض التفاصيل";
        content.append(detailsAction);
        card.append(content);
        return card;
    }

    async function loadPlants() {
        showPlantsState("loading");
        plantList.replaceChildren();

        try {
            const response = await fetch(apiUrl, {
                headers: { Accept: "application/json" },
            });
            if (!response.ok) {
                throw new Error("Plant retrieval failed.");
            }

            const data = await response.json();
            if (!Array.isArray(data.plants)) {
                throw new Error("Invalid plant response.");
            }

            if (data.plants.length === 0) {
                showPlantsState("empty");
                return;
            }

            const cards = data.plants.map(createPlantCard);
            plantList.replaceChildren(...cards);
            showPlantsState("results");
        } catch (error) {
            showPlantsState("error");
        }
    }

    retryButton.addEventListener("click", loadPlants);
    loadPlants();
}
