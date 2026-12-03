/* ============================================================================
 * MENU : SÉLECTION DE L'ARÈNE (EXTINCTION FIGHTER 3D)
 * Visual Language #1 : Plaque titre sculptée, panneau monolithe d'informations,
 * carrousel Cover-Flow des 9 arènes, portail 3D Three.js, pied de page unifié.
 * ============================================================================ */

const arenaP1NameSignal = UIKit.signal('T-REX');
const arenaP2NameSignal = UIKit.signal('PACHYRHINOSAURE');
const arenaHeroTitleSignal = UIKit.signal('CRATÈRE DU CHICXULUB');
const arenaHeroSubTitleSignal = UIKit.signal('Dôme de Magma • Failles Escarpées');
const arenaSuitabilitySignal = UIKit.signal('ADAPTÉE À TOUTES LES CLASSES');

const ARENA_DESCRIPTIONS = {
    cambrian: {
        title: "RÉCIF ABYSSAL DU CAMBRIEN",
        sub: "Fosse Primordiale • Geysers Hydrothermaux",
        desc: "Combattez au cœur des profondeurs du Cambrien entre cheminées hydrothermales, récifs ancestraux et courants abyssaux à faible gravité.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: [
            { iconKey: "flame", name: "Geysers Thermiques", isHot: true },
            { iconKey: "bolt", name: "Faible Gravité" }
        ]
    },
    volcano: {
        title: "CRATÈRE DU CHICXULUB",
        sub: "Dôme de Magma • Failles Escarpées",
        desc: "Affrontez-vous sur un cratère volcanique fracturé autour d'un dôme de magma incandescent, de failles brûlantes et de coulées instables.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: [
            { iconKey: "flame", name: "Dôme de Magma", isHot: true },
            { iconKey: "hazard", name: "Failles de Lave", isHot: true }
        ]
    },
    boneyard: {
        title: "CITADELLE D'OSSEMENTS",
        sub: "Tertres Fossiles • Dunes d'Os",
        desc: "Cimetière sacré des titans préhistoriques. Des dunes d'ossements géants et des crêtes costales sculptent un terrain accidenté.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: [
            { iconKey: "skull", name: "Crêtes d'Os" },
            { iconKey: "shield", name: "Tertres Sacrés" }
        ]
    },
    swamp: {
        title: "MARAIS HOUILLER TOXIQUE",
        sub: "Bassin Palustre • Buttes de Racines",
        desc: "Frayez-vous un chemin entre fosses fangeuses et racines noueuses de cyprès sous des brumes épaisses et des mares acides.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: [
            { iconKey: "hazard", name: "Mares Acides" },
            { iconKey: "shield", name: "Buttes Racines" }
        ]
    },
    desert: {
        title: "DÉSERT ROUGE DE LA PANGÉE",
        sub: "Dunes Ocres • Mesas du Permien",
        desc: "Terres arides de la Pangée. Dunes sculptées par le vent, mesas de grès stratifié, troncs pétrifiés et tourbillons de poussière.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: [
            { iconKey: "flame", name: "Chaleur Solaire", isHot: true },
            { iconKey: "bolt", name: "Tourbillons" }
        ]
    },
    storm: {
        title: "CANYON DE L'ORAGE PRIMORDIAL",
        sub: "Gradins Tectoniques • Basalte Incliné",
        desc: "Des gradins de basalte tectonique s'élèvent sous des éclairs diluviens, offrant des pentes et dénivelés stratégiques.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: [
            { iconKey: "bolt", name: "Foudre Diluvienne" },
            { iconKey: "hazard", name: "Pentes Basaltiques" }
        ]
    },
    iceage: {
        title: "GLACIER DE L'ÈRE GLACIAIRE",
        sub: "Crevasse Centrale • Congères Sculptées",
        desc: "Des congères glacées bordent une profonde crevasse gelée, mettant l'équilibre et les appuis à rude épreuve.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: [
            { iconKey: "hazard", name: "Congères Gelées" },
            { iconKey: "shield", name: "Crevasse Glaciale" }
        ]
    },
    dragonlair: {
        title: "L'ANTRE DE DRAK'ZUL",
        sub: "Fosse de Caldera • Marches d'Obsidienne",
        desc: "Une caldera volcanique encadrée de marches d'obsidienne tranchantes, baignée dans la lueur infernale de Drak'zul.",
        suitability: "RÉSERVÉE AUX CHAMPIONS",
        hazards: [
            { iconKey: "crown", name: "Fosse de Caldera", isHot: true },
            { iconKey: "flame", name: "Obsidienne", isHot: true }
        ]
    },
    jungle: {
        title: "VALLÉE D'ÉMERAUDE",
        sub: "Vallon Fluvial • Berges Ondulées",
        desc: "Tertres moussus et berges anciennes s'inclinent vers une rivière jurassique sous l'ombre d'araucarias géants.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: [
            { iconKey: "shield", name: "Lit de Rivière" },
            { iconKey: "hazard", name: "Berges Mousses" }
        ]
    }
};
if (typeof window !== 'undefined') {
    window.ARENA_DESCRIPTIONS = ARENA_DESCRIPTIONS;
}

