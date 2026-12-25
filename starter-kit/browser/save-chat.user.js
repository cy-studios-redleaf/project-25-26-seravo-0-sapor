// ==UserScript==
// @name         Save this chat (Ctrl+S)
// @namespace    https://github.com/cy-studios-redleaf/project-25-26-seravo-0-sapor
// @version      3.0
// @description  On AI chat sites, Ctrl+S loads the older messages and saves the conversation as a small JSON file. Nothing is sent anywhere.
// @license      MIT
// @match        https://gemini.google.com/*
// @match        https://chatgpt.com/*
// @match        https://claude.ai/*
// @match        https://copilot.microsoft.com/*
// @match        https://github.com/copilot*
// @match        http://localhost:3000/*
// @match        http://127.0.0.1:3000/*
// @run-at       document-idle
// @noframes
// @grant        none
// ==/UserScript==

// Running Open WebUI somewhere else? Add its address as one more @match line above.
// Avoid *://*/*: that would let the script read your bank and your email too.

(function () {
    'use strict';

    const LONGEST_WAIT = 60000;   // stop looking for older messages after a minute
    const SETTLED = 8;            // this many quiet half-seconds in a row, and we call it the top
    let busy = false, stop = false;

    // Hide what should not end up in a saved file. It cannot recognise everything.
    const tidy = (text) => text
        .replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '[email]')
        .replace(/\b(sk-[\w-]{16,}|gh[oprsu]_\w{20,}|github_pat_\w{20,}|AIza[\w-]{30,}|AKIA[A-Z0-9]{16}|tskey-[\w-]{10,}|xox[abprs]-[\w-]{10,})/g, '[key]')
        .replace(/-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(-----END [A-Z ]*PRIVATE KEY-----|$)/g, '[key]')
        .replace(/\n{3,}/g, '\n\n').trim();

    const conversation = () => document.querySelector('main, [role="main"], chat-window') || document.body;

    function scroller() {
        let best = null;
        for (const box of [conversation(), ...conversation().querySelectorAll('*')]) {
            if (box.scrollHeight > box.clientHeight + 50 && /auto|scroll/.test(getComputedStyle(box).overflowY)
                && (!best || box.scrollHeight > best.scrollHeight)) best = box;
        }
        return best || document.scrollingElement;
    }

    function say(text, lasting) {
        document.getElementById('save-chat-note')?.remove();
        const note = document.createElement('div');
        note.id = 'save-chat-note';
        note.setAttribute('role', 'status');
        note.textContent = text;
        note.style.cssText = 'position:fixed;top:12px;right:12px;z-index:2147483647;padding:10px 14px;'
            + 'border-radius:8px;background:#17324f;color:#fff;font:14px system-ui,sans-serif';
        document.body.append(note);
        if (!lasting) setTimeout(() => note.remove(), 4000);
    }

    async function loadOlder() {
        const box = scroller(), started = Date.now();
        let height = -1, quiet = 0;
        while (!stop && quiet < SETTLED && Date.now() - started < LONGEST_WAIT) {
            box.scrollTop = 60;   // a small nudge: sites load more only when they see movement
            await new Promise((done) => setTimeout(done, 100));
            box.scrollTop = 0;
            await new Promise((done) => setTimeout(done, 400));
            quiet = box.scrollHeight === height ? quiet + 1 : 0;
            height = box.scrollHeight;
        }
        return quiet >= SETTLED;
    }

    function save(text, reachedTop) {
        const record = {
            timestamp: new Date().toISOString(),
            source_url: location.origin + location.pathname,   // no query string: it can hold private tokens
            title: tidy(document.title),
            reached_top: reachedTop,
            raw_content: tidy(text),
        };
        const link = document.createElement('a');
        link.href = URL.createObjectURL(new Blob([JSON.stringify(record, null, 2)], { type: 'application/json' }));
        link.download = 'chat-' + location.hostname.replace(/\W+/g, '-') + '-' + Date.now() + '.json';
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(link.href), 10000);
    }

    document.addEventListener('keydown', async (event) => {
        if (busy && event.key === 'Escape') { stop = true; return; }
        // Ctrl+S or Cmd+S only. Add Shift or Alt and the browser keeps its own behaviour.
        if (!(event.ctrlKey || event.metaKey) || event.shiftKey || event.altKey || event.key.toLowerCase() !== 's') return;
        event.preventDefault();
        event.stopImmediatePropagation();
        if (busy) return;
        const chosen = String(getSelection());
        if (chosen.trim()) {
            save(chosen, false);
            say('Saved the text you selected.');
            return;
        }
        busy = true; stop = false;
        try {
            say('Loading older messages... Press Esc to save what is here.', true);
            const reachedTop = await loadOlder();
            save(conversation().innerText, reachedTop);
            say(reachedTop ? 'Saved to your downloads. For a long chat, check that the first message is there.' : 'Saved, but older messages may be missing.');
        } catch (error) {
            say('Could not save this chat: ' + error.message);
        } finally {
            busy = false;
        }
    }, true);
}());
