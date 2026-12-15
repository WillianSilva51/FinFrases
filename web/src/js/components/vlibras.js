

export function initVLibras({ avatar = 'random', position = 'R' } = {}) {
    if (document.querySelector('script[src*="vlibras-plugin.js"]')) return;

    const loadWidget = () => {
        const script = document.createElement('script');

        script.src = 'https://vlibras.gov.br/app/vlibras-plugin.js';

        script.async = true;

        script.onload = () => {
            if (window.VLibras?.Widget) {
                new window.VLibras.Widget(
                    {
                        rootPath: 'https://vlibras.gov.br/app',
                        avatar,
                        position,
                    }
                );
            }
        }

        document.head.appendChild(script);
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', loadWidget, { once: true });
    } else {
        loadWidget();
    }

}

