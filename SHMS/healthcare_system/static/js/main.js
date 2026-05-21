/**
 * main.js — Smart Healthcare Management System
 * Global JS: navbar scroll effect, smooth anchor scroll.
 */

(function () {
    'use strict';

    // ── Navbar scroll shadow ─────────────────────────────────────────────
    const nav = document.getElementById('mainNav');
    if (nav) {
        const onScroll = () => {
            nav.classList.toggle('scrolled', window.scrollY > 10);
        };
        window.addEventListener('scroll', onScroll, { passive: true });
        onScroll(); // initialise on load
    }
})();
