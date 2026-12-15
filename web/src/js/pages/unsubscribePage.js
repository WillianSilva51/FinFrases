import { SubscriberService } from "../api/subscriberService.js";

const unsubscribeTokenInput = document.getElementById("unsubscribe-token");
const unsubscribeForm = document.getElementById("unsubscribe-form");

export function init() {
    setupUnsubscribeToken();

    unsubscribeForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        await handleUnsubscribe();
    });
}

function setupUnsubscribeToken() {
    const urlParams = new URLSearchParams(window.location.search);
    const unsubscribeToken = urlParams.get("unsubscribe_token");

    if (unsubscribeToken) {
        unsubscribeTokenInput.value = unsubscribeToken;
    }
}

async function handleUnsubscribe() {
    const unsubscribeToken = unsubscribeTokenInput.value;

    if (!unsubscribeToken) {
        alert("Token de cancelamento de inscrição ausente.");
        return;
    }

    await SubscriberService.unsubscribeSubscriber(unsubscribeToken)
        .then(() => {
            alert("Você foi desinscrito com sucesso!");
            window.location.href = "index.html";
        })
        .catch((error) => {
            console.error("Erro ao cancelar a inscrição:", error);
            alert("Ocorreu um erro ao tentar cancelar a inscrição. Por favor, tente novamente.");
        });
}