let arenaScreenRoot = null;
let arenaCardsGridContainer = null;
let arenaHazardBadgesContainer = null;

function buildArenaFooterPromptsHTML() {
    if (typeof EF_UI !== 'undefined' && EF_UI.promptBadgeHTML) {
        return [
            EF_UI.promptBadgeHTML('[A]', 'ENTRÉE', 'LANCER', 'text-amber-300', { gpBadgeClass: 'ef-key-gp ef-key-confirm', kbBadgeClass: 'ef-key-kb ef-key-confirm' }),
            '<span class="text-stone-600">|</span>',
            EF_UI.promptBadgeHTML('[B]', 'ÉCHAP', 'RETOUR', 'text-red-300', { gpBadgeClass: 'ef-key-gp ef-key-back', kbBadgeClass: 'ef-key-kb ef-key-back' }),
            '<span class="text-stone-600 hidden sm:inline">|</span>',
            EF_UI.promptBadgeHTML('[LB/RB]', '◀ ▶', 'ARÈNE', 'text-sky-300', { gpBadgeClass: 'ef-key-gp ef-key-alt', kbBadgeClass: 'ef-key-kb ef-key-alt' })
        ].join('');
    }
    return '<span class="text-stone-300 font-bold">◀ ▶ CHOISIR • ENTRÉE : LANCER • ÉCHAP : RETOUR</span>';
}

