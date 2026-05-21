/**
 * symptom_input.js — Smart Healthcare Management System
 *
 * Manages symptom chip selection, search filtering, tag display,
 * hidden input injection, and form submission gating.
 *
 * FIX: guards against an empty chip grid (no Training.csv yet),
 * fixes tag removal so deselecting from a tag also unmarks the chip,
 * and prevents the form submitting with zero hidden inputs.
 */

(function () {
    'use strict';

    const MAX_SYMPTOMS = 17;

    // ── DOM refs ─────────────────────────────────────────────────────────
    const searchInput   = document.getElementById('symptomSearch');
    const chipGrid      = document.getElementById('symptomGrid');
    const tagsContainer = document.getElementById('selectedTags');
    const hiddenInputs  = document.getElementById('hiddenInputs');
    const countBadge    = document.getElementById('selectedCount');
    const submitBtn     = document.getElementById('submitBtn');
    const clearBtn      = document.getElementById('clearBtn');

    if (!chipGrid) return;   // page guard

    const allChips = Array.from(chipGrid.querySelectorAll('.symptom-chip'));

    /** @type {Set<string>} */
    const selected = new Set();

    // ── Guard: empty grid ────────────────────────────────────────────────
    if (allChips.length === 0) {
        chipGrid.innerHTML =
            '<p class="text-muted p-3">No symptoms loaded. ' +
            'Please add <code>data/Training.csv</code> and restart the server.</p>';
        if (submitBtn) submitBtn.disabled = true;
    }

    // ── Search / filter ──────────────────────────────────────────────────
    if (searchInput) {
        searchInput.addEventListener('input', function () {
            const q = this.value.trim().toLowerCase().replace(/\s+/g, '_');
            allChips.forEach(chip => {
                const sym = chip.dataset.sym.toLowerCase();
                chip.classList.toggle('hidden', q.length > 0 && !sym.includes(q));
            });
        });
    }

    // ── Chip click → toggle ──────────────────────────────────────────────
    chipGrid.addEventListener('click', function (e) {
        const chip = e.target.closest('.symptom-chip');
        if (!chip) return;

        const sym = chip.dataset.sym;

        if (selected.has(sym)) {
            deselect(sym);
        } else {
            if (selected.size >= MAX_SYMPTOMS) {
                showWarning(`Maximum ${MAX_SYMPTOMS} symptoms allowed.`);
                return;
            }
            selectSym(sym);
        }
    });

    // ── Clear all ────────────────────────────────────────────────────────
    if (clearBtn) {
        clearBtn.addEventListener('click', function () {
            [...selected].forEach(s => deselect(s));
            if (searchInput) {
                searchInput.value = '';
                allChips.forEach(c => c.classList.remove('hidden'));
            }
        });
    }

    // ── Core helpers ─────────────────────────────────────────────────────
    function selectSym(sym) {
        selected.add(sym);
        const chip = getChip(sym);
        if (chip) chip.classList.add('active');
        render();
    }

    function deselect(sym) {
        selected.delete(sym);
        const chip = getChip(sym);
        if (chip) chip.classList.remove('active');
        render();
    }

    function getChip(sym) {
        return allChips.find(c => c.dataset.sym === sym) || null;
    }

    // ── Render: tags + hidden inputs + counter ────────────────────────────
    function render() {
        renderTags();
        renderHiddenInputs();
        updateCounter();
    }

    function renderTags() {
        if (selected.size === 0) {
            tagsContainer.innerHTML =
                '<span class="tags-placeholder text-muted">Selected symptoms will appear here…</span>';
            return;
        }
        tagsContainer.innerHTML = '';
        selected.forEach(sym => {
            const tag = document.createElement('span');
            tag.className = 'selected-tag';
            const label = sym.replace(/_/g, ' ');
            tag.innerHTML =
                `${label}<button type="button" aria-label="Remove ${label}">` +
                `<i class="bi bi-x"></i></button>`;
            // Remove button — deselects both tag and chip
            tag.querySelector('button').addEventListener('click', function (e) {
                e.stopPropagation();
                deselect(sym);
            });
            tagsContainer.appendChild(tag);
        });
    }

    function renderHiddenInputs() {
        hiddenInputs.innerHTML = '';
        selected.forEach(sym => {
            const inp = document.createElement('input');
            inp.type  = 'hidden';
            inp.name  = 'symptoms';
            inp.value = sym;
            hiddenInputs.appendChild(inp);
        });
    }

    function updateCounter() {
        if (countBadge) {
            countBadge.textContent = `${selected.size} / ${MAX_SYMPTOMS} selected`;
        }
        if (submitBtn) {
            submitBtn.disabled = selected.size === 0;
        }
    }

    // ── Inline warning ────────────────────────────────────────────────────
    function showWarning(msg) {
        let warn = document.getElementById('chipWarning');
        if (!warn) {
            warn = document.createElement('div');
            warn.id        = 'chipWarning';
            warn.className = 'alert alert-warning py-2 mt-2';
            chipGrid.parentNode.insertBefore(warn, chipGrid);
        }
        warn.textContent = msg;
        clearTimeout(warn._timer);
        warn._timer = setTimeout(() => warn.remove(), 3000);
    }

    // ── Init ──────────────────────────────────────────────────────────────
    updateCounter();

})();
