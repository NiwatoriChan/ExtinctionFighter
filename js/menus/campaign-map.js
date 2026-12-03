/* ============================================================================
 * MENU : CARTE DU MONDE DE CAMPAGNE (EXTINCTION FIGHTER 3D)
 * Visual Language #1 : Plaque titre sculptée, dossier géologique sur dalle
 * monolithe avec bouton d'action épinglé en bas, nœuds ancrés sur le parchemin.
 * ============================================================================ */

var selectedEraIndexSignal = UIKit.signal(0);
var campaignMapVisibleSignal = UIKit.signal(false);
window.selectedEraIndexSignal = selectedEraIndexSignal;
window.campaignMapVisibleSignal = campaignMapVisibleSignal;

let campaignMapRoot = null;

function getLocalizedArenaTitle(era) {
    if (!era) return 'ARÈNE';
    if (typeof ARENA_DESCRIPTIONS !== 'undefined' && era.arenaId && ARENA_DESCRIPTIONS[era.arenaId]) {
        return ARENA_DESCRIPTIONS[era.arenaId].title;
    }
    if (era.reward && era.reward.arenaName) {
        return era.reward.arenaName.toUpperCase();
    }
    return String(era.arenaId || 'ARÈNE').toUpperCase();
}

function buildCampaignFooterPromptsHTML() {
    if (typeof EF_UI !== 'undefined' && EF_UI.promptBadgeHTML) {
        return [
            EF_UI.promptBadgeHTML('[A]', 'ENTRÉE', 'LANCER', 'text-sky-300', { gpBadgeClass: 'ef-key-gp ef-key-confirm', kbBadgeClass: 'ef-key-kb ef-key-confirm' }),
            '<span class="text-stone-600">|</span>',
            EF_UI.promptBadgeHTML('[B]', 'ÉCHAP', 'RETOUR', 'text-red-300', { gpBadgeClass: 'ef-key-gp ef-key-back', kbBadgeClass: 'ef-key-kb ef-key-back' }),
            '<span class="text-stone-600 hidden sm:inline">|</span>',
            EF_UI.promptBadgeHTML('[LS / ◀ ▶]', '◀ ▶', 'ÈRE', 'text-amber-300', { gpBadgeClass: 'ef-key-gp ef-key-alt', kbBadgeClass: 'ef-key-kb ef-key-alt' }),
            '<span class="text-stone-600 hidden sm:inline">|</span>',
            EF_UI.promptBadgeHTML('[Y]', 'H', 'COMBATTANT', 'text-emerald-300', { gpBadgeClass: 'ef-key-gp', kbBadgeClass: 'ef-key-kb' })
        ].join('');
    }
    return '<span class="text-stone-300 font-bold">◀ ▶ ÈRE • ENTRÉE : LANCER • H : COMBATTANT • ÉCHAP : RETOUR</span>';
}

const campaignEmberCtrl = (typeof EF_UI !== 'undefined' && EF_UI.createEmberController)
    ? EF_UI.createEmberController('campaignScreenCanvas', {
        containerId: 'campaignScreenCanvasContainer',
        count: 28,
        isVisibleFn: () => Boolean(campaignMapVisibleSignal.value)
    })
    : { start() {}, stop() {} };

function startCampaignEmberCanvas() {
    campaignEmberCtrl.start();
}

function stopCampaignEmberCanvas() {
    campaignEmberCtrl.stop();
}

