/* ============================================================================
 * MENU : GRIMOIRE DES COMBATTANTS & SUPERS (EXTINCTION FIGHTER 3D)
 * Visual Language #1 : Dalle monolithe (settings_main_slab.png), plaque titre
 * sculptée, onglets en pierre (Combattants / Système de Combat), fiches PNG.
 * ============================================================================ */

const movesModalOpenSignal = UIKit.signal(false);
const movesActiveTabSignal = UIKit.signal('roster'); // 'roster' | 'system'

function _movesIcon(name, fallback = '') {
    return (typeof EF_UI !== 'undefined' && EF_UI.ICONS && EF_UI.ICONS[name]) ? EF_UI.ICONS[name] : fallback;
}

const movesTitlePlaqueHTML = (typeof EF_UI !== 'undefined' && EF_UI.titlePlaqueHTML)
    ? EF_UI.titlePlaqueHTML({ tag: 'h3', title: 'GRIMOIRE', subtitle: 'COMBATTANTS & COUPS', size: 'sm' })
    : '<h3 class="mk-title text-lg sm:text-xl font-black text-amber-300">GRIMOIRE DES COMBATTANTS</h3>';

const movesModalRoot = new UIKit.Dialog({
    id: 'movesModal',
    open: movesModalOpenSignal,
    className: 'hidden fixed inset-0 bg-black/90 backdrop-blur-md z-50 flex items-center justify-center p-3 sm:p-5 select-none',
    children: [
        new UIKit.Container({
            className: 'max-w-4xl w-full max-h-[90vh] flex flex-col relative',
            children: [
                new UIKit.Container({
                    className: 'flex items-center justify-center relative mb-1 shrink-0',
                    children: [
                        new UIKit.Container({
                            className: 'flex justify-center',
                            innerHTML: movesTitlePlaqueHTML
                        }),
                        new UIKit.Button({
                            id: 'btnCloseMoves',
                            className: 'ef-btn-compact absolute right-0 top-1/2 -translate-y-1/2 text-amber-200',
                            innerHTML: `${_movesIcon('close', '✕')} <span class="hidden sm:inline">FERMER</span>`
                        })
                    ]
                }),
                new UIKit.Container({
                    className: 'settings-tabs-row',
                    children: [
                        new UIKit.Button({
                            id: 'btnMovesTabRoster',
                            className: 'settings-tab-btn active',
                            text: 'COMBATTANTS'
                        }),
                        new UIKit.Button({
                            id: 'btnMovesTabSystem',
                            className: 'settings-tab-btn',
                            text: 'SYSTÈME DE COMBAT'
                        })
                    ]
                }),
                new UIKit.Card({
                    className: 'ef-slab-panel w-full flex-1 min-h-0 flex flex-col overflow-hidden p-4 sm:p-5',
                    create3DMesh: false,
                    children: [
                        new UIKit.Container({
                            id: 'movesModalScrollBody',
                            className: 'flex-1 min-h-0 overflow-y-auto pr-1 space-y-3 text-xs sm:text-sm',
                            children: [
                                new UIKit.Container({
                                    id: 'movesTabRosterPanel',
                                    children: [
                                        new UIKit.Container({
                                            id: 'modalRosterMoves',
                                            className: 'grid grid-cols-1 md:grid-cols-2 gap-3'
                                        })
                                    ]
                                }),
                                new UIKit.Container({
                                    id: 'movesTabSystemPanel',
                                    className: 'hidden space-y-3',
                                    children: [
                                        new UIKit.Card({
                                            className: 'ef-stat-plaque p-4',
                                            create3DMesh: false,
                                            children: [
                                                new UIKit.Text({
                                                    tag: 'h4',
                                                    className: 'font-cinzel font-black text-amber-300 uppercase text-sm mb-2.5 block',
                                                    text: 'SYSTÈME DE COMBAT : PALETTE, PARADES & SUPERS'
                                                }),
                                                new UIKit.Container({
                                                    className: 'space-y-2 text-stone-200 text-xs leading-relaxed font-chakra',
                                                    innerHTML: `
                                                        <ul class="space-y-2">
                                                            <li><strong class="text-amber-300">Frappe Légère [F / X] :</strong> Rapide et directionnelle — <em>Haut</em>, <em>Avant</em>, <em>Neutre</em> (enchaînement <code>F → F</code>), <em>Arrière</em>, <em>Bas</em> et <em>Aérien</em>.</li>
                                                            <li><strong class="text-orange-300">Frappe Lourde [G / Y] :</strong> Coups lourds dévastateurs — <em>Neutre</em>, <em>Avant Bélier</em>, <em>Anti-Air Haut</em>, <em>Balayage Bas</em> (mise au sol) et <em>Piqué Aérien</em>.</li>
                                                            <li><strong class="text-purple-300">Spécial 1 [H / B] &amp; Spécial 2 [T ou Bas+H / Bas+B] :</strong> Les deux attaques signatures uniques propres à chaque espèce.</li>
                                                            <li><strong class="text-red-300">Chope Imparable [V ou Garde+F / LB+X] :</strong> Saisie au corps-à-corps qui brise toute garde et projette l'adversaire.</li>
                                                            <li><strong class="text-sky-300">Garde 3-Voies &amp; Parade Parfaite [Shift / LB] :</strong> Déploie une <em>Armure Ostéodermique 3D</em> (Haute / Milieu / Basse). <strong>Parade Parfaite</strong> au dernier instant = <strong>0 dégât</strong>, <strong>0 usure</strong>, <strong>+15% Rage</strong> et <strong>déviation</strong>.</li>
                                                            <li><strong class="text-amber-200">Contre-Attaque &amp; Combos :</strong> Interrompre un coup adverse pendant son amorce inflige <strong>+20% dégâts</strong>. Enchaînez <code>Légère → Lourde → Spécial → Super</code> sur coup confirmé.</li>
                                                            <li><strong class="text-red-400">PRIMAL SUPER [R / RT] (100% Rage) :</strong> Déclenche un <strong>Super Flash</strong> cinématique, annulable depuis un combo, et provoque un <strong>EXTINCTION FINISH !</strong> sur K.O. final.</li>
                                                            <li><strong class="text-emerald-300">Saut [ESPACE / A] &amp; Dash [E / Double-tap ◀ ▶ / RB] :</strong> Saut dédié et ruée / esquive directionnelle.</li>
                                                        </ul>
                                                    `
                                                })
                                            ]
                                        })
                                    ]
                                })
                            ]
                        })
                    ]
                })
            ]
        })
    ]
});

