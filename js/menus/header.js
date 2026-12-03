/* ============================================================================
 * MENU : MENU PAUSE EN COMBAT (EXTINCTION FIGHTER 3D — VISUAL LANGUAGE #1)
 * - Plaque titre sculptée (pause_title_plaque_base.png) : PAUSE / COMBAT SUSPENDU
 * - Outils rapides (Audio ON/OFF, Caméra 3D) au-dessus des 6 dalles principales
 * - 6 dalles de pierre (Reprendre, Grimoire, Paramètres, Recommencer, Combattants, Menu)
 * ============================================================================ */

const pauseOpenSignal = UIKit.signal(false);
const pauseAudioEnabledSignal = UIKit.signal(true);
const pauseFocusIndexSignal = UIKit.signal(0);

let pauseFocusIdx = 0;

function _pauseIcon(name, fallback = '') {
    return (typeof EF_UI !== 'undefined' && EF_UI.ICONS && EF_UI.ICONS[name]) ? EF_UI.ICONS[name] : fallback;
}

const pauseTitlePlaqueHTML = (typeof EF_UI !== 'undefined' && EF_UI.titlePlaqueHTML)
    ? EF_UI.titlePlaqueHTML({ tag: 'h2', title: 'PAUSE', subtitle: 'COMBAT SUSPENDU', size: 'sm' })
    : `<h2 class="font-cinzel text-2xl font-black text-amber-200 uppercase">PAUSE</h2><span class="font-chakra text-xs text-amber-300">COMBAT SUSPENDU</span>`;

const pauseFooterPromptsHTML = (typeof EF_UI !== 'undefined' && EF_UI.promptBadgeHTML)
    ? [
        EF_UI.promptBadgeHTML('[A]', 'ENTRÉE', 'VALIDER', 'text-amber-200', { gpBadgeClass: 'ef-key-gp ef-key-confirm', kbBadgeClass: 'ef-key-kb ef-key-confirm' }),
        '<span class="text-stone-600">|</span>',
        EF_UI.promptBadgeHTML('[B]', 'ÉCHAP', 'REPRENDRE', 'text-red-300', { gpBadgeClass: 'ef-key-gp ef-key-back', kbBadgeClass: 'ef-key-kb ef-key-back' }),
        '<span class="text-stone-600">|</span>',
        EF_UI.promptBadgeHTML('[↑↓]', '↑↓', 'NAVIGUER', 'text-stone-300')
    ].join('')
    : '<span>ENTRÉE : VALIDER</span><span>|</span><span>ÉCHAP : REPRENDRE</span>';

