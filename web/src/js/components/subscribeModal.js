import { SubscriberService } from "../api/subscriberService.js";
import { openStatusModal } from "./statusModal.js";
import { escapeHtml } from "../utils/sanitizer.js";

export function createSubscribeModal() {
    const modal = document.createElement("dialog");

    modal.className = "fixed inset-0 z-50 flex items-center justify-center text-center p-4 bg-slate-900/60 backdrop-blur-xs w-full h-full max-w-none max-h-none border-none";
    modal.setAttribute("id", "subscribe-modal");

    modal.innerHTML = `
        <div
        class="flex flex-col justify-center bg-gray-100 dark:bg-slate-800 border border-gray-500 dark:border-gray-700 shadow-2xl w-full max-w-md p-6 backdrop:blur-lg rounded-2xl gap-4 text-slate-800 dark:text-slate-100">
        <div class="flex justify-end m-0 p-0">
            <button type="button" id="btn-close-subscribe-modal"
                class="text-sm font-medium transition-colors text-slate-900 hover:text-slate-500 dark:text-slate-50 dark:hover:text-slate-400 cursor-pointer"><i
                    class="material-symbols-rounded">close</i></button>
        </div>
        <div class="flex flex-col justify-center items-center space-y-2">
            <div
                class="mx-auto flex flex-col justify-center text-center size-12 rounded-full bg-cyan-200 dark:bg-cyan-900/30 text-cyan-600 dark:text-cyan-400 ">
                <i class="material-symbols-rounded text-[28px]">mail</i>
            </div>
            <p class="text-lg font-semibold">Inscreva-se no FinFrases Daily</p>
            <p class="text-sm text-slate-600 dark:text-slate-400">Receba a frase diária diretamente em seu
                e-mail. Inscreva-se agora para não perder nenhuma atualização!</p>
            <div class="flex justify-center mt-4">
                <form id="subscriber-form" method="post" class="flex justify-center flex-col items-center">
                    <label for="email-subscriber" class="sr-only">Insira seu e-mail</label>
                    <div class="max-w-md md:w-full flex items-stretch justify-center">
                        <input type="email" required autofocus title="Insira seu e-mail" name="email"
                            id="email-subscriber" placeholder="joao@example.com"
                            class="flex grow border border-gray-300 dark:border-gray-700 bg-slate-50 dark:bg-slate-900 rounded-lg px-4 py-2.5 text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-cyan-500 dark:focus:ring-cyan-400">
                    </div>
                    <input type="submit" value="Cadastrar"
                        class="mt-3 px-6 py-3 text-sm font-medium rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition-colors cursor-pointer">
                </form>
            </div>
        </div>
    </div>`;

    const btnCloseStatusModal = modal.querySelector("#btn-close-subscribe-modal");
    btnCloseStatusModal.addEventListener("click", () => {
        modal.close();
        modal.remove();
    });

    return modal;
}

export async function openSubscribeModal() {
    const modal = createSubscribeModal();
    document.body.appendChild(modal);
    modal.showModal();
}

export async function submitSubscriberForm(event) {
    event.preventDefault();

    const form = event.target;
    const emailInput = form.querySelector("#email-subscriber");
    const email = escapeHtml(emailInput.value.trim());

    if (!email) {
        openStatusModal("Erro", "Por favor, insira um e-mail válido.");
        return;
    }

    try {
        await SubscriberService.createSubscriber({ "email": email });
        openStatusModal("Sucesso", "Inscrição realizada com sucesso!");
        const modal = document.querySelector("#subscribe-modal");
        if (modal) {
            modal.close();
            modal.remove();
        }
    } catch (error) {
        console.error("Erro ao criar o assinante:", error);
        openStatusModal("Erro", "Ocorreu um erro ao tentar se inscrever. Por favor, tente novamente.");
    }
}

export async function handleSubscribeFormSubmission() {
    const form = document.getElementById("subscriber-form");
    form.addEventListener("submit", async (event) => {
        await submitSubscriberForm(event);
    });
}