movesModalRoot.mount(document.getElementById('appMain'), 'afterend');

function setMovesModalTab(tab) {
    const nextTab = tab === 'system' ? 'system' : 'roster';
    movesActiveTabSignal.value = nextTab;
    const rosterPanel = document.getElementById('movesTabRosterPanel');
    const systemPanel = document.getElementById('movesTabSystemPanel');
    const btnRoster = document.getElementById('btnMovesTabRoster');
    const btnSystem = document.getElementById('btnMovesTabSystem');

    if (rosterPanel) rosterPanel.classList.toggle('hidden', nextTab !== 'roster');
    if (systemPanel) systemPanel.classList.toggle('hidden', nextTab !== 'system');
    if (btnRoster) btnRoster.classList.toggle('active', nextTab === 'roster');
    if (btnSystem) btnSystem.classList.toggle('active', nextTab === 'system');
}

function renderMovesModalList() {
    const modalListNode = UIKit.getElementById('modalRosterMoves');
    if (!modalListNode) return;
    modalListNode.clearChildren();

    const lockIc = _movesIcon('lock', 'VERROUILLÉ');

    DINO_ROSTER.forEach(d => {
        if (d.isUnlockable && !isFighterUnlocked(d.id)) {
            const reqEraId = (typeof UNLOCKABLE_FIGHTER_ERAS !== 'undefined' && UNLOCKABLE_FIGHTER_ERAS[d.id]) || null;
            const reqEra = (reqEraId && typeof CAMPAIGN_ERAS !== 'undefined')
                ? CAMPAIGN_ERAS.find(e => e.id === reqEraId)
                : null;
            const unlockHint = reqEra
                ? `Conquérez l'Ère ${reqEra.id} (${reqEra.name}) en Campagne pour déverrouiller ce combattant et son grimoire.`
                : "Triomphez de la Campagne d'Extinction pour déverrouiller ce combattant et son grimoire.";
            modalListNode.add(new UIKit.Card({
                className: 'ef-stat-plaque p-4 border border-amber-500/30 border-dashed text-center flex flex-col items-center justify-center py-5 opacity-80',
                children: [
                    new UIKit.Container({ className: 'text-amber-400 mb-1.5', innerHTML: lockIc }),
                    new UIKit.Text({ tag: 'span', className: 'mk-title font-black text-amber-300 text-sm', text: '??? (COMBATTANT DÉBLOQUABLE)' }),
                    new UIKit.Text({
                        tag: 'span',
                        className: 'text-[11px] text-stone-400 mt-1 max-w-xs font-chakra',
                        text: unlockHint
                    })
                ]
            }));
            return;
        }

        const portraitUrl = (typeof getFighterPortraitUrl === 'function')
            ? getFighterPortraitUrl(d.id)
            : `assets/portraits/${d.id}.png`;
        const superSpec = (typeof getSuperSpec === 'function') ? getSuperSpec(d.id) : null;
        const sp1Label = (d.special1Name || 'Technique Spéciale 1').replace(/\s*\(H\)\s*$/i, '');
        const sp2Label = (d.special2Name || 'Technique Spéciale 2').replace(/\s*\(T\)\s*$/i, '');
        const superName = (superSpec && superSpec.name)
            ? superSpec.name
            : (d.fatalityName || 'Primal Super').replace(/\s*\(R\)\s*$/i, '');
        const superDesc = (superSpec && superSpec.subtitle)
            ? superSpec.subtitle
            : (d.fatalityDesc || 'Super attaque signature déclenchant un Extinction Finish sur K.O. final.');

        const cardChildren = [
            new UIKit.Container({
                className: 'flex items-center gap-3',
                children: [
                    new UIKit.Container({
                        className: 'w-11 h-11 rounded-lg overflow-hidden border border-amber-500/60 bg-stone-950 shrink-0',
                        children: [
                            new UIKit.Image({
                                src: portraitUrl,
                                alt: d.name,
                                className: 'w-full h-full object-cover'
                            })
                        ]
                    }),
                    new UIKit.Container({
                        className: 'flex-1 min-w-0',
                        children: [
                            new UIKit.Container({
                                className: 'flex items-center justify-between gap-2',
                                children: [
                                    new UIKit.Text({ tag: 'span', className: 'mk-title font-black text-amber-300 text-sm truncate min-w-0', text: d.name }),
                                    new UIKit.Container({
                                        className: 'flex items-center gap-1.5 shrink-0',
                                        children: [
                                            ...(d.isUnlockable ? [new UIKit.Badge({
                                                className: 'px-1.5 py-0.5 rounded bg-amber-500/90 text-stone-950 text-[9px] font-bold uppercase shrink-0',
                                                text: 'Débloqué'
                                            })] : []),
                                            new UIKit.Badge({ className: 'text-[10px] font-chakra font-bold px-2 py-0.5 rounded bg-stone-900 border border-stone-600 text-stone-200 shrink-0', text: d.role })
                                        ]
                                    })
                                ]
                            }),
                            new UIKit.Text({
                                tag: 'p',
                                className: 'text-[11px] text-stone-300 mt-0.5 truncate',
                                text: d.moveStyle || ''
                            })
                        ]
                    })
                ]
            }),
            new UIKit.Container({
                tag: 'ul',
                className: 'mt-2.5 pt-2 border-t border-stone-700/70 space-y-1 text-xs font-chakra',
                innerHTML: `
                    <li><strong class="text-stone-300">Spécial 1 [H] :</strong> <span class="text-amber-300 font-bold">${sp1Label}</span></li>
                    <li><strong class="text-stone-300">Spécial 2 [T / Bas+H] :</strong> <span class="text-orange-300 font-bold">${sp2Label}</span></li>
                    <li><strong class="text-stone-300">Primal Super [R] :</strong> <span class="text-red-400 font-bold">${superName}</span> — <span class="text-stone-300">${superDesc}</span></li>
                `
            })
        ];

        modalListNode.add(new UIKit.Card({
            className: 'ef-stat-plaque p-3 relative overflow-hidden',
            create3DMesh: false,
            children: cardChildren
        }));
    });
}