const pauseModalRoot = new UIKit.Dialog({
    id: 'pauseModal',
    open: pauseOpenSignal,
    className: 'hidden pause-stage-overlay fixed inset-0 select-none overflow-hidden',
    innerHTML: `
        <canvas id="pauseCanvas"></canvas>

        <div class="pause-monolith-card" id="pauseMonolithCard">
            <img src="assets/ui/primal_clash_logo.png" alt="" class="pause-logo-watermark">

            <div class="pause-header-box">
                ${pauseTitlePlaqueHTML}
                <button type="button" id="btnPauseClose" class="pause-close-btn" title="Fermer (Échap)">${_pauseIcon('close', '✕')}</button>
            </div>

            <!-- Outils rapides (Son & Caméra 3D) -->
            <div class="pause-quick-tools">
                <button type="button" id="btnPauseAudio" class="ef-btn-compact text-amber-200" title="Activer / Couper le son">
                    <span id="pauseSoundIcon" class="text-amber-300 inline-flex items-center">${_pauseIcon('volumeOn', 'SON')}</span>
                    <span class="text-[11px] font-bold">AUDIO</span>
                    <div class="pause-audio-capsule" id="pauseAudioCapsule">
                        <span class="pause-capsule-btn active" id="pauseAudioBtnOn">ON</span>
                        <span class="pause-capsule-btn inactive" id="pauseAudioBtnOff">OFF</span>
                    </div>
                </button>
                <button type="button" id="btnPauseResetCam" class="ef-btn-compact text-sky-300" title="Réinitialiser l'angle de la caméra 3D">
                    <span class="inline-flex items-center">${_pauseIcon('camera', 'CAM')}</span>
                    <span>CAMÉRA 3D</span>
                </button>
            </div>

            <!-- 6 Dalles principales -->
            <div class="pause-options-list" id="pauseOptionsList">
                <button type="button" id="btnPauseResume" class="stone-slab-btn pause-bone-btn active" data-pause-idx="0">
                    <div class="pause-bone-btn-left">
                        <span class="pause-bone-btn-icon text-amber-400">${_pauseIcon('play', '▶')}</span>
                        <span class="pause-bone-btn-label">REPRENDRE LE COMBAT</span>
                    </div>
                    <span class="pause-bone-btn-right text-amber-300">[ÉCHAP / START]</span>
                </button>

                <button type="button" id="btnPauseMoves" class="stone-slab-btn pause-bone-btn" data-pause-idx="1">
                    <div class="pause-bone-btn-left">
                        <span class="pause-bone-btn-icon text-amber-300">${_pauseIcon('book', '■')}</span>
                        <span class="pause-bone-btn-label">GRIMOIRE DES COUPS</span>
                    </div>
                    <span class="pause-bone-btn-right text-stone-400">${_pauseIcon('arrowRight', '›')}</span>
                </button>

                <button type="button" id="btnPauseSettings" class="stone-slab-btn pause-bone-btn" data-pause-idx="2">
                    <div class="pause-bone-btn-left">
                        <span class="pause-bone-btn-icon text-amber-300">${_pauseIcon('settings', '⚙')}</span>
                        <span class="pause-bone-btn-label">PARAMÈTRES</span>
                    </div>
                    <span class="pause-bone-btn-right text-stone-400">${_pauseIcon('arrowRight', '›')}</span>
                </button>

                <button type="button" id="btnPauseRestart" class="stone-slab-btn pause-bone-btn" data-pause-idx="3">
                    <div class="pause-bone-btn-left">
                        <span class="pause-bone-btn-icon text-amber-400">${_pauseIcon('refresh', '↻')}</span>
                        <span class="pause-bone-btn-label">RECOMMENCER LE COMBAT</span>
                    </div>
                    <span class="pause-bone-btn-right text-amber-300">ROUND 1</span>
                </button>

                <button type="button" id="btnPauseSelect" class="stone-slab-btn pause-bone-btn" data-pause-idx="4">
                    <div class="pause-bone-btn-left">
                        <span class="pause-bone-btn-icon text-sky-300">${_pauseIcon('fighter', '◆')}</span>
                        <span class="pause-bone-btn-label">CHANGER DE COMBATTANT</span>
                    </div>
                    <span class="pause-bone-btn-right text-stone-400">${_pauseIcon('arrowRight', '›')}</span>
                </button>

                <button type="button" id="btnPauseMainMenu" class="stone-slab-btn pause-bone-btn" data-pause-idx="5">
                    <div class="pause-bone-btn-left">
                        <span class="pause-bone-btn-icon text-red-400">${_pauseIcon('arrowLeft', '←')}</span>
                        <span class="pause-bone-btn-label text-red-200">MENU PRINCIPAL</span>
                    </div>
                    <span class="pause-bone-btn-right text-red-400">${_pauseIcon('arrowRight', '›')}</span>
                </button>
            </div>

            <div class="pause-footer-bar">
                <div class="ef-prompts-group">
                    ${pauseFooterPromptsHTML}
                </div>
                <span class="pause-footer-version">${typeof GAME_VERSION !== 'undefined' ? GAME_VERSION : 'v0.5.0'}</span>
            </div>
        </div>
    `
});

pauseModalRoot.mount(document.getElementById('appMain'), 'afterend');

const pauseEmberCtrl = (typeof EF_UI !== 'undefined' && EF_UI.createEmberController)
    ? EF_UI.createEmberController('pauseCanvas', {
        count: 28,
        isVisibleFn: () => Boolean(pauseOpenSignal.value)
    })
    : { start() {}, stop() {} };

function startPauseEmbers() {
    pauseEmberCtrl.start();
}

function stopPauseEmbers() {
    pauseEmberCtrl.stop();
}

function updatePauseAudioUI() {
    const isEnabled = typeof sfx !== 'undefined' ? Boolean(sfx.enabled) : true;
    pauseAudioEnabledSignal.value = isEnabled;

    const icon = document.getElementById('pauseSoundIcon');
    if (icon) {
        if (typeof EF_UI !== 'undefined' && EF_UI.ICONS) {
            icon.innerHTML = isEnabled ? EF_UI.ICONS.volumeOn : EF_UI.ICONS.volumeOff;
        } else {
            icon.textContent = isEnabled ? 'ON' : 'OFF';
        }
    }

    const btnOn = document.getElementById('pauseAudioBtnOn');
    const btnOff = document.getElementById('pauseAudioBtnOff');
    if (btnOn && btnOff) {
        btnOn.className = `pause-capsule-btn ${isEnabled ? 'active' : 'inactive'}`;
        btnOff.className = `pause-capsule-btn ${!isEnabled ? 'active' : 'inactive'}`;
    }
}

function openPauseMenu() {
    isMatchPaused = true;
    pauseOpenSignal.value = true;
    const modal = document.getElementById('pauseModal');
    if (modal) {
        modal.classList.remove('hidden');
    }
    updatePauseAudioUI();
    pauseFocusIdx = 0;
    pauseFocusIndexSignal.value = 0;
    updatePauseFocus();
    startPauseEmbers();

    if (typeof sfx !== 'undefined' && typeof sfx.playHit === 'function') {
        sfx.playHit(false);
    }
}

function closePauseMenu() {
    isMatchPaused = false;
    pauseOpenSignal.value = false;
    const modal = document.getElementById('pauseModal');
    if (modal) {
        modal.classList.add('hidden');
    }
    stopPauseEmbers();
}

