/* ============================================================================
 * MENU : ÉCRAN PRINCIPAL (EXTINCTION FIGHTER 3D)
 * 6 dalles de pierre : Campagne, Duel Solo, Versus Local, Entraînement,
 * Grimoire des Coups, Paramètres.
 * ============================================================================ */

const mainMenuActiveSlabSignal = UIKit.signal(0);
const mainMenuVisibleSignal = UIKit.signal(true);

const MAIN_MENU_SLAB_DEFS = [
    { id: 'btnMenuCampaign', label: 'CAMPAGNE', isDefaultActive: true },
    { id: 'btnMenuVsAI', label: 'DUEL SOLO (VS IA)' },
    { id: 'btnMenuVersus', label: 'VERSUS LOCAL (2 JOUEURS)' },
    { id: 'btnMenuTraining', label: 'ENTRAÎNEMENT' },
    { id: 'btnMenuRoster', label: 'GRIMOIRE DES COUPS' },
    { id: 'btnMenuSettings', label: 'PARAMÈTRES' }
];

function createMainMenuSlabButton(def) {
    const baseClasses = `stone-slab-btn bone-joint-slab ${def.isDefaultActive ? 'active ' : ''}w-full py-2 sm:py-2.5 px-6 flex items-center justify-center text-center relative`;

    return new UIKit.Button({
        id: def.id,
        className: baseClasses,
        children: [
            new UIKit.Text({
                tag: 'span',
                className: 'font-black tracking-widest uppercase select-none pointer-events-none drop-shadow-[0_2px_4px_rgba(0,0,0,0.9)]',
                text: def.label
            })
        ]
    });
}

function buildMainMenuFooterPromptsHTML() {
    if (typeof EF_UI !== 'undefined' && EF_UI.promptBadgeHTML) {
        return [
            EF_UI.promptBadgeHTML('[A]', 'ENTRÉE', 'VALIDER', 'text-amber-300', { gpBadgeClass: 'ef-key-gp ef-key-confirm', kbBadgeClass: 'ef-key-kb ef-key-confirm' }),
            '<span class="text-stone-600">|</span>',
            EF_UI.promptBadgeHTML('[SELECT]', 'G', 'GRIMOIRE', 'text-stone-300', { gpBadgeClass: 'ef-key-gp ef-key-alt', kbBadgeClass: 'ef-key-kb ef-key-alt' }),
            '<span class="text-stone-600">|</span>',
            EF_UI.promptBadgeHTML('[START]', 'ÉCHAP', 'PARAMÈTRES', 'text-stone-300')
        ].join('');
    }
    return '<span class="text-stone-300 font-bold">ENTRÉE : VALIDER • ÉCHAP : PARAMÈTRES</span>';
}