function openMovesModal() {
    renderMovesModalList();
    setMovesModalTab('roster');
    movesModalOpenSignal.value = true;
    const modal = document.getElementById('movesModal');
    if (modal) modal.classList.remove('hidden');
}

function closeMovesModal() {
    movesModalOpenSignal.value = false;
    const modal = document.getElementById('movesModal');
    if (modal) modal.classList.add('hidden');
    const settingsModal = document.getElementById('settingsModal');
    const isSettingsOpen = settingsModal && !settingsModal.classList.contains('hidden');
    if (!isSettingsOpen && typeof isMatchPaused !== 'undefined' && isMatchPaused) {
        const pauseModal = document.getElementById('pauseModal');
        if (pauseModal) {
            pauseModal.classList.remove('hidden');
            if (typeof updatePauseFocus === 'function') updatePauseFocus();
        }
    }
}

function initMovesModal() {
    renderMovesModalList();

    const btnClose = document.getElementById('btnCloseMoves');
    if (btnClose) {
        btnClose.addEventListener('click', () => {
            if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
            closeMovesModal();
        });
    }

    const btnTabRoster = document.getElementById('btnMovesTabRoster');
    if (btnTabRoster) {
        btnTabRoster.addEventListener('click', () => {
            if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
            setMovesModalTab('roster');
        });
    }

    const btnTabSystem = document.getElementById('btnMovesTabSystem');
    if (btnTabSystem) {
        btnTabSystem.addEventListener('click', () => {
            if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
            setMovesModalTab('system');
        });
    }
}
