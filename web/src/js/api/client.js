import { API_URL, API_URL_QUOTES, API_URL_SUBSCRIBERS } from "../config/constants.js";
import { expirationMidnight } from "../utils/midnight.js";

const validEndpoints = { "today": getTodayQuote, "random": getRandomQuote, "all": getAllQuotes };
const URL_QUOTES = `${API_URL}${API_URL_QUOTES}`;
const URL_SUBSCRIBERS = `${API_URL}${API_URL_SUBSCRIBERS}`;

export async function request(endpoint, options = {}) {
    if (!validEndpoints[endpoint]) {
        throw new Error(`Invalid endpoint: ${endpoint}`);
    }

    return await validEndpoints[endpoint](options);
}

async function getQuote(endpoint = "", options = {}) {
    try {
        const urlRequest = `${URL_QUOTES}${endpoint ? `${endpoint}` : ''}?${new URLSearchParams(options).toString()}`;
        const response = await fetch(urlRequest);

        if (!response.ok) {
            throw new Error(`Falha ao buscar frase. Status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error(error);
    }
}

async function getTodayQuote() {
    const cached = localStorage.getItem("quote-today");

    if (cached) {
        const { data, expiresAt } = JSON.parse(cached);

        if (Date.now() < expiresAt) {
            return data;
        }

        localStorage.removeItem("quote-today");
    }

    const data = await getQuote("today");

    if (!data || (data?.items && data?.items.length > 0)) {
        throw new Error("Nenhuma frase encontrada para hoje.");
    }

    const expiresAt = expirationMidnight();

    localStorage.setItem("quote-today", JSON.stringify({ data, expiresAt }));

    return data;
}

async function getRandomQuote(options = {}) {
    return await getQuote("random", options);
}

async function getAllQuotes(options = {}) {
    return await getQuote("", options);
}

export async function createQuote(quote) {
    const response = await fetch(URL_QUOTES, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-API-KEY": sessionStorage.getItem("X-API-KEY") || "",
        },
        body: JSON.stringify(quote),
    });

    if (!response.ok) {
        throw new Error(`Falha ao criar frase. Status: ${response.status}`);
    }

    return await response.json();
}

export async function updateQuote(id, updatedQuote) {
    const response = await fetch(`${URL_QUOTES}${id}`, {
        method: "PUT",
        headers: {
            "Content-Type": "application/json",
            "X-API-KEY": sessionStorage.getItem("X-API-KEY") || "",
        },
        body: JSON.stringify(updatedQuote),
    });

    if (!response.ok) {
        throw new Error(`Falha ao atualizar frase. Status: ${response.status}`);
    }

    return await response.json();
}

export async function deleteQuote(id) {
    try {
        const response = await fetch(`${URL_QUOTES}${id}`, {
            method: "DELETE",
            headers: {
                "X-API-KEY": sessionStorage.getItem("X-API-KEY") || "",
            },
        });

        if (!response.ok) {
            throw new Error(`Falha ao deletar frase. Status: ${response.status}`);
        }
    } catch (error) {
        console.error(error);
    }
}

export async function createSubscriber(subscriber) {
    const response = await fetch(URL_SUBSCRIBERS, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(subscriber),
    });

    if (!response.ok) {
        throw new Error(`Falha ao criar assinante. Status: ${response.status}`);
    }

    return await response.json();
}

export async function unsubscribeSubscriber(unsubscribeToken) {
    const response = await fetch(`${URL_SUBSCRIBERS}unsubscribe`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ unsubscribe_token: unsubscribeToken }),
    });

    if (!response.ok) {
        throw new Error(`Falha ao cancelar assinatura. Status: ${response.status}`);
    }

    if (response.status === 204) {
        return null;
    }

    return await response.json();
}