function buildCampaignMapUIKit() {
    const ic = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS : {};
    const headerTitleHTML = (typeof EF_UI !== 'undefined' && EF_UI.titlePlaqueHTML)
        ? EF_UI.titlePlaqueHTML({ tag: 'h1', title: "CAMPAGNE D'EXTINCTION", size: 'lg' })
        : "<h1 class='font-cinzel text-2xl font-black text-amber-200 uppercase'>CAMPAGNE D'EXTINCTION</h1>";

    // 1. EN-TÊTE SUR UNE LIGNE
    const header = new UIKit.Container({
        tag: 'header',
        className: 'w-full flex flex-col items-center justify-center pt-2 pb-1 z-20 shrink-0 text-center',
        children: [
            new UIKit.Container({
                className: 'flex justify-center',
                innerHTML: headerTitleHTML
            }),
            new UIKit.Container({
                className: 'flex items-center justify-center gap-3 mt-1',
                children: [
                    new UIKit.Container({ className: 'w-14 sm:w-28 h-0.5 bg-gradient-to-r from-transparent to-amber-500' }),
                    new UIKit.Text({
                        tag: 'span',
                        className: 'font-chakra font-bold text-xs sm:text-sm text-amber-300 tracking-[0.16em] uppercase whitespace-nowrap',
                        text: UIKit.computed(() => {
                            let cleared = 0;
                            let stars = 0;
                            const total = typeof CAMPAIGN_ERAS !== 'undefined' ? CAMPAIGN_ERAS.length : 13;
                            if (typeof CAMPAIGN_ERAS !== 'undefined') {
                                CAMPAIGN_ERAS.forEach(e => {
                                    if (isEraCleared(e.id)) cleared++;
                                    if (typeof getEraStars === 'function') stars += getEraStars(e.id);
                                });
                            }
                            return `LA ROUTE DU TEMPS • ${cleared} / ${total} ÈRES CONQUISES • ${stars} / ${total * 3} ★`;
                        })
                    }),
                    new UIKit.Container({ className: 'w-14 sm:w-28 h-0.5 bg-gradient-to-l from-transparent to-amber-500' })
                ]
            })
        ]
    });

    // 2. PANNEAU DE GAUCHE : DOSSIER AVEC HAUT ÉPINGLÉ, MILIEU SCROLLABLE, BAS ÉPINGLÉ
    const dossierTablet = new UIKit.Card({
        id: 'campaignDossierTablet',
        className: 'w-full lg:w-[400px] h-full min-h-0 flex flex-col p-4 sm:p-5 ef-slab-panel relative z-20 overflow-hidden',
        create3DMesh: false,
        children: [
            // 2a. Haut épinglé : Statut + Nom + Emblème + Arène localisée
            new UIKit.Container({
                className: 'shrink-0',
                children: [
                    new UIKit.Container({
                        className: 'flex items-center justify-between gap-2',
                        children: [
                            new UIKit.Text({
                                tag: 'span',
                                className: 'font-chakra text-[10px] sm:text-xs font-bold text-amber-400 uppercase tracking-widest',
                                text: 'DOSSIER GÉOLOGIQUE'
                            }),
                            new UIKit.Badge({
                                id: 'dossierStatusBadge',
                                className: UIKit.computed(() => {
                                    const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                                    if (isEraCleared(era.id)) return 'px-2 py-0.5 rounded bg-emerald-950/90 border border-emerald-500 text-emerald-300 font-chakra font-bold text-[10px] uppercase shadow';
                                    if (isEraUnlocked(era.id)) return 'px-2 py-0.5 rounded bg-amber-950/90 border border-amber-500 text-amber-300 font-chakra font-bold text-[10px] uppercase shadow';
                                    return 'px-2 py-0.5 rounded bg-stone-900 border border-stone-600 text-stone-400 font-chakra font-bold text-[10px] uppercase shadow';
                                }),
                                text: UIKit.computed(() => {
                                    const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                                    if (isEraCleared(era.id)) {
                                        const st = typeof getEraStars === 'function' ? getEraStars(era.id) : 3;
                                        const hs = typeof getEraHighScore === 'function' ? getEraHighScore(era.id) : 0;
                                        return hs > 0 ? `CONQUIS • ${st}/3 ★ • ${hs.toLocaleString()} PTS` : `CONQUIS • ${st}/3 ★`;
                                    }
                                    if (isEraUnlocked(era.id)) return 'DISPONIBLE';
                                    return 'VERROUILLÉE';
                                })
                            })
                        ]
                    }),
                    new UIKit.Text({
                        id: 'dossierPeriodName',
                        tag: 'h2',
                        className: 'font-cinzel font-black text-lg sm:text-xl text-amber-100 uppercase tracking-wider drop-shadow mt-1 leading-tight',
                        text: UIKit.computed(() => CAMPAIGN_ERAS[selectedEraIndexSignal.value].name)
                    }),
                    new UIKit.Text({
                        id: 'dossierPeriodSub',
                        tag: 'div',
                        className: 'font-chakra font-bold text-[11px] text-amber-400/90 uppercase tracking-wider mb-2',
                        text: UIKit.computed(() => `${CAMPAIGN_ERAS[selectedEraIndexSignal.value].subtitle} (${CAMPAIGN_ERAS[selectedEraIndexSignal.value].periodYears})`)
                    }),
                    new UIKit.Container({
                        className: 'w-full h-24 sm:h-28 rounded-xl border border-amber-500/55 overflow-hidden relative shadow-lg bg-stone-950/95 flex items-center justify-center p-2',
                        children: [
                            new UIKit.Image({
                                id: 'dossierEraLogoImg',
                                className: 'w-full h-full object-contain filter drop-shadow-[0_0_12px_rgba(245,158,11,0.65)]',
                                src: UIKit.computed(() => CAMPAIGN_ERAS[selectedEraIndexSignal.value].logo),
                                alt: "Emblème de l'Ère"
                            }),
                            new UIKit.Container({
                                className: 'absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-black/25 pointer-events-none'
                            }),
                            new UIKit.Container({
                                className: 'absolute bottom-1.5 left-2 right-2 flex items-center justify-between',
                                children: [
                                    new UIKit.Badge({
                                        className: 'px-2 py-0.5 rounded bg-stone-950/90 border border-amber-500/70 text-amber-200 font-chakra font-bold text-[10px] uppercase shadow truncate max-w-full',
                                        text: UIKit.computed(() => `ARÈNE : ${getLocalizedArenaTitle(CAMPAIGN_ERAS[selectedEraIndexSignal.value])}`)
                                    })
                                ]
                            })
                        ]
                    })
                ]
            }),

            // 2b. Milieu scrollable : Description, Programme des Vagues, Récompenses
            new UIKit.Container({
                className: 'flex-1 min-h-0 overflow-y-auto pr-1 space-y-2.5 my-2.5',
                children: [
                    new UIKit.Text({
                        id: 'dossierDesc',
                        tag: 'p',
                        className: 'font-chakra text-xs text-stone-200 leading-relaxed italic border-b border-stone-700/60 pb-2',
                        text: UIKit.computed(() => CAMPAIGN_ERAS[selectedEraIndexSignal.value].description)
                    }),
                    new UIKit.Container({
                        className: 'ef-stat-plaque space-y-1.5 p-3',
                        children: [
                            new UIKit.Text({
                                tag: 'div',
                                className: 'font-chakra text-[10px] font-bold text-amber-400 uppercase tracking-widest',
                                text: 'PROGRAMME DU NIVEAU :'
                            }),
                            new UIKit.Text({
                                tag: 'div',
                                className: 'font-chakra text-xs text-stone-200 font-bold leading-snug',
                                text: UIKit.computed(() => {
                                    const w1 = CAMPAIGN_ERAS[selectedEraIndexSignal.value].waves[0];
                                    const sp = w1.members ? w1.members.map(m => m.enemyDisplayName).join(' + ') : w1.enemyDisplayName;
                                    return `• Vague 1 : ${w1.name}${sp ? ` (${sp})` : ''}`;
                                })
                            }),
                            new UIKit.Text({
                                tag: 'div',
                                className: 'font-chakra text-xs text-amber-200 font-bold leading-snug',
                                text: UIKit.computed(() => {
                                    const w2 = CAMPAIGN_ERAS[selectedEraIndexSignal.value].waves[1];
                                    const sp = w2.members ? w2.members.map(m => m.enemyDisplayName).join(' & ') : w2.enemyDisplayName;
                                    return `• Vague 2 : ${w2.name}${sp ? ` (${sp})` : ''}`;
                                })
                            }),
                            new UIKit.Text({
                                tag: 'div',
                                className: UIKit.computed(() => {
                                    const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                                    const hasDemi = era && era.waves && era.waves.some(w => w.isDemiBoss);
                                    return hasDemi ? 'font-chakra text-xs text-orange-300 font-bold leading-snug' : 'hidden';
                                }),
                                text: UIKit.computed(() => {
                                    const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                                    const demi = era && era.waves ? era.waves.find(w => w.isDemiBoss) : null;
                                    return demi ? `• Demi-Boss : ${demi.bossName}` : '';
                                })
                            }),
                            new UIKit.Text({
                                tag: 'div',
                                className: 'font-chakra text-xs text-red-400 font-bold leading-snug',
                                text: UIKit.computed(() => {
                                    const waves = CAMPAIGN_ERAS[selectedEraIndexSignal.value].waves;
                                    const boss = waves[waves.length - 1];
                                    return `• Boss Apex : ${boss.bossName}`;
                                })
                            }),
                            new UIKit.Text({
                                tag: 'div',
                                className: 'font-chakra text-[11px] text-sky-300 font-bold leading-snug pt-1 border-t border-stone-700/70',
                                text: UIKit.computed(() => {
                                    const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                                    return era.hazard ? `Mécanique : ${era.hazard.name} — ${era.hazard.desc}` : '';
                                })
                            }),
                            new UIKit.Text({
                                tag: 'div',
                                className: 'font-chakra text-[10px] text-amber-300/90 font-bold leading-snug',
                                text: UIKit.computed(() => {
                                    const waves = CAMPAIGN_ERAS[selectedEraIndexSignal.value].waves;
                                    const boss = waves[waves.length - 1];
                                    return boss.phase2Desc ? `Phase 2 : ${boss.phase2Desc}` : '';
                                })
                            })
                        ]
                    }),
                    new UIKit.Container({
                        className: 'ef-stat-plaque p-3 space-y-2',
                        children: [
                            new UIKit.Container({
                                className: 'font-chakra text-[10px] font-bold text-amber-300 uppercase tracking-widest flex items-center justify-between',
                                children: [
                                    new UIKit.Text({ tag: 'span', text: 'RÉCOMPENSES DU NIVEAU' }),
                                    new UIKit.Text({
                                        tag: 'span',
                                        className: UIKit.computed(() => {
                                            const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                                            return isEraCleared(era.id) ? 'text-emerald-400 font-bold' : 'text-stone-400';
                                        }),
                                        text: UIKit.computed(() => {
                                            const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                                            return isEraCleared(era.id) ? 'DÉBLOQUÉES' : 'À CONQUÉRIR';
                                        })
                                    })
                                ]
                            }),
                            new UIKit.Container({
                                className: 'flex items-center gap-3',
                                children: [
                                    new UIKit.Container({
                                        className: 'w-10 h-10 rounded-lg overflow-hidden border border-amber-500/75 bg-stone-900 shrink-0 shadow',
                                        children: [
                                            new UIKit.Image({
                                                className: 'w-full h-full object-cover',
                                                src: UIKit.computed(() => CAMPAIGN_ERAS[selectedEraIndexSignal.value].reward.fighterPortrait),
                                                alt: 'Récompense Combattant'
                                            })
                                        ]
                                    }),
                                    new UIKit.Container({
                                        className: 'flex flex-col text-left min-w-0',
                                        children: [
                                            new UIKit.Text({
                                                tag: 'span',
                                                className: 'font-cinzel font-black text-xs text-amber-200 uppercase truncate',
                                                text: UIKit.computed(() => {
                                                    const r = CAMPAIGN_ERAS[selectedEraIndexSignal.value].reward;
                                                    return r.extraFighterName
                                                        ? `Combattants : ${r.fighterName} & ${r.extraFighterName}`
                                                        : `Combattant : ${r.fighterName}`;
                                                })
                                            }),
                                            new UIKit.Text({
                                                tag: 'span',
                                                className: 'font-chakra text-[11px] text-stone-300 font-bold truncate',
                                                text: UIKit.computed(() => `Arène : ${CAMPAIGN_ERAS[selectedEraIndexSignal.value].reward.arenaName}`)
                                            })
                                        ]
                                    })
                                ]
                            })
                        ]
                    })
                ]
            }),

            // 2c. Bas épinglé : Sélecteur rapide de Combattant + Bouton Commencer toujours visibles
            new UIKit.Container({
                className: 'shrink-0 pt-2 border-t border-stone-700/70 space-y-2',
                children: [
                    new UIKit.Container({
                        className: 'ef-stat-plaque flex items-center justify-between px-3 py-2',
                        children: [
                            new UIKit.Container({
                                className: 'flex items-center gap-2 min-w-0',
                                children: [
                                    new UIKit.Container({
                                        className: 'text-sky-400 shrink-0',
                                        innerHTML: ic.fighter || ''
                                    }),
                                    new UIKit.Container({
                                        className: 'flex flex-col text-left min-w-0',
                                        children: [
                                            new UIKit.Text({ tag: 'span', className: 'text-[9px] font-chakra text-stone-400 font-bold uppercase leading-none', text: 'VOTRE COMBATTANT :' }),
                                            new UIKit.Text({
                                                tag: 'span',
                                                className: 'font-cinzel font-black text-xs text-amber-200 uppercase truncate mt-0.5',
                                                text: UIKit.computed(() => {
                                                    const d = DINO_ROSTER[p1ChoiceIndex] || DINO_ROSTER[0];
                                                    return d ? d.name : 'T-REX';
                                                })
                                            })
                                        ]
                                    })
                                ]
                            }),
                            new UIKit.Button({
                                id: 'btnCampaignCycleHero',
                                className: 'ef-btn-compact text-amber-200 shrink-0',
                                innerHTML: `${ic.refresh || ''} <span>CHANGER</span>`,
                                onClick: () => {
                                    cyclePlayerHero();
                                }
                            })
                        ]
                    }),

                    new UIKit.Button({
                        id: 'btnEnterPeriod',
                        className: UIKit.computed(() => {
                            const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                            const unlocked = isEraUnlocked(era.id);
                            if (!unlocked) {
                                return 'ef-btn-slab is-disabled w-full';
                            }
                            return 'ef-btn-slab ef-btn-slab-cta w-full';
                        }),
                        text: UIKit.computed(() => {
                            const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                            if (!isEraUnlocked(era.id)) return "TERMINER L'ÈRE PRÉCÉDENTE";
                            if (isEraCleared(era.id)) return 'REJOUER LE NIVEAU';
                            return 'COMMENCER LE NIVEAU';
                        }),
                        onClick: () => {
                            const era = CAMPAIGN_ERAS[selectedEraIndexSignal.value];
                            if (!isEraUnlocked(era.id)) {
                                sfx.playCooldownWarning();
                                if (typeof spawnFloatingPopup === 'function') {
                                    spawnFloatingPopup(0, "Cette ère est verrouillée ! Triomphez d'abord de l'ère précédente.", '#ef4444');
                                }
                                return;
                            }
                            enterSelectedEra(era);
                        }
                    })
                ]
            })
        ]
    });

    // 3. CARTE INTERACTIVE CENTRALE : PARCHEMIN DE PANGÉE
    const mapContainer = new UIKit.Container({
        id: 'campaignParchmentMap',
        className: 'flex-1 h-full min-h-[380px] parchment-map-bg p-3 relative flex flex-col justify-between overflow-hidden shadow-2xl',
        children: [
            new UIKit.Image({
                src: 'assets/mockups/campaign_parchment_clean.jpg',
                alt: 'Carte de la Pangée',
                className: 'absolute inset-0 w-full h-full object-cover filter contrast-105 brightness-95 pointer-events-none'
            }),
            new UIKit.Container({ className: 'parchment-texture-overlay' }),

            new UIKit.Svg({
                className: 'absolute inset-0 w-full h-full pointer-events-none z-10',
                svg: (() => {
                    const eras = typeof CAMPAIGN_ERAS !== 'undefined' ? CAMPAIGN_ERAS : [];
                    const pts = eras.map((e, i) => `${i === 0 ? 'M' : 'L'}${Math.round(e.mapX * 10)} ${Math.round(e.mapY * 6)}`).join(' ');
                    const circles = eras.map(e => `<circle cx="${Math.round(e.mapX * 10)}" cy="${Math.round(e.mapY * 6)}" r="6" fill="${e.themeColor || '#f59e0b'}"/>`).join('\n                        ');
                    return `
                    <svg viewBox="0 0 1000 600" preserveAspectRatio="none" class="w-full h-full">
                        <path d="${pts}"
                              fill="none" stroke="#f59e0b" stroke-width="3.5" stroke-dasharray="10,8" opacity="0.85" filter="drop-shadow(0 0 8px #f59e0b)"/>
                        ${circles}
                    </svg>
                `;
                })()
            }),

            // Nœuds ancrés via left/top uniquement ; translate(-50%, -50%) géré en CSS
            new UIKit.Container({
                id: 'periodNodesLayer',
                className: 'absolute inset-0 w-full h-full pointer-events-auto z-20',
                children: CAMPAIGN_ERAS.map((era, idx) => {
                    return new UIKit.Container({
                        id: `periodNode_${era.slug}`,
                        className: UIKit.computed(() => {
                            const isSelected = selectedEraIndexSignal.value === idx;
                            const unlocked = isEraUnlocked(era.id);
                            const cleared = isEraCleared(era.id);
                            let cls = 'period-timeline-node absolute p-1 rounded-xl flex flex-col items-center gap-0.5 cursor-pointer shadow-xl ';
                            if (isSelected) cls += 'active ring-2 ring-amber-400 z-30 ';
                            if (!unlocked) cls += 'locked ';
                            if (cleared) cls += 'border-emerald-500 ';
                            return cls;
                        }),
                        style: {
                            left: `${era.mapX}%`,
                            top: `${era.mapY}%`
                        },
                        onClick: () => {
                            selectedEraIndexSignal.value = idx;
                            sfx.playHit(false);
                        },
                        children: [
                            new UIKit.Container({
                                className: 'w-9 h-9 sm:w-11 sm:h-11 rounded-xl overflow-hidden border-2 border-amber-400/90 bg-stone-950 flex items-center justify-center shrink-0 shadow-lg relative',
                                children: [
                                    new UIKit.Image({
                                        src: era.logo,
                                        alt: era.name,
                                        className: 'w-full h-full object-contain filter contrast-125'
                                    }),
                                    new UIKit.Container({
                                        className: 'absolute top-0 right-0 px-1 py-0.2 rounded-bl bg-stone-950/90 text-[9px] font-chakra font-bold',
                                        innerHTML: UIKit.computed(() => {
                                            if (isEraCleared(era.id)) {
                                                const st = typeof getEraStars === 'function' ? getEraStars(era.id) : 3;
                                                return `<span class="text-emerald-300">${st}★</span>`;
                                            }
                                            if (!isEraUnlocked(era.id)) {
                                                return `<span class="text-stone-400">${ic.lock || '•'}</span>`;
                                            }
                                            return `<span class="text-amber-300">${ic.swords || '•'}</span>`;
                                        })
                                    })
                                ]
                            }),
                            new UIKit.Container({
                                className: 'hidden sm:flex flex-col items-center text-center bg-stone-950/90 px-1.5 py-0.5 rounded border border-stone-700/80',
                                children: [
                                    new UIKit.Text({
                                        tag: 'span',
                                        className: 'font-chakra font-bold text-[10px] text-amber-200 uppercase leading-none whitespace-nowrap',
                                        text: era.shortLabel || era.name
                                    }),
                                    new UIKit.Text({
                                        tag: 'span',
                                        className: 'font-chakra text-[8px] font-bold text-amber-400/90 uppercase leading-none mt-0.5 whitespace-nowrap',
                                        text: era.periodYears
                                    })
                                ]
                            })
                        ]
                    });
                })
            })
        ]
    });

    const mainStage = new UIKit.Container({
        tag: 'main',
        className: 'w-full flex-1 flex flex-col lg:flex-row gap-4 items-stretch px-3 sm:px-6 py-2 relative z-10 min-h-0',
        children: [dossierTablet, mapContainer]
    });

    const footer = new UIKit.Container({
        tag: 'footer',
        className: 'ef-footer-bar',
        children: [
            new UIKit.Button({
                id: 'btnCampaignBackToMain',
                className: 'ef-btn-compact text-amber-200',
                innerHTML: `${ic.arrowLeft || '←'} <span>MENU PRINCIPAL</span>`,
                onClick: () => {
                    closeCampaignMap();
                    goToMainMenu();
                }
            }),
            new UIKit.Container({
                className: 'ef-prompts-group mx-auto',
                innerHTML: buildCampaignFooterPromptsHTML()
            }),
            new UIKit.Text({
                tag: 'div',
                className: 'text-[11px] font-chakra font-bold text-amber-300 uppercase tracking-widest hidden sm:block',
                text: 'MODE CAMPAGNE'
            })
        ]
    });

    campaignMapRoot = new UIKit.Fullscreen({
        id: 'campaignScreen',
        tag: 'section',
        className: 'hidden w-full h-full flex-1 flex flex-col justify-between arena-screen-bg select-none relative z-10 overflow-hidden',
        children: [
            new UIKit.Image({
                src: 'assets/mockups/main_menu_clean_bg.png',
                alt: 'Fond Campagne',
                className: 'absolute inset-0 w-full h-full object-cover filter brightness-[0.34] contrast-125 pointer-events-none z-0'
            }),
            new UIKit.Container({
                id: 'campaignScreenCanvasContainer',
                className: 'absolute inset-0 pointer-events-none z-0 overflow-hidden'
            }),
            header,
            mainStage,
            footer
        ]
    });

    campaignMapRoot.mount(document.getElementById('appMain'));
}

