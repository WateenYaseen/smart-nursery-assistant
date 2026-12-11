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
        let cardImage = imagePlaceholder;
        if (typeof plant.image_url === "string" && plant.image_url.startsWith("/uploads/")) {
            const image = document.createElement("img");
            image.className = "plant-image";
            image.src = plant.image_url;
            image.alt = `صورة ${String(plant.name ?? "النبتة")}`;
            image.addEventListener("error", () => image.replaceWith(imagePlaceholder), { once: true });
            cardImage = image;
        }
        card.append(cardImage);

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

function connectImagePicker(inputId, previewId, errorId, requireForSubmit) {
    const input = document.getElementById(inputId);
    const preview = document.getElementById(previewId);
    const error = document.getElementById(errorId);
    if (!input || !preview || !error) return;

    let previewUrl = null;
    function clearPreview() {
        if (previewUrl) URL.revokeObjectURL(previewUrl);
        previewUrl = null;
        preview.replaceChildren();
        preview.hidden = true;
    }

    input.addEventListener("change", () => {
        clearPreview();
        error.hidden = true;
        error.textContent = "";
        const file = input.files?.[0];
        if (!file) return;
        if (file.type && !new Set(["image/jpeg", "image/png", "image/webp"]).has(file.type)) {
            input.value = "";
            error.textContent = "اختر صورة بصيغة JPEG أو PNG أو WebP.";
            error.hidden = false;
            return;
        }
        if (file.size > 5 * 1024 * 1024) {
            input.value = "";
            error.textContent = "يجب ألا يتجاوز حجم الصورة 5 ميغابايت.";
            error.hidden = false;
            return;
        }
        previewUrl = URL.createObjectURL(file);
        const image = document.createElement("img");
        image.src = previewUrl;
        image.alt = "معاينة الصورة المحددة";
        const remove = document.createElement("button");
        remove.type = "button";
        remove.className = "button button-secondary";
        remove.textContent = "إزالة الاختيار";
        remove.addEventListener("click", () => {
            input.value = "";
            clearPreview();
        });
        preview.append(image, remove);
        preview.hidden = false;
    });

    const form = input.form;
    if (!form) return;
    const submitButton = form.querySelector('button[type="submit"]');
    form.addEventListener("submit", (event) => {
        const staged = form.dataset.hasStaged === "true";
        if (requireForSubmit && !input.files?.length && !staged) {
            event.preventDefault();
            error.textContent = "يرجى اختيار صورة قبل الإرسال.";
            error.hidden = false;
            input.focus();
            return;
        }
        if (submitButton?.disabled) {
            event.preventDefault();
            return;
        }
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "جارٍ حفظ الصورة...";
        }
        form.setAttribute("aria-busy", "true");
    }, true);
}

connectImagePicker("plant-image", "plant-image-preview", "plant-image-error", false);
connectImagePicker("inspection-image", "inspection-image-preview", "inspection-image-error", true);

const saveInspectionForm = document.querySelector("#save-inspection-form");
if (saveInspectionForm) {
    let saveStarted = false;
    const saveButton = saveInspectionForm.querySelector('button[type="submit"]');
    saveInspectionForm.addEventListener("submit", (event) => {
        if (saveStarted) {
            event.preventDefault();
            return;
        }
        saveStarted = true;
        saveInspectionForm.setAttribute("aria-busy", "true");
        if (saveButton) {
            saveButton.disabled = true;
            saveButton.textContent = "جارٍ حفظ النتيجة التجريبية...";
        }
    });
}

const plantDetailsImage = document.querySelector("#plant-details-image");
if (plantDetailsImage) {
    plantDetailsImage.addEventListener("error", () => {
        const placeholder = document.createElement("div");
        placeholder.className = "plant-image-placeholder";
        placeholder.setAttribute("role", "img");
        placeholder.setAttribute("aria-label", "لا تتوفر صورة للنبتة");
        placeholder.textContent = "🌱";
        plantDetailsImage.replaceWith(placeholder);
    }, { once: true });
}