function buildArenaChooserUIKit() {
    const headerTitleHTML = (typeof EF_UI !== 'undefined' && EF_UI.titlePlaqueHTML)
        ? EF_UI.titlePlaqueHTML({ tag: 'h1', title: "CHOIX DE L'ARÈNE", size: 'md' })
        : '<h1 class="font-cinzel text-2xl font-black text-amber-200 uppercase">CHOIX DE L\'ARÈNE</h1>';

    const header = new UIKit.Container({
        tag: 'header',
        className: 'w-full flex items-center justify-between px-4 sm:px-8 pt-2.5 pb-1 shrink-0 z-20',
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
        children: [
            new UIKit.Container({
                className: 'flex flex-col items-start min-w-[140px] sm:min-w-[200px]',
                flexDirection: 'column',
                alignItems: 'flex-start',
                children: [
                    new UIKit.Container({
                        className: 'flex items-center gap-2',
                        flexDirection: 'row',
                        alignItems: 'center',
                        children: [
                            new UIKit.Text({
                                tag: 'span',
                                text: 'JOUEUR 1',
                                className: 'font-cinzel text-sky-400 font-black text-base sm:text-xl md:text-2xl tracking-widest drop-shadow-[0_2px_8px_rgba(56,189,248,0.75)]'
                            }),
                            new UIKit.Text({
                                id: 'arenaP1NameBadge',
                                tag: 'span',
                                text: arenaP1NameSignal,
                                className: 'hidden md:inline-block text-[11px] font-chakra font-bold text-sky-200/85'
                            })
                        ]
                    }),
                    new UIKit.Container({
                        className: 'w-full h-1 bg-stone-800 rounded mt-1 border-b border-sky-500/80 shadow-[0_0_8px_rgba(56,189,248,0.55)]'
                    })
                ]
            }),

            new UIKit.Container({
                className: 'flex flex-col items-center shrink-0',
                innerHTML: headerTitleHTML
            }),

            new UIKit.Container({
                className: 'flex flex-col items-end min-w-[140px] sm:min-w-[200px]',
                flexDirection: 'column',
                alignItems: 'flex-end',
                children: [
                    new UIKit.Container({
                        className: 'flex items-center gap-2 justify-end',
                        flexDirection: 'row',
                        alignItems: 'center',
                        children: [
                            new UIKit.Text({
                                id: 'arenaP2NameBadge',
                                tag: 'span',
                                text: arenaP2NameSignal,
                                className: 'hidden md:inline-block text-[11px] font-chakra font-bold text-red-300/85'
                            }),
                            new UIKit.Text({
                                tag: 'span',
                                text: 'JOUEUR 2',
                                className: 'font-cinzel text-red-500 font-black text-base sm:text-xl md:text-2xl tracking-widest drop-shadow-[0_2px_8px_rgba(239,68,68,0.75)]'
                            })
                        ]
                    }),
                    new UIKit.Container({
                        className: 'w-full h-1 bg-stone-800 rounded mt-1 border-b border-red-500/80 shadow-[0_0_8px_rgba(239,68,68,0.55)]'
                    })
                ]
            })
        ]
    });

    arenaHazardBadgesContainer = new UIKit.Container({
        id: 'arenaHazardBadges',
        className: 'flex items-center gap-2.5 flex-wrap',
        flexDirection: 'row',
        alignItems: 'center'
    });

    const leftColumn = new UIKit.Container({
        className: 'lg:col-span-3 flex flex-col justify-center relative z-20',
        children: [
            new UIKit.Card({
                className: 'ef-slab-panel p-4 sm:p-5 flex flex-col justify-center gap-3 text-left',
                create3DMesh: false,
                children: [
                    new UIKit.Container({
                        children: [
                            new UIKit.Text({
                                id: 'arenaHeroTitle',
                                tag: 'h2',
                                text: arenaHeroTitleSignal,
                                className: 'font-cinzel font-black text-lg sm:text-2xl text-amber-200 uppercase tracking-wider drop-shadow-[0_2px_6px_rgba(0,0,0,0.95)] leading-tight'
                            }),
                            new UIKit.Text({
                                id: 'arenaHeroSubTitle',
                                tag: 'div',
                                text: arenaHeroSubTitleSignal,
                                className: 'font-chakra text-[11px] font-bold text-amber-400/90 uppercase tracking-widest mt-1'
                            })
                        ]
                    }),
                    new UIKit.Text({
                        id: 'arenaHeroDesc',
                        tag: 'p',
                        className: 'font-chakra text-xs sm:text-[13px] text-stone-200 leading-relaxed border-y border-stone-700/70 py-2.5',
                        text: ''
                    }),
                    new UIKit.Container({
                        children: [
                            new UIKit.Text({
                                tag: 'div',
                                className: 'font-chakra text-[10px] font-bold text-stone-400 uppercase tracking-widest mb-1.5',
                                text: "DANGERS & RELIEF DE L'ARÈNE :"
                            }),
                            arenaHazardBadgesContainer
                        ]
                    })
                ]
            })
        ]
    });

    arenaCardsGridContainer = new UIKit.Container({
        id: 'arenaCardsGrid',
        className: 'w-full flex items-center justify-center gap-2 sm:gap-3 overflow-hidden py-5 px-2 relative',
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'center'
    });

    const centerColumn = new UIKit.Container({
        className: 'lg:col-span-5 flex flex-col items-center justify-center relative z-10 overflow-hidden px-1',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        children: [
            arenaCardsGridContainer,
            new UIKit.Container({
                className: 'mt-2.5 text-center',
                children: [
                    new UIKit.Badge({
                        id: 'arenaCenterSuitabilityTag',
                        text: arenaSuitabilitySignal,
                        className: 'arena-plinth-tag inline-block px-5 py-1.5 font-chakra text-[10px] sm:text-[11px] font-bold text-amber-200 uppercase tracking-widest'
                    })
                ]
            })
        ]
    });

    const rightColumn = new UIKit.Container({
        className: 'lg:col-span-4 flex items-center justify-center h-full max-h-[460px] relative z-20',
        children: [
            new UIKit.Card({
                className: 'arena-portal-frame relative rounded-2xl w-full h-full flex flex-col items-center justify-center overflow-hidden p-3',
                create3DMesh: false,
                children: [
                    new UIKit.Container({
                        className: 'w-full h-full flex-1 rounded-xl bg-black/90 border border-stone-700/70 relative overflow-hidden shadow-inner',
                        children: [
                            new UIKit.CustomContainer({
                                id: 'arenaPreviewCanvas',
                                tag: 'canvas',
                                className: 'w-full h-full block cursor-grab active:cursor-grabbing'
                            }),
                            new UIKit.Text({
                                tag: 'div',
                                text: 'Aperçu 3D en direct • Glisser pour orienter',
                                className: 'absolute bottom-2 left-2 right-2 bg-stone-950/80 border border-stone-700/60 py-0.5 px-2 rounded text-[10px] font-chakra text-stone-300 text-center pointer-events-none'
                            })
                        ]
                    })
                ]
            })
        ]
    });

    const mainStage = new UIKit.Container({
        tag: 'main',
        className: 'w-full flex-1 grid grid-cols-1 lg:grid-cols-12 gap-3 sm:gap-5 items-center min-h-0 relative z-10 px-3 sm:px-6 py-2',
        children: [leftColumn, centerColumn, rightColumn]
    });

    const backArrowIcon = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.arrowLeft : '←';
    const diceIcon = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.dice : '';
    const swordsIcon = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.swords : '';

    const footer = new UIKit.Container({
        tag: 'footer',
        className: 'ef-footer-bar',
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'space-between',
        children: [
            new UIKit.Button({
                id: 'btnArenaBackToCreatures',
                className: 'ef-btn-compact text-amber-200',
                innerHTML: `${backArrowIcon} <span>CRÉATURES</span>`
            }),
            new UIKit.Container({
                className: 'ef-prompts-group mx-auto',
                innerHTML: buildArenaFooterPromptsHTML()
            }),
            new UIKit.Container({
                className: 'flex items-center gap-2.5 relative z-30',
                flexDirection: 'row',
                alignItems: 'center',
                children: [
                    new UIKit.Button({
                        id: 'btnArenaRandom',
                        className: 'ef-btn-compact text-amber-200',
                        innerHTML: `${diceIcon} <span>ALÉATOIRE</span>`
                    }),
                    new UIKit.Button({
                        id: 'btnArenaFight',
                        className: 'ef-btn-slab ef-btn-slab-cta',
                        innerHTML: `${swordsIcon} <span>LANCER LE COMBAT</span>`
                    })
                ]
            })
        ]
    });

    arenaScreenRoot = new UIKit.Fullscreen({
        id: 'arenaScreen',
        tag: 'section',
        className: 'hidden w-full h-full flex-1 flex flex-col justify-between character-select-stage-bg select-none relative overflow-hidden',
        flexDirection: 'column',
        justifyContent: 'space-between',
        children: [
            new UIKit.Container({
                className: 'absolute inset-0 bg-stone-950/60 pointer-events-none z-0'
            }),
            new UIKit.Container({
                id: 'arenaScreenCanvasContainer',
                className: 'absolute inset-0 pointer-events-none z-0 overflow-hidden'
            }),
            header,
            mainStage,
            footer
        ]
    });

    arenaScreenRoot.mount(document.getElementById('appMain'));
}

