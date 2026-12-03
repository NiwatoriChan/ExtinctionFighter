/* ============================================================================
 * EXTINCTION FIGHTER 3D — COMPOSANTS UI PARTAGÉS (VISUAL LANGUAGE #1 : PIERRE & OS PNG)
 * Centralise :
 *   - Icônes SVG monochromes (currentColor) remplaçant les emojis système
 *   - Plaque de titre sculptée universelle (pause_title_plaque_base.png)
 *   - Contrôleur unique de braises volcaniques (Canvas 2D)
 *   - Bascule dynamique des invites Clavier / Manette (data-input-mode)
 *   - Visibilité des contrôles tactiles à l'écran & du scanner télémétrique IA
 * ============================================================================ */

(function (global) {
    'use strict';

    function iconSvg(pathContent, cls = 'w-4 h-4 inline-block shrink-0', viewBox = '0 0 24 24', fill = 'currentColor') {
        return `<svg viewBox="${viewBox}" fill="${fill}" aria-hidden="true" class="${cls}">${pathContent}</svg>`;
    }

    const ICONS = {
        play: iconSvg('<path d="M8 5.14v14l11-7-11-7z"/>'),
        pause: iconSvg('<path d="M6 5h4v14H6V5zm8 0h4v14h-4V5z"/>'),
        book: iconSvg('<path d="M6 2h11a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm1 4v12h10V6H7zm2 2h6v2H9V8zm0 4h6v2H9v-2z"/>'),
        settings: iconSvg('<path d="M19.14 12.94c.04-.31.06-.63.06-.94s-.02-.63-.06-.94l2.03-1.58a.5.5 0 0 0 .12-.64l-1.92-3.32a.5.5 0 0 0-.6-.22l-2.39.96a7.1 7.1 0 0 0-1.63-.94l-.36-2.54a.5.5 0 0 0-.5-.42h-3.84a.5.5 0 0 0-.5.42l-.36 2.54c-.58.23-1.12.54-1.63.94l-2.39-.96a.5.5 0 0 0-.6.22L2.71 8.84a.5.5 0 0 0 .12.64l2.03 1.58c-.04.31-.06.63-.06.94s.02.63.06.94l-2.03 1.58a.5.5 0 0 0-.12.64l1.92 3.32c.13.22.39.31.6.22l2.39-.96c.51.4 1.05.71 1.63.94l.36 2.54c.05.24.26.42.5.42h3.84c.24 0 .45-.18.5-.42l.36-2.54c.58-.23 1.12-.54 1.63-.94l2.39.96c.22.09.47 0 .6-.22l1.92-3.32a.5.5 0 0 0-.12-.64l-2.03-1.58zM12 15.5A3.5 3.5 0 1 1 12 8.5a3.5 3.5 0 0 1 0 7z"/>'),
        volumeOn: iconSvg('<path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 7.97v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/>'),
        volumeOff: iconSvg('<path d="M16.5 12A4.5 4.5 0 0 0 14 7.97v2.21l2.45 2.45c.03-.2.05-.41.05-.63zm2.5 0c0 .94-.2 1.82-.54 2.64l1.51 1.51A8.796 8.796 0 0 0 21 12c0-4.28-2.99-7.86-7-8.77v2.06c2.89.86 5 3.54 5 6.71zM4.27 3L3 4.27 7.73 9H3v6h4l5 5v-6.73l4.25 4.25c-.67.52-1.42.93-2.25 1.18v2.06a8.99 8.99 0 0 0 3.69-1.81L19.73 21 21 19.73l-9-9L4.27 3zM12 4L9.91 6.09 12 8.18V4z"/>'),
        camera: iconSvg('<path d="M17 10.5V7a1 1 0 0 0-1-1H4a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-3.5l4 4v-11l-4 4z"/>'),
        refresh: iconSvg('<path d="M17.65 6.35A7.958 7.958 0 0 0 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08A5.99 5.99 0 0 1 12 18c-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/>'),
        swords: iconSvg('<path d="M6.92 5H5l9 9 1-.94m4.96 6.06-.84.84a1 1 0 0 1-1.41 0l-3.12-3.12-2.68 2.66-1.41-1.41 1.42-1.42L3 7.75V3h4.75l8.92 8.92 1.42-1.42 1.41 1.41-2.67 2.67 3.12 3.12a1 1 0 0 1 .01 1.42zM14.95 10.22 19 6.17V3h-3.17l-4.05 4.05 1.41 1.42L16.36 5.3h.64v.64l-3.46 3.47 1.41 1.41zM6.76 14.41 5.35 13l-2.67 2.67-1.41-1.41-1.27 1.27 2.12 2.12-2.12 2.12 1.41 1.41 2.12-2.12 2.12 2.12 1.27-1.27-1.41-1.41 2.67-2.67z"/>'),
        crown: iconSvg('<path d="M5 16L3 6l5.5 4.5L12 4l3.5 6.5L21 6l-2 10H5zm14 3c0 .6-.4 1-1 1H6c-.6 0-1-.4-1-1v-1h14v1z"/>'),
        shield: iconSvg('<path d="M12 2L4 5v6.09c0 5.05 3.41 9.76 8 10.91 4.59-1.15 8-5.86 8-10.91V5l-8-3z"/>'),
        skull: iconSvg('<path d="M12 2C7.58 2 4 5.36 4 9.5c0 2.57 1.38 4.83 3.5 6.17V19a1 1 0 0 0 1 1h7a1 1 0 0 0 1-1v-3.33C18.62 14.33 20 12.07 20 9.5 20 5.36 16.42 2 12 2zm-3 9a1.75 1.75 0 1 1 0-3.5A1.75 1.75 0 0 1 9 11zm2.25 4l.75-2 .75 2h-1.5zm3.75-4a1.75 1.75 0 1 1 0-3.5 1.75 1.75 0 0 1 0 3.5z"/>'),
        bolt: iconSvg('<path d="M13 2L4 14h6l-1 8 11-12h-6l-1-8z"/>'),
        dice: iconSvg('<path d="M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zm3.5 4A1.5 1.5 0 1 0 8.5 10 1.5 1.5 0 0 0 8.5 7zm7 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zM12 10.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm-3.5 3.5A1.5 1.5 0 1 0 8.5 17 1.5 1.5 0 0 0 8.5 14zm7 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z"/>'),
        lock: iconSvg('<path d="M18 8h-1V6a5 5 0 0 0-10 0v2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10a2 2 0 0 0-2-2zm-6 9a2 2 0 1 1 0-4 2 2 0 0 1 0 4zm3-9H9V6a3 3 0 0 1 6 0v2z"/>'),
        check: iconSvg('<path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41L9 16.17z"/>'),
        flame: iconSvg('<path d="M13.5 2s.5 3.5-2 6c-2 2-3.5 3.5-3.5 6.5A4.5 4.5 0 0 0 12.5 19a4.5 4.5 0 0 0 4.5-4.5c0-2.5-1.5-4.5-2-6.5 0 0 3 1.5 3 5.5A6.5 6.5 0 0 1 11.5 22 6.5 6.5 0 0 1 5 15.5C5 10.5 9.5 6 13.5 2z"/>'),
        arrowLeft: iconSvg('<path d="M15.41 7.41L14 6l-6 6 6 6 1.41-1.41L10.83 12l4.58-4.59z"/>'),
        arrowRight: iconSvg('<path d="M8.59 16.59L10 18l6-6-6-6-1.41 1.41L13.17 12l-4.58 4.59z"/>'),
        close: iconSvg('<path d="M18.3 5.71L12 12l6.3 6.29-1.41 1.42L10.59 13.4 4.29 19.71 2.88 18.3 9.17 12 2.88 5.71 4.29 4.29l6.3 6.3 6.29-6.3 1.42 1.42z"/>'),
        brain: iconSvg('<path d="M9.5 3A3.5 3.5 0 0 0 6 6.5c0 .4.07.79.2 1.15A3.5 3.5 0 0 0 4 11c0 1.08.49 2.05 1.26 2.7A3.5 3.5 0 0 0 8.5 19H11V4.1A3.5 3.5 0 0 0 9.5 3zm5 0A3.5 3.5 0 0 0 13 4.1V19h2.5a3.5 3.5 0 0 0 3.24-5.3A3.49 3.49 0 0 0 20 11a3.5 3.5 0 0 0-2.2-3.35c.13-.36.2-.75.2-1.15A3.5 3.5 0 0 0 14.5 3z"/>'),
        gamepad: iconSvg('<path d="M6 7h12a4 4 0 0 1 3.92 4.78l-.9 4.5A3 3 0 0 1 18.08 19a2.5 2.5 0 0 1-1.94-.92L14.5 16h-5l-1.64 2.08A2.5 2.5 0 0 1 5.92 19a3 3 0 0 1-2.94-2.72l-.9-4.5A4 4 0 0 1 6 7zm1 3v2H5v2h2v2h2v-2h2v-2H9v-2H7zm9.5.5a1 1 0 1 0 0 2 1 1 0 0 0 0-2zm2 2.5a1 1 0 1 0 0 2 1 1 0 0 0 0-2z"/>'),
        star: iconSvg('<path d="M12 2l2.9 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l7.1-1.01L12 2z"/>'),
        starEmpty: iconSvg('<path d="M22 9.24l-7.19-.62L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21 12 17.27 18.18 21l-1.63-7.03L22 9.24zM12 15.4l-3.76 2.27 1-4.28-3.32-2.88 4.38-.38L12 6.1l1.71 4.04 4.38.38-3.32 2.88 1 4.28L12 15.4z"/>'),
        map: iconSvg('<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 18a8 8 0 1 1 0-16 8 8 0 0 1 0 16zm-4.2-3.8l6.1-2.5 2.5-6.1-6.1 2.5-2.5 6.1zm4.2-5.3a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2z"/>'),
        fighter: iconSvg('<path d="M12 2a4 4 0 0 1 4 4v1l3 2v3l-3 1-1 5h2v3H7v-3h2l-1-5-3-1V9l3-2V6a4 4 0 0 1 4-4z"/>'),
        robot: iconSvg('<path d="M11 2h2v2h4a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-1l1 3h-2l-1-3h-4l-1 3H7l1-3H7a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h4V2zm-2 7a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm6 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm-5 5v2h4v-2h-4z"/>'),
        users: iconSvg('<path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5s-3 1.34-3 3 1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"/>'),
        hazard: iconSvg('<path d="M1 21h22L12 2 1 21zm12-3h-2v-2h2v2zm0-4h-2v-4h2v4z"/>')
    };

    function escapeHtml(text) {
        return String(text == null ? '' : text)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    /**
     * Génère la plaque de titre en pierre sculptée (pause_title_plaque_base.png)
     * utilisée de manière uniforme sur tous les écrans et modales.
     */
    function titlePlaqueHTML(opts = {}) {
        const title = escapeHtml(opts.title || '');
        const subtitle = opts.subtitle ? escapeHtml(opts.subtitle) : '';
        const size = opts.size || 'md';
        const tag = opts.tag || 'h2';
        const idAttr = opts.id ? ` id="${escapeHtml(opts.id)}"` : '';
        const subIdAttr = opts.subId ? ` id="${escapeHtml(opts.subId)}"` : '';
        const sizeCls = size === 'lg'
            ? 'ef-title-plaque ef-title-plaque-lg'
            : (size === 'sm' ? 'ef-title-plaque ef-title-plaque-sm' : 'ef-title-plaque');

        return `
            <div class="${sizeCls}">
                <img src="assets/ui/pause_title_plaque_base.png" alt="" class="ef-title-plaque-bg" aria-hidden="true">
                <div class="ef-title-plaque-content">
                    <${tag}${idAttr} class="ef-title-plaque-text">${title}</${tag}>
                    ${subtitle ? `<span${subIdAttr} class="ef-title-plaque-sub">${subtitle}</span>` : ''}
                </div>
            </div>
        `;
    }

    /**
     * Contrôleur réutilisable de braises volcaniques sur canvas 2D.
     */
    function createEmberController(canvasId, opts = {}) {
        const count = opts.count || 34;
        const containerId = opts.containerId || `${canvasId}Container`;
        const isVisibleFn = typeof opts.isVisibleFn === 'function' ? opts.isVisibleFn : () => true;
        const colors = opts.colors || [
            'rgba(255, 85, 0, ',
            'rgba(255, 145, 0, ',
            'rgba(255, 190, 20, ',
            'rgba(255, 225, 90, '
        ];

        let running = false;
        let animId = null;
        let particles = [];
        let width = 1280;
        let height = 720;

        function ensureCanvas() {
            if (typeof document === 'undefined') return null;
            let canvas = document.getElementById(canvasId);
            if (!canvas) {
                const container = document.getElementById(containerId);
                if (!container || typeof document.createElement !== 'function') return null;
                canvas = document.createElement('canvas');
                canvas.id = canvasId;
                canvas.className = 'absolute inset-0 pointer-events-none w-full h-full';
                container.appendChild(canvas);
            }
            if (!canvas || typeof canvas.getContext !== 'function') return null;
            return canvas;
        }

        function initParticles() {
            particles = [];
            for (let i = 0; i < count; i++) {
                particles.push({
                    x: Math.random() * width,
                    y: Math.random() * height,
                    radius: Math.random() * 2.2 + 1.0,
                    speedY: Math.random() * 0.75 + 0.3,
                    speedX: (Math.random() - 0.48) * 0.55,
                    colorPrefix: colors[Math.floor(Math.random() * colors.length)],
                    alpha: Math.random() * 0.75 + 0.2,
                    fadeSpeed: Math.random() * 0.012 + 0.005,
                    fadingIn: Math.random() > 0.5,
                    wiggleAmp: Math.random() * 1.2 + 0.4,
                    wiggleSpeed: Math.random() * 0.002 + 0.001,
                    seed: Math.random() * 100
                });
            }
        }

        function stop() {
            running = false;
            if (animId && typeof cancelAnimationFrame === 'function') {
                cancelAnimationFrame(animId);
                animId = null;
            }
            const canvas = ensureCanvas();
            if (canvas) {
                const ctx = canvas.getContext('2d');
                if (ctx) ctx.clearRect(0, 0, canvas.width || width, canvas.height || height);
            }
        }

        function start() {
            if (typeof global !== 'undefined' && global.volcanicEmbersEnabled === false) {
                stop();
                return;
            }
            if (running) return;
            const canvas = ensureCanvas();
            if (!canvas) return;
            const ctx = canvas.getContext('2d');
            if (!ctx) return;

            width = canvas.width = (typeof global !== 'undefined' && global.innerWidth) ? global.innerWidth : 1280;
            height = canvas.height = (typeof global !== 'undefined' && global.innerHeight) ? global.innerHeight : 720;

            if (!canvas._efResizeBound && typeof global !== 'undefined' && typeof global.addEventListener === 'function') {
                canvas._efResizeBound = true;
                global.addEventListener('resize', () => {
                    if (!running) return;
                    width = canvas.width = global.innerWidth || width;
                    height = canvas.height = global.innerHeight || height;
                });
            }

            if (particles.length === 0) initParticles();
            running = true;

            function frame(time) {
                if (!running || !isVisibleFn() || (typeof global !== 'undefined' && global.volcanicEmbersEnabled === false)) {
                    running = false;
                    animId = null;
                    ctx.clearRect(0, 0, width, height);
                    return;
                }
                ctx.clearRect(0, 0, width, height);
                for (let i = 0; i < particles.length; i++) {
                    const p = particles[i];
                    p.y -= p.speedY;
                    p.x += p.speedX + Math.sin(time * p.wiggleSpeed + p.seed) * p.wiggleAmp * 0.35;
                    if (p.fadingIn) {
                        p.alpha += p.fadeSpeed;
                        if (p.alpha >= 0.9) p.fadingIn = false;
                    } else {
                        p.alpha -= p.fadeSpeed;
                        if (p.alpha <= 0.12) p.fadingIn = true;
                    }
                    if (p.y < -10 || p.x < -10 || p.x > width + 10) {
                        p.y = height + Math.random() * 16;
                        p.x = Math.random() * width;
                        p.alpha = 0.12;
                        p.fadingIn = true;
                    }
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                    ctx.fillStyle = p.colorPrefix + Math.max(0, Math.min(1, p.alpha)).toFixed(2) + ')';
                    ctx.shadowBlur = p.radius * 3;
                    ctx.shadowColor = 'rgba(255, 110, 0, 0.75)';
                    ctx.fill();
                }
                if (typeof requestAnimationFrame === 'function') {
                    animId = requestAnimationFrame(frame);
                }
            }

            if (typeof requestAnimationFrame === 'function') {
                animId = requestAnimationFrame(frame);
            }
        }

        return { start, stop };
    }

    /**
     * Bascule l'affichage des invites Clavier vs Manette via body[data-input-mode].
     */
    function setInputMode(mode) {
        const nextMode = mode === 'gamepad' ? 'gamepad' : 'keyboard';
        if (typeof global !== 'undefined') global.activeInputMode = nextMode;
        if (typeof document !== 'undefined' && document.body && document.body.dataset) {
            if (document.body.dataset.inputMode !== nextMode) {
                document.body.dataset.inputMode = nextMode;
            }
        }
    }

    /**
     * Génère une invite de touche adaptative Clavier / Manette pour les pieds de page.
     */
    function promptBadgeHTML(gpKey, kbKey, label, colorClass = 'text-amber-300', extraOpts = {}) {
        const idAttr = extraOpts.id ? ` id="${escapeHtml(extraOpts.id)}"` : '';
        const clickableCls = extraOpts.clickable ? ' ef-prompt-clickable' : '';
        const gpBadgeCls = extraOpts.gpBadgeClass || 'ef-key-gp';
        const kbBadgeCls = extraOpts.kbBadgeClass || 'ef-key-kb';
        return `
            <span${idAttr} class="ef-prompt-item${clickableCls}">
                <span class="ef-prompt-gp ${gpBadgeCls}">${escapeHtml(gpKey)}</span>
                <span class="ef-prompt-kb ${kbBadgeCls}">${escapeHtml(kbKey)}</span>
                <span class="${colorClass} font-bold tracking-wider uppercase">${escapeHtml(label)}</span>
            </span>
        `;
    }

    function readTouchControlsSetting() {
        try {
            const saved = typeof localStorage !== 'undefined' ? localStorage.getItem('ek3d_touch_controls') : null;
            if (saved === 'auto' || saved === 'on' || saved === 'off') return saved;
        } catch (_) {}
        return 'auto';
    }

    function readAiTelemetrySetting() {
        try {
            const saved = typeof localStorage !== 'undefined' ? localStorage.getItem('ek3d_ai_telemetry_hud') : null;
            if (saved === 'true' || saved === 'false') return saved === 'true';
        } catch (_) {}
        return false;
    }

    if (typeof global !== 'undefined') {
        if (!global.touchControlsMode) global.touchControlsMode = readTouchControlsSetting();
        if (typeof global.aiTelemetryHudEnabled !== 'boolean') global.aiTelemetryHudEnabled = readAiTelemetrySetting();
    }

    function getTouchControlsVisible() {
        const mode = (typeof global !== 'undefined' && global.touchControlsMode) ? global.touchControlsMode : readTouchControlsSetting();
        if (mode === 'on') return true;
        if (mode === 'off') return false;
        const coarse = (typeof global !== 'undefined' && typeof global.matchMedia === 'function')
            ? global.matchMedia('(pointer: coarse)').matches
            : false;
        const touchPts = (typeof navigator !== 'undefined' && typeof navigator.maxTouchPoints === 'number')
            ? navigator.maxTouchPoints
            : 0;
        return coarse || touchPts > 0;
    }

    function applyTouchControlsVisibility() {
        if (typeof document === 'undefined') return;
        const visible = getTouchControlsVisible();
        const dpad = document.getElementById('battleTouchDpad');
        const actions = document.getElementById('battleTouchActions');
        if (dpad) dpad.classList.toggle('hidden', !visible);
        if (actions) actions.classList.toggle('hidden', !visible);
    }

    function applyAiTelemetryVisibility() {
        if (typeof document === 'undefined') return;
        const enabled = Boolean(typeof global !== 'undefined' && global.aiTelemetryHudEnabled);
        const btn = document.getElementById('btnToggleAiTelemetry');
        const panel = document.getElementById('hudAiTelemetryPanel');
        if (btn) btn.classList.toggle('hidden', !enabled);
        if (!enabled) {
            if (panel) panel.classList.add('hidden');
            if (typeof global !== 'undefined' && global.aiTelemetryState) {
                global.aiTelemetryState.enabled = false;
            }
        }
    }

    setInputMode('keyboard');

    global.EF_UI = {
        ICONS,
        escapeHtml,
        titlePlaqueHTML,
        createEmberController,
        setInputMode,
        promptBadgeHTML,
        getTouchControlsVisible,
        applyTouchControlsVisibility,
        applyAiTelemetryVisibility
    };
})(typeof window !== 'undefined' ? window : globalThis);
