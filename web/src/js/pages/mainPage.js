import { request } from "../api/client.js";
import { escapeHtml } from '../utils/sanitizer.js';
import { createTagElements } from "../components/tagsElements.js";
import "../components/theme.js";
import { openSubscribeModal, handleSubscribeFormSubmission } from "../components/subscribeModal.js";
import { API_URL } from "../config/constants.js";

const toggleQuote = document.getElementById("toggle-quote");
const randomQuoteButton = document.getElementById("random-quote-button");
const quoteTitle = document.getElementById("quote-title");
const quoteText = document.getElementById("quote-text");
const quoteAuthor = document.getElementById("quote-author");
const quoteSource = document.getElementById("quote-source");
const quoteTags = document.getElementById("quote-tags");
const loadingIcon = document.getElementById("loading-icon");
const subscribeNewsletterBtn = document.getElementById("subscribe-newsletter-btn");
const documentationLink = document.getElementById("documentation-link");

const setDocumentationLink = () => {
    documentationLink.href = `${API_URL}/docs`;
};

export function init() {
    displayUniqueQuote();

    setupEventListeners();

    setDocumentationLink();
}

const toggleQuoteDetails = (hidden) => {
    quoteAuthor.hidden = hidden;
    quoteSource.hidden = hidden;
    quoteTags.hidden = hidden;
    loadingIcon.hidden = !hidden;
    quoteText.classList.toggle("animate-pulse", hidden);
}

function setupEventListeners() {
    toggleQuote.addEventListener("click", () => {
        toggleQuoteDetails(true);

        const check = toggleQuote.checked;

        randomQuoteButton.hidden = !check;
        quoteTitle.textContent = check ? "Frase Aleatória" : "Frase Diária";
        quoteText.textContent = check ? "Carregando Frase Aleatória..." : "Carregando Frase Diária...";

        displayUniqueQuote(check ? "random" : "today");
    });


    randomQuoteButton.addEventListener("click", () => {
        if (randomQuoteButton.hidden) {
            return;
        }

        quoteText.textContent = "Carregando Frase Aleatória...";
        toggleQuoteDetails(true);
        displayUniqueQuote("random");

        if (Math.random() <= 0.1) {
            openSubscribeModal();
        }
    });

    subscribeNewsletterBtn.addEventListener("click", async () => {
        await openSubscribeModal();
        handleSubscribeFormSubmission();
    });
}

async function displayUniqueQuote(endpoint = "today") {
    const req = await request(endpoint);

    if (!req || req.length === 0) {
        displayErrorMessage();
        return;
    }

    const quote = req[0];
    quoteTags.innerHTML = "";

    if (quote) {
        quoteText.textContent = escapeHtml(quote.content);
        quoteAuthor.textContent = `~ ${escapeHtml(quote.author)}`;
        quoteSource.textContent = escapeHtml(quote.source);

        const tagElements = createTagElements(quote.tags);

        for (const tagElement of tagElements) {
            quoteTags.appendChild(tagElement);
        }

        toggleQuoteDetails(false);
    } else {
        displayErrorMessage();
    }
}

function displayErrorMessage() {
    quoteText.textContent = "Não foi possível carregar a frase.";
    toggleQuoteDetails(true);
    loadingIcon.hidden = true;
    quoteText.classList.remove("animate-pulse");
}