const mainMenuRoot = new UIKit.Fullscreen({
    id: 'mainMenu',
    tag: 'section',
    hidden: UIKit.computed(() => !mainMenuVisibleSignal.value),
    className: 'main-menu-stage-bg w-full h-full flex flex-col justify-between select-none relative z-10 overflow-hidden',
    flexDirection: 'column',
    justifyContent: 'space-between',
    children: [
        // Canvas pour les braises volcaniques flottantes
        new UIKit.Container({
            id: 'mainMenuCanvasContainer',
            className: 'absolute inset-0 pointer-events-none z-10 overflow-hidden'
        }),

        // CONTENU PRINCIPAL : 2 COLONNES (GAUCHE : BOUTONS, DROITE : LOGO EXTINCTION FIGHTER)
        new UIKit.Container({
            className: 'w-full flex-1 flex flex-col md:flex-row items-center justify-between gap-6 my-auto relative z-20 px-6 sm:px-12 lg:px-16 py-4',
            flexDirection: 'row',
            justifyContent: 'space-between',
            alignItems: 'center',
            children: [
                // COLONNE GAUCHE : 6 DALLES DE PIERRE SCULPTÉES
                new UIKit.Container({
                    className: 'w-full md:w-80 lg:w-96 flex flex-col gap-2.5 sm:gap-3 z-20 py-2 my-auto',
                    flexDirection: 'column',
                    gap: 12,
                    children: MAIN_MENU_SLAB_DEFS.map(def => createMainMenuSlabButton(def))
                }),

                // COLONNE DROITE : LOGO EXTINCTION FIGHTER
                new UIKit.Container({
                    className: 'w-full md:w-[460px] lg:w-[540px] flex items-center justify-center relative z-20 my-auto pointer-events-none',
                    children: [
                        new UIKit.Container({
                            className: 'primal-clash-logo-container w-full max-w-[500px]',
                            children: [
                                new UIKit.Image({
                                    src: 'assets/ui/primal_clash_logo.png',
                                    alt: 'Extinction Fighter',
                                    className: 'primal-clash-logo-img drop-shadow-[0_15px_35px_rgba(0,0,0,0.95)]'
                                })
                            ]
                        })
                    ]
                })
            ]
        }),

        // BARRE INFÉRIEURE UNIFIÉE
        new UIKit.Container({
            tag: 'footer',
            className: 'ef-footer-bar select-none pointer-events-none',
            flexDirection: 'row',
            justifyContent: 'space-between',
            alignItems: 'center',
            children: [
                new UIKit.Container({
                    className: 'flex-1 hidden sm:flex items-center',
                    children: [
                        new UIKit.Text({
                            tag: 'span',
                            className: 'font-cinzel text-xs font-black tracking-widest text-amber-400/90 uppercase',
                            text: 'EXTINCTION FIGHTER 3D'
                        })
                    ]
                }),
                new UIKit.Container({
                    className: 'ef-prompts-group mx-auto',
                    innerHTML: buildMainMenuFooterPromptsHTML()
                }),
                new UIKit.Container({
                    className: 'flex-1 flex justify-end items-center',
                    children: [
                        new UIKit.Text({
                            tag: 'span',
                            className: 'text-stone-400 font-chakra text-xs font-bold tracking-wider',
                            text: typeof GAME_VERSION !== 'undefined' ? GAME_VERSION : 'v0.5.0'
                        })
                    ]
                })
            ]
        })
    ]
});

mainMenuRoot.mount(document.getElementById('appMain'));

function selectMainMenuSlab(btn) {
    if (!btn) return;
    const slabButtons = document.querySelectorAll('#mainMenu .stone-slab-btn');
    slabButtons.forEach((b, idx) => {
        const isMatch = (b === btn);
        b.classList.toggle('active', isMatch);
        b.classList.toggle('selected', isMatch);
        if (isMatch) {
            mainMenuActiveSlabSignal.value = idx;
            if (typeof mainMenuFocusIdx !== 'undefined') {
                mainMenuFocusIdx = idx;
            }
        }
    });
}

const mainMenuEmberCtrl = (typeof EF_UI !== 'undefined' && EF_UI.createEmberController)
    ? EF_UI.createEmberController('mainMenuCanvas', {
        containerId: 'mainMenuCanvasContainer',
        count: 42,
        isVisibleFn: () => Boolean(mainMenuVisibleSignal.value)
    })
    : { start() {}, stop() {} };

function stopMainMenuEmberCanvas() {
    mainMenuEmberCtrl.stop();
}

function startMainMenuEmberCanvas() {
    mainMenuEmberCtrl.start();
}