function togglePauseMenu() {
    const modal = document.getElementById('pauseModal');
    if (!modal) return;
    if (modal.classList.contains('hidden')) {
        openPauseMenu();
    } else {
        closePauseMenu();
    }
}

function getPauseNavButtons() {
    return Array.from(document.querySelectorAll('#pauseOptionsList .stone-slab-btn'));
}

function updatePauseFocus() {
    pauseFocusIndexSignal.value = pauseFocusIdx;
    const buttons = getPauseNavButtons();
    buttons.forEach((btn, idx) => {
        btn.classList.toggle('active', idx === pauseFocusIdx);
    });
}

function initHeaderMenu() {
    const btnResume = document.getElementById('btnPauseResume');
    if (btnResume) btnResume.addEventListener('click', closePauseMenu);

    const btnClose = document.getElementById('btnPauseClose');
    if (btnClose) btnClose.addEventListener('click', closePauseMenu);

    const btnMoves = document.getElementById('btnPauseMoves');
    if (btnMoves) {
        btnMoves.addEventListener('click', () => {
            if (typeof sfx !== 'undefined' && typeof sfx.playHit === 'function') sfx.playHit(false);
            if (typeof openMovesModal === 'function') {
                openMovesModal();
            } else {
                const mm = document.getElementById('movesModal');
                if (mm) {
                    if (typeof renderMovesModalList === 'function') renderMovesModalList();
                    mm.classList.remove('hidden');
                }
            }
        });
    }

    const btnSettings = document.getElementById('btnPauseSettings');
    if (btnSettings) {
        btnSettings.addEventListener('click', () => {
            if (typeof sfx !== 'undefined' && typeof sfx.playHit === 'function') sfx.playHit(false);
            if (typeof openSettingsModal === 'function') openSettingsModal();
        });
    }

    const btnAudio = document.getElementById('btnPauseAudio');
    if (btnAudio) {
        btnAudio.addEventListener('click', () => {
            if (typeof sfx !== 'undefined') {
                const nextEnabled = !sfx.enabled;
                if (typeof sfx.setEnabled === 'function') {
                    sfx.setEnabled(nextEnabled);
                } else {
                    sfx.enabled = nextEnabled;
                    if (typeof sfx.setMasterVolume === 'function') {
                        const savedMaster = typeof settingsMasterVolSignal !== 'undefined' ? (settingsMasterVolSignal.value / 100) : 0.8;
                        sfx.setMasterVolume(sfx.enabled ? savedMaster : 0);
                    }
                }
                if (typeof settingsSoundSignal !== 'undefined') {
                    settingsSoundSignal.value = nextEnabled;
                }
                try { localStorage.setItem('ek3d_sound_enabled', String(nextEnabled)); } catch (_) {}
                updatePauseAudioUI();
                if (sfx.enabled && typeof sfx.playHit === 'function') {
                    sfx.playHit(false);
                }
            }
        });
    }

    const btnResetCam = document.getElementById('btnPauseResetCam');
    if (btnResetCam) {
        btnResetCam.addEventListener('click', () => {
            if (typeof camOrbit !== 'undefined') {
                camOrbit = { yaw: 0, pitch: 0.12 };
            }
            if (typeof sfx !== 'undefined' && typeof sfx.playHit === 'function') sfx.playHit(false);
            if (typeof spawnFloatingPopup === 'function') {
                spawnFloatingPopup(0, 'Caméra réinitialisée', '#38bdf8');
            }
            closePauseMenu();
        });
    }

    const btnRestart = document.getElementById('btnPauseRestart');
    if (btnRestart) {
        btnRestart.addEventListener('click', () => {
            closePauseMenu();
            if (typeof teardownActiveBattle === 'function') teardownActiveBattle();
            if (typeof matchState !== 'undefined' && matchState === 'campaign_level' && typeof activeCampaignEra !== 'undefined' && activeCampaignEra && typeof startCampaignEraLevel === 'function') {
                startCampaignEraLevel(activeCampaignEra);
            } else if (typeof startMatch === 'function') {
                startMatch();
            }
        });
    }

    const btnSelect = document.getElementById('btnPauseSelect');
    if (btnSelect) {
        btnSelect.addEventListener('click', () => {
            closePauseMenu();
            if (typeof teardownActiveBattle === 'function') teardownActiveBattle();
            if (typeof returnToSelect === 'function') returnToSelect();
        });
    }

    const btnMainMenu = document.getElementById('btnPauseMainMenu');
    if (btnMainMenu) {
        btnMainMenu.addEventListener('click', () => {
            closePauseMenu();
            if (typeof teardownActiveBattle === 'function') teardownActiveBattle();
            if (typeof goToMainMenu === 'function') goToMainMenu();
        });
    }

    const buttons = getPauseNavButtons();
    buttons.forEach((btn, idx) => {
        btn.addEventListener('mouseenter', () => {
            pauseFocusIdx = idx;
            updatePauseFocus();
        });
    });
}