buildArenaChooserUIKit();

function getArenaCardArtwork(arenaId) {
    if (arenaId === 'cambrian') {
        return `
            <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
                <defs>
                    <linearGradient id="cambSky" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#02182b"/>
                        <stop offset="50%" stop-color="#04334d"/>
                        <stop offset="100%" stop-color="#084c61"/>
                    </linearGradient>
                    <radialGradient id="ventGlow" cx="50%" cy="80%" r="55%">
                        <stop offset="0%" stop-color="#2dd4bf" stop-opacity="0.85"/>
                        <stop offset="55%" stop-color="#0284c7" stop-opacity="0.35"/>
                        <stop offset="100%" stop-color="#02182b" stop-opacity="0"/>
                    </radialGradient>
                </defs>
                <rect width="240" height="320" fill="url(#cambSky)"/>
                <rect y="120" width="240" height="200" fill="url(#ventGlow)"/>
                <polygon points="20,270 46,155 68,270" fill="#0b2838"/>
                <polygon points="155,270 185,135 215,270" fill="#08202e"/>
                <circle cx="48" cy="130" r="4" fill="#5eead4" opacity="0.75"/>
                <circle cx="54" cy="105" r="3" fill="#99f6e4" opacity="0.6"/>
                <circle cx="185" cy="110" r="5" fill="#5eead4" opacity="0.8"/>
                <circle cx="178" cy="82" r="3" fill="#bae6fd" opacity="0.55"/>
                <path d="M-10 255 Q65 235 120 258 Q180 278 250 250 L250 320 L-10 320 Z" fill="#061a24"/>
            </svg>
        `;
    } else if (arenaId === 'volcano') {
        return `
            <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
                <defs>
                    <linearGradient id="volcSky" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#1c0505"/>
                        <stop offset="50%" stop-color="#450a0a"/>
                        <stop offset="100%" stop-color="#7c2d12"/>
                    </linearGradient>
                    <radialGradient id="lavaGlow" cx="50%" cy="85%" r="65%">
                        <stop offset="0%" stop-color="#fbbf24" stop-opacity="1"/>
                        <stop offset="35%" stop-color="#ea580c" stop-opacity="0.8"/>
                        <stop offset="70%" stop-color="#b91c1c" stop-opacity="0.4"/>
                        <stop offset="100%" stop-color="#000" stop-opacity="0"/>
                    </radialGradient>
                </defs>
                <rect width="240" height="320" fill="url(#volcSky)"/>
                <polygon points="10,220 70,110 130,220" fill="#1c1917"/>
                <polygon points="65,110 75,110 72,125 68,125" fill="#f97316"/>
                <polygon points="110,240 180,90 250,240" fill="#0c0a09"/>
                <polygon points="175,90 185,90 182,105 178,105" fill="#ef4444"/>
                <path d="M-10 210 Q60 180 120 220 Q180 190 250 210 L250 320 L-10 320 Z" fill="#1c1917"/>
                <rect y="160" width="240" height="160" fill="url(#lavaGlow)"/>
                <path d="M20 280 Q70 260 110 275 T210 265" fill="none" stroke="#f59e0b" stroke-width="4.5" stroke-linecap="round"/>
                <circle cx="65" cy="140" r="2.5" fill="#fef08a"/>
                <circle cx="160" cy="130" r="3" fill="#fef08a"/>
            </svg>
        `;
    } else if (arenaId === 'boneyard') {
        return `
            <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
                <defs>
                    <linearGradient id="boneSky" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#09090b"/>
                        <stop offset="50%" stop-color="#1e1b4b"/>
                        <stop offset="100%" stop-color="#312e81"/>
                    </linearGradient>
                </defs>
                <rect width="240" height="320" fill="url(#boneSky)"/>
                <path d="M30 260 C25 150 65 90 120 85 C175 90 215 150 210 260" fill="none" stroke="#fef3c7" stroke-width="9" stroke-linecap="round"/>
                <path d="M50 265 C45 170 80 120 120 115 C160 120 195 170 190 265" fill="none" stroke="#e2e8f0" stroke-width="7" stroke-linecap="round"/>
                <path d="M-10 260 Q120 240 250 260 L250 320 L-10 320 Z" fill="#0f172a"/>
            </svg>
        `;
    } else if (arenaId === 'swamp') {
        return `
            <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
                <defs>
                    <linearGradient id="swampSky" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#022c22"/>
                        <stop offset="55%" stop-color="#064e3b"/>
                        <stop offset="100%" stop-color="#14532d"/>
                    </linearGradient>
                </defs>
                <rect width="240" height="320" fill="url(#swampSky)"/>
                <path d="M30 260 Q35 150 20 80 Q50 120 40 260" fill="#052e16"/>
                <path d="M210 260 Q205 140 220 70 Q190 110 200 260" fill="#052e16"/>
                <path d="M80 230 C80 190 140 190 140 230 Z" fill="#10b981"/>
                <path d="M100 230 L102 275 L118 275 L120 230 Z" fill="#064e3b"/>
                <rect y="255" width="240" height="65" fill="#022c22"/>
            </svg>
        `;
    } else if (arenaId === 'desert') {
        return `
            <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
                <defs>
                    <linearGradient id="desertSky" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#3b120a"/>
                        <stop offset="45%" stop-color="#7c2d12"/>
                        <stop offset="100%" stop-color="#ea580c"/>
                    </linearGradient>
                </defs>
                <rect width="240" height="320" fill="url(#desertSky)"/>
                <circle cx="144" cy="96" r="28" fill="#fef3c7"/>
                <polygon points="-10,215 18,132 68,132 88,215" fill="#5c1d0e"/>
                <polygon points="154,215 174,124 226,124 252,215" fill="#4c170b"/>
                <path d="M-10 226 Q55 194 125 224 Q185 246 250 218 L250 320 L-10 320 Z" fill="#9a3412"/>
                <path d="M-10 256 Q72 226 146 258 Q198 278 250 252 L250 320 L-10 320 Z" fill="#c2410c"/>
            </svg>
        `;
    } else if (arenaId === 'storm') {
        return `
            <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
                <defs>
                    <linearGradient id="stormSky" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#030712"/>
                        <stop offset="45%" stop-color="#0f172a"/>
                        <stop offset="100%" stop-color="#1e293b"/>
                    </linearGradient>
                </defs>
                <rect width="240" height="320" fill="url(#stormSky)"/>
                <polyline points="120,40 105,95 125,100 95,170 110,172 80,240" fill="none" stroke="#38bdf8" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
                <polygon points="10,320 20,200 60,195 65,320" fill="#09090b"/>
                <polygon points="180,320 185,180 230,175 235,320" fill="#09090b"/>
            </svg>
        `;
    } else if (arenaId === 'iceage') {
        return `
            <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
                <defs>
                    <linearGradient id="iceSky" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#082f49"/>
                        <stop offset="50%" stop-color="#0c4a6e"/>
                        <stop offset="100%" stop-color="#155e75"/>
                    </linearGradient>
                </defs>
                <rect width="240" height="320" fill="url(#iceSky)"/>
                <polygon points="20,260 80,120 140,260" fill="#e0f2fe" opacity="0.9"/>
                <polygon points="110,260 170,140 230,260" fill="#f0f9ff" opacity="0.95"/>
                <rect y="250" width="240" height="70" fill="#075985"/>
            </svg>
        `;
    } else if (arenaId === 'jungle') {
        return `
            <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
                <defs>
                    <linearGradient id="jungleSky" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#051c14"/>
                        <stop offset="45%" stop-color="#0a3324"/>
                        <stop offset="100%" stop-color="#166534"/>
                    </linearGradient>
                </defs>
                <rect width="240" height="320" fill="url(#jungleSky)"/>
                <polygon points="-20,240 40,110 110,240" fill="#072017" opacity="0.85"/>
                <polygon points="80,240 160,85 240,240" fill="#051912" opacity="0.9"/>
                <path d="M-10 240 Q60 215 120 238 Q180 260 250 245 L250 320 L-10 320 Z" fill="#052e16"/>
                <path d="M-10 260 Q70 235 130 258 Q190 280 250 265" fill="none" stroke="#6ee7b7" stroke-width="4" opacity="0.85"/>
            </svg>
        `;
    }
    return `
        <svg viewBox="0 0 240 320" preserveAspectRatio="xMidYMid slice" class="w-full h-full">
            <defs>
                <linearGradient id="dragSky" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stop-color="#180505"/>
                    <stop offset="45%" stop-color="#450a0a"/>
                    <stop offset="100%" stop-color="#78350f"/>
                </linearGradient>
            </defs>
            <rect width="240" height="320" fill="url(#dragSky)"/>
            <g transform="translate(120, 140) scale(1.1)">
                <path d="M-40 -40 L0 -70 L40 -40 L45 10 L0 45 L-45 10 Z" fill="#1c0707" stroke="#dc2626" stroke-width="3"/>
                <ellipse cx="-16" cy="-10" rx="8" ry="12" fill="#ef4444"/>
                <ellipse cx="16" cy="-10" rx="8" ry="12" fill="#ef4444"/>
            </g>
            <path d="M-10 270 Q60 250 120 280 T250 265 L250 320 L-10 320 Z" fill="#b45309"/>
        </svg>
    `;
}