const assistantPage = document.querySelector("#assistant-page");
if (assistantPage) {
    const form = document.querySelector("#assistant-form");
    const input = document.querySelector("#assistant-input");
    const sendButton = document.querySelector("#assistant-send");
    const messages = document.querySelector("#assistant-messages");
    const emptyState = document.querySelector("#assistant-empty");
    const historyList = document.querySelector("#assistant-conversation-list");
    const historyEmpty = document.querySelector("#assistant-history-empty");
    const loadingState = document.querySelector("#assistant-loading");
    const errorState = document.querySelector("#assistant-error");
    let requestPending = false;

    function appendAssistantMessage(message) {
        const article = document.createElement("article");
        article.className = `chat-message chat-message-${message.role}`;

        const heading = document.createElement("h2");
        heading.textContent = message.role === "user" ? "أنت" : "رد Demo/Test";
        const body = document.createElement("p");
        body.textContent = String(message.content ?? "");
        article.append(heading, body);
        messages.append(article);
    }

    function updateConversationHistory(conversationId, firstMessage) {
        let link = Array.from(historyList.querySelectorAll("[data-conversation-id]"))
            .find((item) => item.dataset.conversationId === conversationId);
        if (!link) {
            link = document.createElement("a");
            link.className = "assistant-conversation-link";
            link.dataset.conversationId = conversationId;
            const title = document.createElement("span");
            title.className = "assistant-conversation-title";
            const context = document.createElement("span");
            context.className = "assistant-conversation-context";
            link.append(title, context);
        }

        const titleText = assistantPage.dataset.conversationTitle || firstMessage;
        const normalizedTitle = titleText.replace(/\s+/g, " ").trim();
        link.querySelector(".assistant-conversation-title").textContent =
            normalizedTitle.length > 64 ? `${normalizedTitle.slice(0, 63).trimEnd()}…` : normalizedTitle;
        const plantName = assistantPage.dataset.plantName;
        link.querySelector(".assistant-conversation-context").textContent = plantName
            ? `نبتة: ${plantName}`
            : "محادثة عامة";
        link.href = `${window.location.pathname}?conversation_id=${encodeURIComponent(conversationId)}`;

        historyList.querySelectorAll(".is-current").forEach((item) => {
            item.classList.remove("is-current");
            item.removeAttribute("aria-current");
        });
        link.classList.add("is-current");
        link.setAttribute("aria-current", "page");
        historyList.prepend(link);
        historyList.hidden = false;
        historyEmpty.hidden = true;
    }

    document.querySelectorAll(".assistant-example").forEach((button) => {
        button.addEventListener("click", () => {
            input.value = button.dataset.example ?? "";
            input.focus();
        });
    });

    if (form && input && sendButton && messages && emptyState && historyList && historyEmpty && loadingState && errorState) {
        form.addEventListener("submit", async (event) => {
            event.preventDefault();
            if (requestPending || !input.value.trim()) return;

            requestPending = true;
            assistantPage.setAttribute("aria-busy", "true");
            loadingState.hidden = false;
            errorState.hidden = true;
            errorState.textContent = "";
            sendButton.disabled = true;
            input.disabled = true;

            try {
                const response = await fetch(assistantPage.dataset.sendUrl, {
                    method: "POST",
                    headers: { "Content-Type": "application/json", Accept: "application/json" },
                    body: JSON.stringify({
                        content: input.value,
                        conversation_id: assistantPage.dataset.conversationId || null,
                        plant_id: assistantPage.dataset.plantId
                            ? Number(assistantPage.dataset.plantId)
                            : null,
                    }),
                });
                const data = await response.json();
                if (!response.ok) {
                    throw new Error(data.error || "تعذر إرسال الرسالة. حاول مرة أخرى.");
                }

                const firstMessage = input.value.trim();
                assistantPage.dataset.conversationId = data.conversation_id;
                if (!assistantPage.dataset.conversationTitle) {
                    assistantPage.dataset.conversationTitle = firstMessage;
                }
                for (const message of data.messages) appendAssistantMessage(message);
                updateConversationHistory(data.conversation_id, firstMessage);
                emptyState.hidden = true;
                input.value = "";

                const conversationUrl = new URL(window.location.href);
                conversationUrl.searchParams.set("conversation_id", data.conversation_id);
                conversationUrl.searchParams.delete("plant_id");
                window.history.replaceState({}, "", conversationUrl);
                messages.lastElementChild?.scrollIntoView({ block: "nearest" });
            } catch (error) {
                errorState.textContent = error instanceof Error
                    ? error.message
                    : "تعذر إرسال الرسالة. حاول مرة أخرى.";
                errorState.hidden = false;
            } finally {
                requestPending = false;
                assistantPage.setAttribute("aria-busy", "false");
                loadingState.hidden = true;
                sendButton.disabled = false;
                input.disabled = false;
            }
        });
    }
}

const careActionForm = document.querySelector("#care-action-form");
if (careActionForm) {
    let submissionStarted = false;
    const submitButton = careActionForm.querySelector('button[type="submit"]');
    careActionForm.addEventListener("submit", (event) => {
        if (submissionStarted) {
            event.preventDefault();
            return;
        }

        submissionStarted = true;
        careActionForm.setAttribute("aria-busy", "true");
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "جارٍ حفظ إجراء العناية...";
        }
    });
}