function openCampaignMap() {
    matchState = 'campaign_map';
    campaignMapVisibleSignal.value = true;
    if (typeof stopMainMenuEmberCanvas === 'function') stopMainMenuEmberCanvas();
    if (typeof stopSelectScreenEmberCanvas === 'function') stopSelectScreenEmberCanvas();
    if (typeof stopArenaEmberCanvas === 'function') stopArenaEmberCanvas();

    document.getElementById('mainMenu').classList.add('hidden');
    document.getElementById('selectScreen').classList.add('hidden');
    document.getElementById('arenaScreen').classList.add('hidden');
    document.getElementById('battleScreen').classList.add('hidden');
    document.getElementById('battleScreen').classList.remove('flex');
    const pmm = document.getElementById('postMatchMenu');
    if (pmm) pmm.classList.add('hidden');
    const cs = document.getElementById('campaignScreen');
    if (cs) cs.classList.remove('hidden');

    startCampaignEmberCanvas();

    for (let i = 0; i < CAMPAIGN_ERAS.length; i++) {
        if (!isEraCleared(CAMPAIGN_ERAS[i].id) && isEraUnlocked(CAMPAIGN_ERAS[i].id)) {
            selectedEraIndexSignal.value = i;
            break;
        }
    }
}

function closeCampaignMap() {
    campaignMapVisibleSignal.value = false;
    stopCampaignEmberCanvas();
    const cs = document.getElementById('campaignScreen');
    if (cs) cs.classList.add('hidden');
}