const arenaEmberCtrl = (typeof EF_UI !== 'undefined' && EF_UI.createEmberController)
    ? EF_UI.createEmberController('arenaScreenCanvas', {
        containerId: 'arenaScreenCanvasContainer',
        count: 28,
        isVisibleFn: () => {
            const sec = typeof document !== 'undefined' ? document.getElementById('arenaScreen') : null;
            return Boolean(sec && !sec.classList.contains('hidden'));
        }
    })
    : { start() {}, stop() {} };

function stopArenaEmberCanvas() {
    arenaEmberCtrl.stop();
}

function startArenaEmberCanvas() {
    arenaEmberCtrl.start();
}

function initArenaChooser() {
    renderArenaCards();

    const btnBack = document.getElementById('btnArenaBackToCreatures');
    if (btnBack) {
        btnBack.addEventListener('click', () => {
            if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
            goToSelectScreen();
        });
    }

    const btnRandom = document.getElementById('btnArenaRandom');
    if (btnRandom) {
        btnRandom.addEventListener('click', () => {
            if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
            const unlockedArenas = ARENA_LIST.filter(a => typeof isArenaUnlocked !== 'function' || isArenaUnlocked(a.id));
            const pool = unlockedArenas.length > 0 ? unlockedArenas : ARENA_LIST;
            const idx = Math.floor(Math.random() * pool.length);
            selectArena(pool[idx].id);
        });
    }

    const btnFight = document.getElementById('btnArenaFight');
    if (btnFight) {
        btnFight.addEventListener('click', () => {
            if (typeof isArenaUnlocked === 'function' && !isArenaUnlocked(currentArena)) {
                if (typeof sfx !== 'undefined' && sfx.playCooldownWarning) sfx.playCooldownWarning();
                const eraReq = (typeof UNLOCKABLE_ARENA_ERAS !== 'undefined' && UNLOCKABLE_ARENA_ERAS[currentArena]) ? UNLOCKABLE_ARENA_ERAS[currentArena] : null;
                const msg = eraReq
                    ? `ARÈNE VERROUILLÉE — Conquérez l'Ère ${eraReq} en Campagne pour la débloquer !`
                    : `ARÈNE VERROUILLÉE — Conquérez la Campagne pour la débloquer !`;
                if (typeof spawnFloatingPopup === 'function') spawnFloatingPopup(0, msg, '#ef4444');
                return;
            }
            startMatch();
        });
    }
}