function initMainMenu() {
    startMainMenuEmberCanvas();

    const slabButtons = document.querySelectorAll('#mainMenu .stone-slab-btn');
    slabButtons.forEach((btn, idx) => {
        btn.addEventListener('mouseenter', () => {
            if (mainMenuActiveSlabSignal.value !== idx) {
                if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
            }
            selectMainMenuSlab(btn);
            if (typeof setGamepadFocus === 'function') {
                setGamepadFocus(btn);
            }
        });
    });

    // 1. Campagne d'Extinction
    const btnCamp = document.getElementById('btnMenuCampaign');
    if (btnCamp) {
        btnCamp.addEventListener('click', () => {
            selectMainMenuSlab(btnCamp);
            sfx.playGong();
            gameMode = 'campaign';
            if (typeof openCampaignMap === 'function') {
                openCampaignMap();
            } else {
                startCampaignMode();
            }
        });
    }

    // 2. Duel Solo (VS IA)
    const btnVsAI = document.getElementById('btnMenuVsAI');
    if (btnVsAI) {
        btnVsAI.addEventListener('click', () => {
            selectMainMenuSlab(btnVsAI);
            sfx.playHit(false);
            if (typeof pendingCampaignEra !== 'undefined') pendingCampaignEra = null;
            gameMode = 'cpu';
            goToSelectScreen();
        });
    }

    // 3. Versus Local (2 Joueurs)
    const btnVersus = document.getElementById('btnMenuVersus');
    if (btnVersus) {
        btnVersus.addEventListener('click', () => {
            selectMainMenuSlab(btnVersus);
            sfx.playHit(false);
            if (typeof pendingCampaignEra !== 'undefined') pendingCampaignEra = null;
            gameMode = 'pvp';
            goToSelectScreen();
        });
    }

    // 4. Entraînement
    const btnTrain = document.getElementById('btnMenuTraining');
    if (btnTrain) {
        btnTrain.addEventListener('click', () => {
            selectMainMenuSlab(btnTrain);
            sfx.playHit(false);
            if (typeof pendingCampaignEra !== 'undefined') pendingCampaignEra = null;
            gameMode = 'practice';
            goToSelectScreen();
        });
    }

    // 5. Grimoire des Coups (modale complète des attaques & supers)
    const btnRoster = document.getElementById('btnMenuRoster');
    if (btnRoster) {
        btnRoster.addEventListener('click', () => {
            selectMainMenuSlab(btnRoster);
            sfx.playHit(false);
            if (typeof openMovesModal === 'function') {
                openMovesModal();
            }
        });
    }

    // 6. Paramètres
    const btnSettings = document.getElementById('btnMenuSettings');
    if (btnSettings) {
        btnSettings.addEventListener('click', () => {
            selectMainMenuSlab(btnSettings);
            sfx.playHit(false);
            openSettingsModal();
        });
    }
}

function startCampaignMode() {
    gameMode = 'campaign';
    campaignStage = 1;

    const available = [];
    for (let i = 0; i < DINO_ROSTER.length; i++) {
        const d = DINO_ROSTER[i];
        if (!d.isBoss && (!d.isUnlockable || isFighterUnlocked(d.id))) {
            available.push(i);
        }
    }
    for (let i = available.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [available[i], available[j]] = [available[j], available[i]];
    }
    campaignOpponents = available.slice(0, 5);

    if (campaignOpponents[0] === p1ChoiceIndex) {
        for (let k = 0; k < available.length; k++) {
            if (available[k] !== p1ChoiceIndex) {
                campaignOpponents[0] = available[k];
                break;
            }
        }
    }

    goToSelectScreen();
}

function goToMainMenu() {
    if (typeof pendingCampaignEra !== 'undefined') pendingCampaignEra = null;
    if (typeof teardownActiveBattle === 'function') {
        teardownActiveBattle();
    }
    matchState = 'main_menu';
    mainMenuVisibleSignal.value = true;

    const mm = document.getElementById('mainMenu');
    if (mm) {
        mm.style.display = '';
        mm.classList.remove('hidden');
    }
    const campEl = document.getElementById('campaignScreen');
    if (campEl) campEl.classList.add('hidden');
    const selEl = document.getElementById('selectScreen');
    if (selEl) selEl.classList.add('hidden');
    const arEl = document.getElementById('arenaScreen');
    if (arEl) arEl.classList.add('hidden');
    const btEl = document.getElementById('battleScreen');
    if (btEl) {
        btEl.classList.add('hidden');
        btEl.classList.remove('flex');
    }
    const pmm = document.getElementById('postMatchMenu');
    if (pmm) pmm.classList.add('hidden');

    startMainMenuEmberCanvas();
    if (typeof stopSelectScreenEmberCanvas === 'function') {
        stopSelectScreenEmberCanvas();
    }
    if (typeof stopArenaEmberCanvas === 'function') {
        stopArenaEmberCanvas();
    }
    if (typeof stopCampaignEmberCanvas === 'function') {
        stopCampaignEmberCanvas();
    }

    const menuButtons = typeof getMainMenuNavElements === 'function' ? getMainMenuNavElements() : Array.from(document.querySelectorAll('#mainMenu .stone-slab-btn'));
    if (typeof mainMenuFocusIdx === 'number' && menuButtons[mainMenuFocusIdx]) {
        selectMainMenuSlab(menuButtons[mainMenuFocusIdx]);
        if (typeof setGamepadFocus === 'function') setGamepadFocus(menuButtons[mainMenuFocusIdx]);
    } else if (menuButtons.length > 0) {
        selectMainMenuSlab(menuButtons[0]);
        if (typeof setGamepadFocus === 'function') setGamepadFocus(menuButtons[0]);
    }
}