function enterSelectedEra(era) {
    sfx.playGong();
    closeCampaignMap();
    gameMode = 'campaign';
    if (typeof activeSelectSlot !== 'undefined') activeSelectSlot = 1;
    if (typeof pendingCampaignEra !== 'undefined') pendingCampaignEra = era;

    if (typeof goToSelectScreen === 'function') {
        goToSelectScreen();
    } else if (typeof startCampaignEraLevel === 'function') {
        startCampaignEraLevel(era);
    } else {
        currentArena = era.arenaId;
        startMatch();
    }
}

function cyclePlayerHero() {
    const unlocked = [];
    for (let i = 0; i < DINO_ROSTER.length; i++) {
        if (isFighterUnlocked(DINO_ROSTER[i].id)) {
            unlocked.push(i);
        }
    }
    if (unlocked.length === 0) return;
    const curIdx = unlocked.indexOf(p1ChoiceIndex);
    const nextIdx = (curIdx + 1) % unlocked.length;
    p1ChoiceIndex = unlocked[nextIdx];
    sfx.playHit(false);
    selectedEraIndexSignal.value = selectedEraIndexSignal.value;
}

window.openCampaignMap = openCampaignMap;
window.closeCampaignMap = closeCampaignMap;
window.enterSelectedEra = enterSelectedEra;
window.cyclePlayerHero = cyclePlayerHero;
window.startCampaignEmberCanvas = startCampaignEmberCanvas;
window.stopCampaignEmberCanvas = stopCampaignEmberCanvas;

buildCampaignMapUIKit();