function navigateArenaCarousel(dir) {
    if (!ARENA_LIST || ARENA_LIST.length === 0) return;
    let curIdx = ARENA_LIST.findIndex(a => a.id === currentArena);
    if (curIdx === -1) curIdx = 0;
    const nextIdx = (curIdx + dir + ARENA_LIST.length) % ARENA_LIST.length;
    selectArena(ARENA_LIST[nextIdx].id);
    if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
}

function updatePlayerNameBadges() {
    const p1 = (typeof DINO_ROSTER !== 'undefined' && DINO_ROSTER[p1ChoiceIndex]) ? DINO_ROSTER[p1ChoiceIndex].name : 'T-REX';
    let p2 = 'PACHYRHINOSAURE';
    if (gameMode === 'pvp') {
        p2 = (typeof DINO_ROSTER !== 'undefined' && DINO_ROSTER[p2ChoiceIndex]) ? DINO_ROSTER[p2ChoiceIndex].name : 'JOUEUR 2';
    } else {
        p2 = (typeof DINO_ROSTER !== 'undefined' && DINO_ROSTER[p2ChoiceIndex]) ? `IA : ${DINO_ROSTER[p2ChoiceIndex].name}` : 'IA : RIVAL';
    }

    arenaP1NameSignal.value = p1;
    arenaP2NameSignal.value = p2;
}

function renderArenaCards() {
    const grid = document.getElementById('arenaCardsGrid');
    if (!grid) return;
    if (arenaCardsGridContainer) {
        arenaCardsGridContainer.clearChildren();
    } else {
        grid.innerHTML = '';
    }

    const total = ARENA_LIST.length;
    let curIdx = ARENA_LIST.findIndex(a => a.id === currentArena);
    if (curIdx === -1) curIdx = 0;

    const offsets = [-1, 0, 1];
    const lockHtml = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.lock : '🔒';

    offsets.forEach(offset => {
        const arenaIdx = (curIdx + offset + total * 10) % total;
        const arena = ARENA_LIST[arenaIdx];
        const isCenter = (offset === 0);
        const cardLocked = typeof isArenaUnlocked === 'function' && !isArenaUnlocked(arena.id);
        const info = ARENA_DESCRIPTIONS[arena.id] || {
            title: (arena.label || arena.id).toUpperCase(),
            sub: "Champ de bataille préhistorique",
            hazards: []
        };

        let cardUI;
        if (isCenter) {
            const centerChildren = [
                new UIKit.Svg({
                    className: 'absolute inset-0 z-0 pointer-events-none',
                    svg: getArenaCardArtwork(arena.id)
                }),
                new UIKit.Container({
                    className: 'absolute inset-0 bg-gradient-to-t from-black via-black/25 to-transparent z-10 pointer-events-none'
                }),
                new UIKit.Container({
                    className: 'relative z-20 p-2 flex justify-end',
                    children: cardLocked
                        ? [new UIKit.Container({ className: 'px-2 py-1 rounded bg-stone-950/90 border border-red-500/70 text-red-300', innerHTML: lockHtml })]
                        : []
                }),
                new UIKit.Container({
                    className: 'relative z-20 p-2.5 sm:p-3 text-center',
                    children: [
                        new UIKit.Text({
                            tag: 'h3',
                            text: info.title,
                            className: 'font-cinzel text-sm sm:text-base font-black text-amber-100 uppercase tracking-wider drop-shadow-[0_2px_6px_rgba(0,0,0,1)]'
                        })
                    ]
                })
            ];

            cardUI = new UIKit.Card({
                className: 'arena-carousel-card active relative w-40 sm:w-44 md:w-48 h-[240px] sm:h-[290px] md:h-[320px] rounded-xl overflow-hidden cursor-pointer shrink-0 flex flex-col justify-between',
                dataset: { arenaId: arena.id, index: String(arenaIdx) },
                children: centerChildren
            });
        } else {
            const cardChildren = [
                new UIKit.Svg({
                    className: 'absolute inset-0 z-0 pointer-events-none',
                    svg: getArenaCardArtwork(arena.id)
                }),
                new UIKit.Container({
                    className: 'absolute inset-0 bg-black/55 z-10 pointer-events-none'
                })
            ];

            if (offset === -1) {
                cardChildren.push(
                    new UIKit.Container({
                        className: 'absolute inset-0 flex items-center justify-start pl-2 z-20 pointer-events-none text-amber-200 text-2xl font-black drop-shadow-[0_2px_8px_#000]',
                        children: [new UIKit.Text({ tag: 'span', text: '‹' })]
                    })
                );
            } else if (offset === 1) {
                cardChildren.push(
                    new UIKit.Container({
                        className: 'absolute inset-0 flex items-center justify-end pr-2 z-20 pointer-events-none text-amber-200 text-2xl font-black drop-shadow-[0_2px_8px_#000]',
                        children: [new UIKit.Text({ tag: 'span', text: '›' })]
                    })
                );
            }

            cardChildren.push(
                new UIKit.Container({
                    className: 'relative z-20 p-2 flex items-center justify-end',
                    children: cardLocked
                        ? [new UIKit.Container({ className: 'p-1 rounded bg-stone-950/85 border border-stone-600 text-stone-300', innerHTML: lockHtml })]
                        : []
                }),
                new UIKit.Container({
                    className: 'relative z-20 p-1.5 text-center bg-black/80',
                    children: [
                        new UIKit.Text({
                            tag: 'h4',
                            text: info.title,
                            className: 'font-cinzel text-[10px] sm:text-xs font-black text-stone-300 uppercase tracking-wider line-clamp-1'
                        })
                    ]
                })
            );

            cardUI = new UIKit.Card({
                className: 'arena-carousel-card inactive relative w-28 sm:w-32 md:w-36 h-[200px] sm:h-[245px] md:h-[275px] rounded-xl overflow-hidden cursor-pointer shrink-0 flex flex-col justify-between',
                dataset: { arenaId: arena.id, index: String(arenaIdx) },
                onClick: () => {
                    if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
                    selectArena(arena.id);
                },
                children: cardChildren
            });
        }

        if (arenaCardsGridContainer) {
            arenaCardsGridContainer.add(cardUI);
        } else {
            cardUI.mount(grid);
        }
    });

    updateArenaHeroDetails();
}

function selectArena(arenaId) {
    if (currentArena === arenaId && arenaPreview.arenaId === arenaId) return;
    currentArena = arenaId;

    const sel = document.getElementById('arenaSelect');
    if (sel) sel.value = arenaId;

    renderArenaCards();

    if (arenaPreview.group && arenaPreview.scene && arenaPreview.arenaId !== currentArena) {
        buildArena3D(currentArena, arenaPreview.group, arenaPreview.scene);
        arenaPreview.arenaId = currentArena;
    }
}

function updateArenaHeroDetails() {
    const info = ARENA_DESCRIPTIONS[currentArena] || {
        title: currentArena.toUpperCase(),
        sub: "Champ de bataille préhistorique",
        desc: "Affrontez votre rival sur une terre sauvage de la préhistoire.",
        suitability: "ADAPTÉE À TOUTES LES CLASSES",
        hazards: []
    };

    const isUnlocked = typeof isArenaUnlocked === 'function' ? isArenaUnlocked(currentArena) : true;
    const eraReq = (typeof UNLOCKABLE_ARENA_ERAS !== 'undefined' && UNLOCKABLE_ARENA_ERAS[currentArena]) ? UNLOCKABLE_ARENA_ERAS[currentArena] : null;

    arenaHeroTitleSignal.value = info.title;
    arenaHeroSubTitleSignal.value = isUnlocked ? info.sub : `ARÈNE VERROUILLÉE (ÈRE ${eraReq || '?'})`;
    arenaSuitabilitySignal.value = isUnlocked ? info.suitability : `CONQUÉREZ L'ÈRE ${eraReq || '?'} EN CAMPAGNE`;

    const descEl = document.getElementById('arenaHeroDesc');
    if (descEl) {
        descEl.textContent = info.desc;
    }

    const fightBtn = document.getElementById('btnArenaFight');
    if (fightBtn) {
        fightBtn.classList.toggle('is-disabled', !isUnlocked);
    }

    if (arenaHazardBadgesContainer) {
        arenaHazardBadgesContainer.clearChildren();
        (info.hazards || []).forEach(h => {
            const iconSvg = (typeof EF_UI !== 'undefined' && EF_UI.ICONS && EF_UI.ICONS[h.iconKey])
                ? EF_UI.ICONS[h.iconKey]
                : ((typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.hazard : '!');
            const badgeCard = new UIKit.Card({
                className: `arena-hazard-badge w-24 sm:w-28 rounded-xl p-2 flex flex-col items-center justify-center text-center gap-1 ${h.isHot ? 'border-amber-500/70' : ''}`,
                create3DMesh: false,
                children: [
                    new UIKit.Container({
                        className: h.isHot ? 'text-amber-400' : 'text-stone-300',
                        innerHTML: iconSvg
                    }),
                    new UIKit.Text({
                        tag: 'div',
                        text: h.name,
                        className: 'font-chakra text-[10px] font-bold text-stone-200 tracking-wide leading-tight'
                    })
                ]
            });
            arenaHazardBadgesContainer.add(badgeCard);
        });
    }
}

function openArenaChooser(force = false) {
    if (!force && gameMode === 'campaign') {
        startMatch();
        return;
    }
    matchState = 'arena_select';
    if (typeof mainMenuVisibleSignal !== 'undefined') mainMenuVisibleSignal.value = false;
    if (typeof campaignMapVisibleSignal !== 'undefined') campaignMapVisibleSignal.value = false;
    if (typeof stopMainMenuEmberCanvas === 'function') stopMainMenuEmberCanvas();
    if (typeof stopSelectScreenEmberCanvas === 'function') stopSelectScreenEmberCanvas();
    if (typeof stopCampaignEmberCanvas === 'function') stopCampaignEmberCanvas();

    const campEl = document.getElementById('campaignScreen');
    if (campEl) campEl.classList.add('hidden');
    document.getElementById('mainMenu').classList.add('hidden');
    document.getElementById('selectScreen').classList.add('hidden');
    document.getElementById('battleScreen').classList.add('hidden');
    document.getElementById('battleScreen').classList.remove('flex');
    document.getElementById('arenaScreen').classList.remove('hidden');

    startArenaEmberCanvas();
    updatePlayerNameBadges();
    renderArenaCards();

    if (!arenaPreview.renderer) {
        setupArenaPreview('arenaPreviewCanvas');
    }
    if (arenaPreview.group && arenaPreview.scene && arenaPreview.arenaId !== currentArena) {
        buildArena3D(currentArena, arenaPreview.group, arenaPreview.scene);
        arenaPreview.arenaId = currentArena;
    }
    _arenaPreviewNeedsResize = true;

    if (typeof updateGamepadHelperHUD === 'function') {
        updateGamepadHelperHUD();
    }
}
