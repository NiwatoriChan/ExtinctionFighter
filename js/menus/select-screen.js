/* ============================================================================
 * MENU : ÉCRAN DE SÉLECTION DES COMBATTANTS (EXTINCTION FIGHTER 3D)
 * Visual Language #1 : Plaques de pierre sculptées, piédestaux 3D sombres,
 * grille 21 combattants sur dalle monolithe, jauges P1 Cyan / P2 Rouge.
 * ============================================================================ */

const FIGHTER_PORTRAIT_IMAGES = {
    trex: 'assets/portraits/trex.png',
    pachyrhino: 'assets/portraits/pachyrhino.png',
    ankylo: 'assets/portraits/ankylo.png',
    apato: 'assets/portraits/apato.png',
    parasaurolophus: 'assets/portraits/parasaurolophus.png',
    terabird: 'assets/portraits/terabird.png',
    postosuchus: 'assets/portraits/postosuchus.png',
    spinosaurus: 'assets/portraits/spinosaurus.png',
    therizino: 'assets/portraits/therizino.png',
    pulmonoscorpius: 'assets/portraits/pulmonoscorpius.png',
    stegosaurus: 'assets/portraits/stegosaurus.png',
    quetzal: 'assets/portraits/quetzal.png',
    giantsloth: 'assets/portraits/giantsloth.png',
    smilodon: 'assets/portraits/smilodon.png',
    dragon: 'assets/portraits/dragon.png',
    anomalocaris: 'assets/portraits/anomalocaris.png',
    cameroceras: 'assets/portraits/cameroceras.png',
    jaekelopterus: 'assets/portraits/jaekelopterus.png',
    dunkleosteus: 'assets/portraits/dunkleosteus.png',
    dimetrodon: 'assets/portraits/dimetrodon.png',
    gorgonopsia: 'assets/portraits/gorgonopsia.png'
};

function getFighterPortraitUrl(fighterId) {
    return FIGHTER_PORTRAIT_IMAGES[fighterId] || `assets/portraits/${fighterId}.png`;
}

const PRELOADED_PORTRAIT_IMAGES = {};
function preloadRosterPortraits() {
    try {
        Object.values(FIGHTER_PORTRAIT_IMAGES).forEach(url => {
            if (!PRELOADED_PORTRAIT_IMAGES[url]) {
                const img = new Image();
                img.src = url;
                PRELOADED_PORTRAIT_IMAGES[url] = img;
            }
        });
    } catch (_) {}
}
if (typeof window !== 'undefined') {
    if (document.readyState === 'complete') {
        setTimeout(preloadRosterPortraits, 50);
    } else {
        window.addEventListener('load', () => setTimeout(preloadRosterPortraits, 50));
    }
}

// Signaux réactifs pour les jauges et infos de sélection
const p1PowSignal = UIKit.signal(95);
const p1SpdSignal = UIKit.signal(70);
const p1DefSignal = UIKit.signal(85);
const p1RageStatSignal = UIKit.signal(80);
const p1ClassSignal = UIKit.signal('PRÉDATEUR APEX');
const p1SpecialSignal = UIKit.signal('MORSURE ÉCRASANTE');

const p2PowSignal = UIKit.signal(90);
const p2SpdSignal = UIKit.signal(55);
const p2DefSignal = UIKit.signal(100);
const p2RageStatSignal = UIKit.signal(75);
const p2ClassSignal = UIKit.signal('COLOSSE');
const p2SpecialSignal = UIKit.signal('CHARGE FRONTALE');
const p2HeaderLabelSignal = UIKit.signal('JOUEUR 2 (IA)');

function createBeastStatPlaque(prefix, isP1) {
    const powSig = isP1 ? p1PowSignal : p2PowSignal;
    const spdSig = isP1 ? p1SpdSignal : p2SpdSignal;
    const defSig = isP1 ? p1DefSignal : p2DefSignal;
    const rageSig = isP1 ? p1RageStatSignal : p2RageStatSignal;
    const classSig = isP1 ? p1ClassSignal : p2ClassSignal;
    const specSig = isP1 ? p1SpecialSignal : p2SpecialSignal;

    const barClsMain = isP1 ? 'stat-bar-cyan' : 'stat-bar-red';
    const barClsSecondary = isP1 ? 'stat-bar-cyan' : 'stat-bar-fire';
    const accentLabelCls = isP1 ? 'text-sky-400' : 'text-red-400';

    const rows = [
        { label: 'ATTAQUE', id: `${prefix}BarPow`, cls: barClsMain, sig: powSig },
        { label: 'VITESSE', id: `${prefix}BarSpd`, cls: barClsSecondary, sig: spdSig },
        { label: 'DÉFENSE', id: `${prefix}BarDef`, cls: barClsMain, sig: defSig },
        { label: 'RAGE', id: `${prefix}BarRage`, cls: barClsSecondary, sig: rageSig }
    ];

    return new UIKit.Container({
        className: 'w-full flex flex-col gap-1.5 shrink-0 z-20',
        children: [
            new UIKit.Card({
                className: 'beast-stat-plaque p-2.5 sm:p-3 flex flex-col gap-1.5 shrink-0',
                create3DMesh: false,
                children: [
                    new UIKit.Container({
                        className: 'space-y-1',
                        children: rows.map(r => new UIKit.Container({
                            className: 'flex items-center gap-2',
                            children: [
                                new UIKit.Text({
                                    tag: 'span',
                                    className: 'font-chakra font-bold text-[10px] sm:text-xs text-stone-300 w-16 uppercase tracking-wider shrink-0',
                                    text: r.label
                                }),
                                new UIKit.Progress({
                                    className: 'flex-1 stat-slot-trough',
                                    barId: r.id,
                                    barClassName: r.cls,
                                    value: r.sig
                                })
                            ]
                        }))
                    })
                ]
            }),
            new UIKit.Container({
                className: 'ef-stat-plaque px-3 py-1.5 font-chakra text-[11px] sm:text-xs font-bold leading-snug',
                children: [
                    new UIKit.Container({
                        className: 'flex items-center gap-1.5 truncate',
                        children: [
                            new UIKit.Text({ tag: 'span', className: `${accentLabelCls} uppercase tracking-wider shrink-0`, text: 'CLASSE :' }),
                            new UIKit.Text({ id: `${prefix}ClassText`, tag: 'span', className: 'text-amber-100 font-bold uppercase truncate', text: classSig })
                        ]
                    }),
                    new UIKit.Container({
                        className: 'flex items-center gap-1.5 truncate mt-0.5',
                        children: [
                            new UIKit.Text({ tag: 'span', className: 'text-amber-400 uppercase tracking-wider shrink-0', text: 'SPÉCIAL :' }),
                            new UIKit.Text({ id: `${prefix}SpecialText`, tag: 'span', className: 'text-amber-200 font-bold uppercase truncate', text: specSig })
                        ]
                    })
                ]
            })
        ]
    });
}

function buildSelectFooterPromptsHTML() {
    if (typeof EF_UI !== 'undefined' && EF_UI.promptBadgeHTML) {
        return [
            EF_UI.promptBadgeHTML('[A]', 'ENTRÉE', 'CONFIRMER', 'text-sky-300', { gpBadgeClass: 'ef-key-gp ef-key-confirm', kbBadgeClass: 'ef-key-kb ef-key-confirm' }),
            '<span class="text-stone-600">|</span>',
            EF_UI.promptBadgeHTML('[B]', 'ÉCHAP', 'RETOUR', 'text-red-300', { gpBadgeClass: 'ef-key-gp ef-key-back', kbBadgeClass: 'ef-key-kb ef-key-back' }),
            '<span class="text-stone-600">|</span>',
            EF_UI.promptBadgeHTML('[X]', 'CLIC', 'ALÉATOIRE', 'text-amber-300', { gpBadgeClass: 'ef-key-gp ef-key-alt', kbBadgeClass: 'ef-key-kb ef-key-alt' })
        ].join('');
    }
    return '<span class="text-stone-300 font-bold">ENTRÉE : CONFIRMER • ÉCHAP : RETOUR</span>';
}

const selectScreenTitleHTML = (typeof EF_UI !== 'undefined' && EF_UI.titlePlaqueHTML)
    ? EF_UI.titlePlaqueHTML({ tag: 'h1', title: 'CHOISISSEZ VOTRE BÊTE', size: 'md' })
    : '<h1 class="font-cinzel text-2xl font-black text-amber-200 uppercase">CHOISISSEZ VOTRE BÊTE</h1>';

const selectScreenRoot = new UIKit.Fullscreen({
    id: 'selectScreen',
    tag: 'section',
    className: 'hidden w-full h-full flex-1 flex flex-col justify-between character-select-stage-bg select-none relative z-10 overflow-hidden',
    flexDirection: 'column',
    justifyContent: 'space-between',
    children: [
        // Canvas des braises
        new UIKit.Container({
            id: 'selectScreenCanvasContainer',
            className: 'absolute inset-0 pointer-events-none z-10 overflow-hidden'
        }),

        // EN-TÊTE : JOUEUR 1 | PLAQUE DE TITRE | JOUEUR 2
        new UIKit.Container({
            tag: 'header',
            className: 'w-full flex items-center justify-between px-4 sm:px-8 pt-2.5 pb-1 shrink-0 z-20',
            children: [
                new UIKit.Container({
                    className: 'flex flex-col items-start min-w-[140px] sm:min-w-[200px]',
                    children: [
                        new UIKit.Text({
                            tag: 'span',
                            className: 'font-cinzel text-sky-400 font-black text-base sm:text-xl md:text-2xl tracking-widest drop-shadow-[0_0_12px_rgba(56,189,248,0.85)]',
                            text: 'JOUEUR 1'
                        }),
                        new UIKit.Container({
                            className: 'w-full h-1 bg-stone-800 rounded mt-1 border-b border-sky-500/80 shadow-[0_0_8px_rgba(56,189,248,0.6)]'
                        })
                    ]
                }),
                new UIKit.Container({
                    className: 'flex flex-col items-center shrink-0 relative z-20',
                    innerHTML: selectScreenTitleHTML
                }),
                new UIKit.Container({
                    className: 'flex flex-col items-end min-w-[140px] sm:min-w-[200px]',
                    children: [
                        new UIKit.Text({
                            id: 'p2HeaderLabel',
                            tag: 'span',
                            className: 'font-cinzel text-red-500 font-black text-base sm:text-xl md:text-2xl tracking-widest drop-shadow-[0_0_12px_rgba(239,68,68,0.85)]',
                            text: p2HeaderLabelSignal
                        }),
                        new UIKit.Container({
                            className: 'w-full h-1 bg-stone-800 rounded mt-1 border-b border-red-500/80 shadow-[0_0_8px_rgba(239,68,68,0.6)]'
                        })
                    ]
                })
            ]
        }),

        // SCÈNE 3 COLONNES : J1 3D — GRILLE CENTRALE — J2 3D
        new UIKit.Container({
            tag: 'main',
            className: 'w-full flex-1 grid grid-cols-1 lg:grid-cols-12 gap-3 sm:gap-4 items-stretch min-h-0 relative z-10 px-3 sm:px-6 py-1',
            children: [
                // COLONNE GAUCHE : J1 3D + STATS
                new UIKit.Container({
                    className: 'lg:col-span-3 flex flex-col justify-between items-center gap-2 min-h-0 overflow-hidden',
                    children: [
                        new UIKit.Container({
                            className: 'w-full flex-1 min-h-[150px] relative flex items-center justify-center overflow-hidden pedestal-stage-glow rounded-xl',
                            children: [
                                new UIKit.CustomContainer({
                                    className: 'w-full h-full relative flex items-center justify-center',
                                    canvasId: 'p1PreviewCanvas',
                                    canvasClassName: 'w-full h-full block relative z-10'
                                })
                            ]
                        }),
                        createBeastStatPlaque('p1', true)
                    ]
                }),

                // COLONNE CENTRALE : GRILLE DES BÊTES + ACTIONS
                new UIKit.Container({
                    className: 'lg:col-span-6 flex flex-col justify-center items-center gap-2.5 min-h-0 relative z-20',
                    children: [
                        new UIKit.Card({
                            className: 'beast-grid-frame w-full max-w-[650px] p-3.5 sm:p-4 relative flex flex-col justify-center',
                            create3DMesh: false,
                            children: [
                                new UIKit.Container({
                                    id: 'rosterGrid',
                                    className: 'grid grid-cols-5 sm:grid-cols-7 gap-1.5 sm:gap-2 relative z-20 w-full'
                                })
                            ]
                        }),
                        new UIKit.Container({
                            className: 'w-full max-w-[650px] flex flex-col gap-2 shrink-0 z-20',
                            children: [
                                new UIKit.Container({
                                    className: 'flex items-center justify-center gap-2 flex-wrap',
                                    children: [
                                        new UIKit.Button({
                                            id: 'btnSelectSlotP1',
                                            className: 'ef-btn-compact is-active text-sky-300',
                                            text: 'CHOISIR J1'
                                        }),
                                        new UIKit.Button({
                                            id: 'btnSelectSlotP2',
                                            className: 'ef-btn-compact text-red-300',
                                            text: 'CHOISIR IA'
                                        }),
                                        new UIKit.Button({
                                            id: 'btnToggleVsMode',
                                            className: 'ef-btn-compact text-amber-200',
                                            innerHTML: `${(typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.robot : ''} <span id="btnToggleVsModeText">MODE : VS IA</span>`
                                        }),
                                        new UIKit.Button({
                                            id: 'btnRandomFighters',
                                            className: 'ef-btn-compact text-amber-200',
                                            innerHTML: `${(typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.dice : ''} <span>ALÉATOIRE</span>`
                                        })
                                    ]
                                }),
                                new UIKit.Button({
                                    id: 'btnGoToArena',
                                    className: 'ef-btn-slab ef-btn-slab-cta w-full',
                                    text: "CHOISIR L'ARÈNE"
                                })
                            ]
                        })
                    ]
                }),

                // COLONNE DROITE : J2 3D + STATS
                new UIKit.Container({
                    className: 'lg:col-span-3 flex flex-col justify-between items-center gap-2 min-h-0 overflow-hidden',
                    children: [
                        new UIKit.Container({
                            className: 'w-full flex-1 min-h-[150px] relative flex items-center justify-center overflow-hidden pedestal-stage-glow rounded-xl',
                            children: [
                                new UIKit.CustomContainer({
                                    className: 'w-full h-full relative flex items-center justify-center',
                                    canvasId: 'p2PreviewCanvas',
                                    canvasClassName: 'w-full h-full block relative z-10'
                                })
                            ]
                        }),
                        createBeastStatPlaque('p2', false)
                    ]
                })
            ]
        }),

        // PIED DE PAGE UNIFIÉ
        new UIKit.Container({
            tag: 'footer',
            className: 'ef-footer-bar',
            children: [
                new UIKit.Button({
                    id: 'btnSelectBackToMain',
                    className: 'ef-btn-compact text-amber-200',
                    innerHTML: `${(typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.arrowLeft : '←'} <span>MENU PRINCIPAL</span>`
                }),
                new UIKit.Container({
                    className: 'ef-prompts-group mx-auto',
                    innerHTML: buildSelectFooterPromptsHTML()
                }),
                new UIKit.Container({
                    className: 'flex items-center gap-3',
                    children: [
                        new UIKit.Text({
                            id: 'selectScreenModeStatus',
                            tag: 'span',
                            className: 'text-[11px] font-chakra font-bold text-amber-300 uppercase tracking-wider hidden sm:inline',
                            text: 'SOLO VS IA'
                        }),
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

selectScreenRoot.mount(document.getElementById('appMain'));

// Générateur d'aperçus 3D réels (fallback hors-écran)
const DINO_3D_THUMBNAILS = {};
if (typeof onFighterGLBLoaded === 'function') {
    onFighterGLBLoaded((fighterId) => {
        Object.keys(DINO_3D_THUMBNAILS).forEach((k) => {
            if (k.startsWith(fighterId + '_')) delete DINO_3D_THUMBNAILS[k];
        });
    });
}
let offscreen3DRenderer = null;
let offscreen3DScene = null;
let offscreen3DCamera = null;

function getDino3DThumbnail(dino, skinIndex = 0) {
    const key = `${dino.id}_${skinIndex}`;
    if (DINO_3D_THUMBNAILS[key]) return DINO_3D_THUMBNAILS[key];

    try {
        if (!offscreen3DRenderer) {
            const canvas = document.createElement('canvas');
            canvas.width = 180;
            canvas.height = 180;
            offscreen3DRenderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
            offscreen3DRenderer.setPixelRatio(1);
            offscreen3DRenderer.setSize(180, 180, false);
            offscreen3DRenderer.outputEncoding = THREE.sRGBEncoding;
            offscreen3DRenderer.toneMapping = THREE.ACESFilmicToneMapping;
            offscreen3DRenderer.toneMappingExposure = 1.0;

            offscreen3DScene = new THREE.Scene();
            offscreen3DCamera = new THREE.PerspectiveCamera(35, 1, 0.1, 50);

            offscreen3DScene.add(new THREE.AmbientLight(0xffffff, 0.45));
            offscreen3DScene.add(new THREE.HemisphereLight(0xe2e8f0, 0x44403c, 0.65));
            const sun = new THREE.DirectionalLight(0xfff7ed, 1.25);
            sun.position.set(5, 7, 5);
            offscreen3DScene.add(sun);

            const fill = new THREE.DirectionalLight(0xdbeafe, 0.45);
            fill.position.set(-4, -1, 3);
            offscreen3DScene.add(fill);

            const rim = new THREE.DirectionalLight(0xe2e8f0, 0.65);
            rim.position.set(-4, 6, -4);
            offscreen3DScene.add(rim);
        }

        const rig = createDino3DRig(dino, skinIndex);
        const prevScale = getDinoPreviewScale(dino, rig);
        rig.root.scale.setScalar(prevScale);
        offscreen3DScene.add(rig.root);
        rig.root.rotation.y = -0.44;
        rig.root.updateMatrixWorld(true);

        animateDino3DRig({
            dino,
            scale: prevScale,
            rig,
            action: 'idle',
            actionDuration: 0,
            hitStun: 0,
            isBlocking: false
        }, 0.5, 0.016);
        rig.root.scale.setScalar(prevScale);
        rig.root.updateMatrixWorld(true);

        const headBox = new THREE.Box3().setFromObject(rig.headGroup || rig.root);
        const headCenter = new THREE.Vector3();
        headBox.getCenter(headCenter);
        const headSize = new THREE.Vector3();
        headBox.getSize(headSize);

        const headDim = Math.max(headSize.x, headSize.y, headSize.z, 0.95);
        const dist = Math.max(2.35, Math.min(headDim * 2.15, 4.5));

        const target = headCenter.clone();
        target.y -= headSize.y * 0.08;

        offscreen3DCamera.position.set(
            target.x + dist * 0.60,
            target.y + dist * 0.28,
            target.z + dist * 0.68
        );
        offscreen3DCamera.lookAt(target.x, target.y, target.z);

        offscreen3DRenderer.render(offscreen3DScene, offscreen3DCamera);
        const dataUrl = offscreen3DRenderer.domElement.toDataURL('image/png');
        offscreen3DScene.remove(rig.root);

        DINO_3D_THUMBNAILS[key] = dataUrl;
        return dataUrl;
    } catch (e) {
        console.log('DINO_THUMB_ERROR:', dino.name, e.message, e.stack);
        return '';
    }
}

function getDinoPreviewScale(dino, rig) {
    if (dino && dino.previewScale) return dino.previewScale;
    const TUNED_PREVIEW_SCALES = {
        apato: 0.72,
        dragon: 0.75,
        spinosaurus: 0.88,
        stegosaurus: 0.88,
        trex: 0.92,
        therizino: 0.92,
        ankylo: 0.95
    };
    if (dino && TUNED_PREVIEW_SCALES[dino.id]) {
        return TUNED_PREVIEW_SCALES[dino.id];
    }
    if (rig && rig.root) {
        rig.root.updateMatrixWorld(true);
        const bbox = new THREE.Box3().setFromObject(rig.root);
        const size = new THREE.Vector3();
        bbox.getSize(size);
        const maxSpan = Math.max(size.x, size.z);
        if (maxSpan > 7.2 || size.y > 5.2) {
            return Math.min(dino.scale, dino.scale * (7.2 / maxSpan), dino.scale * (5.2 / size.y));
        }
    }
    return dino ? dino.scale : 1.0;
}

let preview1 = { renderer: null, scene: null, camera: null, rig: null, dinoId: null, rimLight: null, uikitRoot: null, targetDist: 6.8, targetY: 1.3 };
let preview2 = { renderer: null, scene: null, camera: null, rig: null, dinoId: null, rimLight: null, uikitRoot: null, targetDist: 6.8, targetY: 1.3 };

function setupPreviewScene(previewObj, canvasId, isP1 = true) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.02;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(36, 1.4, 0.1, 100);
    camera.position.set(0, 2.1, 13.0);
    camera.lookAt(0, 1.70, 0);

    // Éclairage atmosphérique torchlight ancré dans la caverne sombre
    scene.add(new THREE.AmbientLight(0xfff4e6, 0.32));
    scene.add(new THREE.HemisphereLight(0xcbd5e1, 0x261f1a, 0.45));
    const dirLight = new THREE.DirectionalLight(0xfff1dc, 1.1);
    dirLight.position.set(4, 7, 5);
    scene.add(dirLight);

    const torch = new THREE.PointLight(0xf59e0b, 0.9, 14);
    torch.position.set(isP1 ? 2.5 : -2.5, 2.5, 2.5);
    scene.add(torch);

    const rimLight = new THREE.DirectionalLight(isP1 ? 0x38bdf8 : 0xf87171, 0.55);
    rimLight.position.set(isP1 ? -4 : 4, 5, -4);
    scene.add(rimLight);

    // Piédestal de basalte sombre gravé (intégré au sol de la caverne)
    const pedestalGroup = new THREE.Group();
    const baseGeo = new THREE.CylinderGeometry(2.7, 3.1, 0.42, 28);
    const baseMat = new THREE.MeshStandardMaterial({
        color: 0x181512,
        roughness: 0.96,
        metalness: 0.08
    });
    const baseMesh = new THREE.Mesh(baseGeo, baseMat);
    baseMesh.position.y = -0.44;
    pedestalGroup.add(baseMesh);

    const cylGeo = new THREE.CylinderGeometry(2.42, 2.7, 0.42, 28);
    const cylMat = new THREE.MeshStandardMaterial({
        color: 0x241f1b,
        roughness: 0.92,
        metalness: 0.12
    });
    const pedestalMesh = new THREE.Mesh(cylGeo, cylMat);
    pedestalMesh.position.y = -0.18;
    pedestalGroup.add(pedestalMesh);

    const rimGeo = new THREE.TorusGeometry(2.44, 0.08, 14, 32);
    const rimMat = new THREE.MeshStandardMaterial({ color: 0x3a322a, roughness: 0.78 });
    const rimMesh = new THREE.Mesh(rimGeo, rimMat);
    rimMesh.rotation.x = Math.PI / 2;
    rimMesh.position.y = 0.02;
    pedestalGroup.add(rimMesh);

    const mossGeo = new THREE.TorusGeometry(2.46, 0.035, 8, 24);
    const mossMat = new THREE.MeshStandardMaterial({ color: 0x2a3d20, roughness: 0.88 });
    const mossMesh = new THREE.Mesh(mossGeo, mossMat);
    mossMesh.rotation.x = Math.PI / 2;
    mossMesh.position.y = -0.06;
    pedestalGroup.add(mossMesh);

    const shadowGeo = new THREE.CircleGeometry(2.25, 32);
    const shadowMat = new THREE.MeshBasicMaterial({ color: 0x050403, transparent: true, opacity: 0.75 });
    const contactShadow = new THREE.Mesh(shadowGeo, shadowMat);
    contactShadow.rotation.x = -Math.PI / 2;
    contactShadow.position.y = 0.03;
    pedestalGroup.add(contactShadow);

    scene.add(pedestalGroup);

    const uikitRoot = new UIKit.Root(camera, renderer, { pixelSize: 0.01, width: 320, height: 280 });
    scene.add(uikitRoot);

    previewObj.renderer = renderer;
    previewObj.scene = scene;
    previewObj.camera = camera;
    previewObj.rimLight = rimLight;
    previewObj.uikitRoot = uikitRoot;
}

function getP2EffectiveDino() {
    if (gameMode === 'campaign') {
        if (typeof pendingCampaignEra !== 'undefined' && pendingCampaignEra && Array.isArray(pendingCampaignEra.waves) && pendingCampaignEra.waves.length > 0) {
            const bossWave = pendingCampaignEra.waves[pendingCampaignEra.waves.length - 1];
            if (bossWave.baseDino === 'dragon' && typeof DRAGON_BOSS !== 'undefined' && DRAGON_BOSS) {
                return DRAGON_BOSS;
            }
            const found = DINO_ROSTER.find(d => d.id === bossWave.baseDino);
            if (found) {
                return Object.assign({}, found, {
                    name: bossWave.bossName || found.name,
                    fullName: bossWave.bossTitle || found.fullName,
                    role: pendingCampaignEra.shortLabel || "BOSS D'ÈRE",
                    special1Name: bossWave.signatureMove || found.special1Name,
                    accentColor: bossWave.accentColor || found.accentColor
                });
            }
        }
        if (campaignStage === 6 && typeof DRAGON_BOSS !== 'undefined' && DRAGON_BOSS) {
            return DRAGON_BOSS;
        }
        if (campaignOpponents && campaignOpponents[campaignStage - 1] !== undefined) {
            return DINO_ROSTER[campaignOpponents[campaignStage - 1]];
        }
    }
    return DINO_ROSTER[p2ChoiceIndex] || DINO_ROSTER[1];
}

function updatePreviewModels(time) {
    const selectSec = document.getElementById('selectScreen');
    if (!selectSec || selectSec.classList.contains('hidden')) return;

    if (!preview1.renderer) setupPreviewScene(preview1, 'p1PreviewCanvas', true);
    if (!preview2.renderer) setupPreviewScene(preview2, 'p2PreviewCanvas', false);

    const p1Dino = DINO_ROSTER[p1ChoiceIndex] || DINO_ROSTER[0];
    const p2Dino = getP2EffectiveDino();
    const p2Skin = (gameMode === 'campaign' && campaignStage === 6) ? 0 : p2SkinIndex;

    [
        { p: preview1, dino: p1Dino, skinIndex: p1SkinIndex, canvasId: 'p1PreviewCanvas', dir: 1 },
        { p: preview2, dino: p2Dino, skinIndex: p2Skin, canvasId: 'p2PreviewCanvas', dir: -1 }
    ].forEach(item => {
        if (!item.p.renderer) return;
        const canvas = document.getElementById(item.canvasId);
        if (!canvas || !canvas.parentElement) return;

        const rect = canvas.parentElement.getBoundingClientRect();
        const w = rect.width > 0 ? rect.width : (canvas.clientWidth || 320);
        const h = rect.height > 0 ? rect.height : (canvas.clientHeight || 280);
        if (item.p.lastW !== Math.floor(w) || item.p.lastH !== Math.floor(h)) {
            item.p.lastW = Math.floor(w);
            item.p.lastH = Math.floor(h);
            item.p.renderer.setSize(w, h, false);
            item.p.camera.aspect = w / h;
            item.p.camera.updateProjectionMatrix();
        }

        if (item.p.dinoId !== item.dino.id || item.p.skinIndex !== item.skinIndex) {
            if (item.p.rig) item.p.scene.remove(item.p.rig.root);
            item.p.rig = createDino3DRig(item.dino, item.skinIndex);
            const prevScale = getDinoPreviewScale(item.dino, item.p.rig);
            item.p.rig.root.scale.setScalar(prevScale);
            item.p.scene.add(item.p.rig.root);
            item.p.dinoId = item.dino.id;
            item.p.skinIndex = item.skinIndex;
            item.p.previewScale = prevScale;
            item.p.rig.root.updateMatrixWorld(true);
        }

        if (item.p.rig) {
            const prevScale = item.p.previewScale || getDinoPreviewScale(item.dino, item.p.rig);
            const baseRot = item.dir === 1 ? -0.42 : (Math.PI + 0.42);
            const sway = Math.sin(time * 0.0012) * 0.05;
            item.p.rig.root.rotation.y = baseRot + sway * item.dir;

            animateDino3DRig({
                dino: item.dino,
                scale: prevScale,
                rig: item.p.rig,
                action: 'idle',
                actionDuration: 0,
                hitStun: 0,
                isBlocking: false
            }, time * 0.001, 0.016);
            item.p.rig.root.scale.setScalar(prevScale);
            item.p.rig.root.updateMatrixWorld(true);

            const target = new THREE.Vector3(0, 1.70, 0);
            const aspect = item.p.camera.aspect || 1.0;
            const dist = Math.max(12.8, 12.0 / Math.min(aspect, 1.0));
            item.p.camera.position.set(item.dir * 0.45, 2.10, dist);
            item.p.camera.lookAt(target.x, target.y, target.z);
        }

        if (item.p.rimLight) {
            item.p.rimLight.color.setHex(item.dir === 1 ? 0x38bdf8 : 0xf87171);
        }

        if (item.p.uikitRoot) {
            item.p.uikitRoot.update(0.016);
        }

        item.p.renderer.render(item.p.scene, item.p.camera);
    });
}

let _rosterUIIsBuilt = false;

function launchCampaignFromSelectScreen() {
    if (typeof pendingCampaignEra !== 'undefined' && pendingCampaignEra && typeof startCampaignEraLevel === 'function') {
        const eraToLaunch = pendingCampaignEra;
        pendingCampaignEra = null;
        startCampaignEraLevel(eraToLaunch, DINO_ROSTER[p1ChoiceIndex] || DINO_ROSTER[0]);
    } else {
        startMatch();
    }
}

function initRosterUI(forceRebuild = false) {
    const gridNode = UIKit.getElementById('rosterGrid');
    if (!gridNode) return;
    if (_rosterUIIsBuilt && !forceRebuild) {
        updateSelectScreenUI();
        return;
    }
    gridNode.clearChildren();
    _rosterUIIsBuilt = true;

    const lockIconHtml = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.lock : '🔒';

    DINO_ROSTER.forEach((dino, idx) => {
        const isLocked = dino.isUnlockable && !isFighterUnlocked(dino.id);

        if (isLocked) {
            const portraitUrl = getFighterPortraitUrl(dino.id);
            const lockedCard = new UIKit.Card({
                dataset: { index: idx },
                className: `beast-card stone-card ${idx === p1ChoiceIndex ? 'selected-p1' : ''} ${idx === p2ChoiceIndex ? 'selected-p2' : ''} opacity-75 border-dashed border-amber-500/40`,
                onClick: () => {
                    sfx.playCooldownWarning();
                    const eraReq = (typeof UNLOCKABLE_FIGHTER_ERAS !== 'undefined' && UNLOCKABLE_FIGHTER_ERAS[dino.id]) ? UNLOCKABLE_FIGHTER_ERAS[dino.id] : null;
                    const msg = eraReq
                        ? `COMBATTANT VERROUILLÉ — Conquérez l'Ère ${eraReq} en Campagne !`
                        : `COMBATTANT VERROUILLÉ — Terminez la Campagne pour le débloquer !`;
                    spawnFloatingPopup(0, msg, '#ef4444');
                },
                children: [
                    new UIKit.Container({
                        className: 'w-full flex-1 relative overflow-hidden bg-black/60 flex items-center justify-center',
                        children: [
                            new UIKit.Image({
                                src: portraitUrl,
                                alt: 'Verrouillé',
                                className: 'w-full h-full object-cover filter brightness-[0.25] grayscale contrast-125',
                                onError: (e, img) => { img.style.display = 'none'; }
                            }),
                            new UIKit.Container({
                                className: 'absolute inset-0 flex items-center justify-center text-amber-300/90 filter drop-shadow-[0_2px_6px_rgba(0,0,0,0.95)] z-10',
                                innerHTML: lockIconHtml
                            })
                        ]
                    }),
                    new UIKit.Text({
                        tag: 'div',
                        className: 'beast-name-plaque text-stone-400',
                        text: '???'
                    })
                ]
            });
            gridNode.add(lockedCard);
        } else {
            const portraitUrl = getFighterPortraitUrl(dino.id);
            const unlockedCard = new UIKit.Card({
                dataset: { index: idx },
                className: `beast-card stone-card ${idx === p1ChoiceIndex ? 'selected-p1' : ''} ${idx === p2ChoiceIndex ? 'selected-p2' : ''}`,
                onClick: () => {
                    sfx.playHit(false);
                    if (gameMode === 'campaign') {
                        if (p1ChoiceIndex === idx) {
                            launchCampaignFromSelectScreen();
                            return;
                        }
                        p1ChoiceIndex = idx;
                        if (campaignStage < 6 && campaignOpponents && campaignOpponents[campaignStage - 1] === idx) {
                            for (let k = 0; k < DINO_ROSTER.length; k++) {
                                if (k !== idx && !DINO_ROSTER[k].isBoss && (!DINO_ROSTER[k].isUnlockable || isFighterUnlocked(DINO_ROSTER[k].id))) {
                                    campaignOpponents[campaignStage - 1] = k;
                                    break;
                                }
                            }
                        }
                    } else {
                        if (activeSelectSlot === 1) {
                            p1ChoiceIndex = idx;
                            if (gameMode === 'pvp') activeSelectSlot = 2;
                        } else {
                            p2ChoiceIndex = idx;
                            activeSelectSlot = 1;
                        }
                    }
                    updateSelectScreenUI();
                },
                onDblClick: () => {
                    if (gameMode === 'campaign') {
                        p1ChoiceIndex = idx;
                        launchCampaignFromSelectScreen();
                    } else {
                        if (activeSelectSlot === 1) {
                            p1ChoiceIndex = idx;
                        } else {
                            p2ChoiceIndex = idx;
                        }
                        openArenaChooser();
                    }
                },
                children: [
                    new UIKit.Badge({
                        tag: 'div',
                        className: `p1-flag-badge ${idx === p1ChoiceIndex ? '' : 'hidden'}`,
                        text: 'J1'
                    }),
                    new UIKit.Badge({
                        tag: 'div',
                        className: `p2-flag-badge ${idx === p2ChoiceIndex ? '' : 'hidden'}`,
                        text: 'J2'
                    }),
                    new UIKit.Container({
                        className: 'w-full flex-1 relative overflow-hidden bg-stone-900/60 flex items-center justify-center',
                        children: [
                            new UIKit.Image({
                                src: portraitUrl,
                                alt: dino.name,
                                className: 'w-full h-full object-cover object-center filter drop-shadow-[0_4px_8px_rgba(0,0,0,0.85)] transition-transform duration-300'
                            })
                        ]
                    }),
                    new UIKit.Text({
                        tag: 'div',
                        className: 'beast-name-plaque',
                        text: dino.name
                    })
                ]
            });
            gridNode.add(unlockedCard);
        }
    });

    // Emplacement 21 : Boss Drak'Zul (verrouillé tant que l'Ère 13 n'est pas conquise)
    if (!DINO_ROSTER.some(d => d.id === 'dragon')) {
        const bossCard = new UIKit.Card({
            className: 'beast-card stone-card opacity-90 border border-red-500/60 shadow-[0_0_14px_rgba(220,38,38,0.35)] cursor-pointer',
            onClick: () => {
                sfx.playCooldownWarning();
                spawnFloatingPopup(0, "BOSS FINAL — Conquérez l'Ère 13 de la Campagne pour débloquer Drak'Zul !", '#ef4444');
            },
            children: [
                new UIKit.Container({
                    className: 'w-full flex-1 relative overflow-hidden bg-red-950/40 flex items-center justify-center',
                    children: [
                        new UIKit.Image({
                            src: getFighterPortraitUrl('dragon'),
                            alt: "Drak'Zul",
                            className: 'w-full h-full object-cover object-center filter brightness-[0.4] contrast-125'
                        }),
                        new UIKit.Container({
                            className: 'absolute inset-0 flex items-center justify-center text-red-300/90 z-10',
                            innerHTML: lockIconHtml
                        }),
                        new UIKit.Badge({
                            className: 'absolute top-0 right-0 bg-red-700 text-white font-chakra font-bold text-[9px] px-1.5 py-0.5 rounded-bl shadow z-20',
                            text: 'BOSS'
                        })
                    ]
                }),
                new UIKit.Text({
                    tag: 'div',
                    className: 'beast-name-plaque text-red-300 font-bold',
                    text: "DRAK'ZUL"
                })
            ]
        });
        gridNode.add(bossCard);
    }

    updateSelectScreenUI();
}

function updateSelectScreenUI() {
    const unlockedIndices = DINO_ROSTER
        .map((d, i) => (!d.isUnlockable || isFighterUnlocked(d.id)) ? i : -1)
        .filter(i => i !== -1);
    const fallbackP1 = unlockedIndices.length > 0 ? unlockedIndices[0] : 0;
    const fallbackP2 = unlockedIndices.length > 1 ? unlockedIndices[1] : fallbackP1;

    if (DINO_ROSTER[p1ChoiceIndex] && DINO_ROSTER[p1ChoiceIndex].isUnlockable && !isFighterUnlocked(DINO_ROSTER[p1ChoiceIndex].id)) {
        p1ChoiceIndex = fallbackP1;
    }
    if (DINO_ROSTER[p2ChoiceIndex] && DINO_ROSTER[p2ChoiceIndex].isUnlockable && !isFighterUnlocked(DINO_ROSTER[p2ChoiceIndex].id)) {
        p2ChoiceIndex = fallbackP2;
    }

    const p1 = DINO_ROSTER[p1ChoiceIndex] || DINO_ROSTER[0];
    const p2 = getP2EffectiveDino();

    const modeStatusEl = document.getElementById('selectScreenModeStatus');
    const slot1Btn = document.getElementById('btnSelectSlotP1');
    const slot2Btn = document.getElementById('btnSelectSlotP2');
    const toggleVsModeBtn = document.getElementById('btnToggleVsMode');
    const isEraPending = gameMode === 'campaign' && typeof pendingCampaignEra !== 'undefined' && pendingCampaignEra;

    if (gameMode === 'campaign') {
        if (modeStatusEl) {
            modeStatusEl.textContent = isEraPending
                ? `CAMPAGNE : ${pendingCampaignEra.shortLabel.toUpperCase()}`
                : `CAMPAGNE : ÉTAPE ${campaignStage} / ${CAMPAIGN_TOTAL_STAGES}`;
        }
        if (slot1Btn) slot1Btn.classList.add('hidden');
        if (slot2Btn) slot2Btn.classList.add('hidden');
        if (toggleVsModeBtn) toggleVsModeBtn.classList.add('hidden');
        if (isEraPending) {
            const waves = pendingCampaignEra.waves;
            const bossWave = Array.isArray(waves) && waves.length > 0 ? waves[waves.length - 1] : null;
            p2HeaderLabelSignal.value = bossWave && bossWave.bossName ? bossWave.bossName : "BOSS D'ÈRE";
        } else {
            p2HeaderLabelSignal.value = campaignStage === 6 ? "DRAK'ZUL" : `ÉTAPE ${campaignStage}`;
        }
    } else {
        if (slot1Btn) {
            slot1Btn.classList.remove('hidden');
            slot1Btn.classList.toggle('is-active', activeSelectSlot === 1);
        }
        if (slot2Btn) {
            slot2Btn.classList.remove('hidden');
            slot2Btn.classList.toggle('is-active', activeSelectSlot === 2);
            slot2Btn.textContent = gameMode === 'cpu' ? 'CHOISIR IA' : (gameMode === 'practice' ? 'MANNEQUIN' : 'CHOISIR J2');
        }
        if (toggleVsModeBtn) {
            toggleVsModeBtn.classList.remove('hidden');
            const toggleVsModeText = document.getElementById('btnToggleVsModeText');
            if (toggleVsModeText) {
                toggleVsModeText.textContent = gameMode === 'cpu'
                    ? 'MODE : VS IA'
                    : (gameMode === 'practice' ? 'MODE : ENTRAÎNEMENT' : 'MODE : 2 JOUEURS');
            }
        }
        if (modeStatusEl) {
            modeStatusEl.textContent = gameMode === 'pvp'
                ? 'VERSUS LOCAL (2J)'
                : (gameMode === 'practice' ? 'ENTRAÎNEMENT' : 'SOLO VS IA');
        }
        p2HeaderLabelSignal.value = gameMode === 'pvp' ? 'JOUEUR 2 (HUMAIN)' : (gameMode === 'practice' ? 'MANNEQUIN' : 'JOUEUR 2 (IA)');
    }

    p1SkinIndex = 0;
    p2SkinIndex = 0;

    UIKit.batch(() => {
        p1PowSignal.value = p1.stats ? p1.stats.pow : 95;
        p1SpdSignal.value = p1.stats ? p1.stats.spd : 70;
        p1DefSignal.value = p1.stats ? p1.stats.def : 85;
        p1RageStatSignal.value = Math.min(100, Math.round(((p1.stats ? p1.stats.pow : 90) * 0.75) + ((100 - (p1.stats ? p1.stats.def : 80)) * 0.45)));
        p1ClassSignal.value = (p1.role || 'PRÉDATEUR APEX').toUpperCase();
        p1SpecialSignal.value = (p1.special1Name || 'MORSURE PRIMALE').split('(')[0].trim().toUpperCase();

        p2PowSignal.value = p2.stats ? p2.stats.pow : 90;
        p2SpdSignal.value = p2.stats ? p2.stats.spd : 55;
        p2DefSignal.value = p2.stats ? p2.stats.def : 100;
        p2RageStatSignal.value = Math.min(100, Math.round(((p2.stats ? p2.stats.pow : 85) * 0.75) + ((100 - (p2.stats ? p2.stats.def : 90)) * 0.45)));
        p2ClassSignal.value = (p2.role || 'COLOSSE').toUpperCase();
        p2SpecialSignal.value = (p2.special1Name || 'CHARGE SISMIQUE').split('(')[0].trim().toUpperCase();
    });

    const btnGoToArena = document.getElementById('btnGoToArena');
    if (btnGoToArena) {
        const swordsIcon = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.swords : '';
        const arrowIcon = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.arrowRight : '➔';
        if (gameMode === 'campaign') {
            if (isEraPending) {
                const arenaLabel = (pendingCampaignEra.reward && pendingCampaignEra.reward.arenaName) || pendingCampaignEra.arenaId || 'ARÈNE';
                btnGoToArena.innerHTML = `${swordsIcon} <span>LANCER ${pendingCampaignEra.shortLabel.toUpperCase()} • ${p1.name} (${arenaLabel})</span> ${arrowIcon}`;
            } else {
                const themedArenaId = typeof getThemedArenaForFighter === 'function' ? getThemedArenaForFighter(p2.id) : 'volcano';
                const arenaObj = typeof ARENAS !== 'undefined' && ARENAS[themedArenaId];
                const arenaLabel = arenaObj ? arenaObj.label.split('(')[0].trim() : themedArenaId;
                btnGoToArena.innerHTML = campaignStage === 6
                    ? `${swordsIcon} <span>DÉFIER LE BOSS DRAK'ZUL</span> ${arrowIcon}`
                    : `${swordsIcon} <span>DÉFIER L'ÉTAPE ${campaignStage} • ${p2.name} (${arenaLabel})</span> ${arrowIcon}`;
            }
        } else {
            btnGoToArena.innerHTML = `<span>CHOISIR L'ARÈNE DE COMBAT</span> ${arrowIcon}`;
        }
        btnGoToArena.className = 'ef-btn-slab ef-btn-slab-cta w-full';
    }

    document.querySelectorAll('#rosterGrid .beast-card').forEach((card, i) => {
        const isP1 = i === p1ChoiceIndex;
        const isP2 = (gameMode === 'campaign' && !isEraPending && campaignStage < 6)
            ? (campaignOpponents && i === campaignOpponents[campaignStage - 1])
            : (gameMode !== 'campaign' && i === p2ChoiceIndex);

        card.classList.toggle('selected-p1', isP1);
        card.classList.toggle('selected-p2', isP2);
        const p1Badge = card.querySelector('.p1-flag-badge');
        const p2Badge = card.querySelector('.p2-flag-badge');
        if (p1Badge) p1Badge.classList.toggle('hidden', !isP1);
        if (p2Badge) p2Badge.classList.toggle('hidden', !isP2);
    });
}

const selectScreenEmberCtrl = (typeof EF_UI !== 'undefined' && EF_UI.createEmberController)
    ? EF_UI.createEmberController('selectScreenCanvas', {
        containerId: 'selectScreenCanvasContainer',
        count: 34,
        isVisibleFn: () => {
            const sec = typeof document !== 'undefined' ? document.getElementById('selectScreen') : null;
            return Boolean(sec && !sec.classList.contains('hidden'));
        }
    })
    : { start() {}, stop() {} };

function stopSelectScreenEmberCanvas() {
    selectScreenEmberCtrl.stop();
}

function startSelectScreenEmberCanvas() {
    selectScreenEmberCtrl.start();
}

function goToSelectScreen() {
    matchState = 'select';
    if (typeof mainMenuVisibleSignal !== 'undefined') mainMenuVisibleSignal.value = false;
    if (typeof campaignMapVisibleSignal !== 'undefined') campaignMapVisibleSignal.value = false;
    if (typeof stopMainMenuEmberCanvas === 'function') stopMainMenuEmberCanvas();
    if (typeof stopArenaEmberCanvas === 'function') stopArenaEmberCanvas();
    if (typeof stopCampaignEmberCanvas === 'function') stopCampaignEmberCanvas();

    const mainMenu = document.getElementById('mainMenu');
    if (mainMenu) mainMenu.classList.add('hidden');
    const campaignScreen = document.getElementById('campaignScreen');
    if (campaignScreen) campaignScreen.classList.add('hidden');
    const battleScreen = document.getElementById('battleScreen');
    if (battleScreen) {
        battleScreen.classList.add('hidden');
        battleScreen.classList.remove('flex');
    }
    const arenaScreen = document.getElementById('arenaScreen');
    if (arenaScreen) arenaScreen.classList.add('hidden');
    const selectScreen = document.getElementById('selectScreen');
    if (selectScreen) selectScreen.classList.remove('hidden');

    const pmm = document.getElementById('postMatchMenu');
    if (pmm) pmm.classList.add('hidden');

    startSelectScreenEmberCanvas();
    initRosterUI(true);
    updateSelectScreenUI();
    if (typeof updateGamepadHelperHUD === 'function') {
        updateGamepadHelperHUD();
    }
}

function returnToSelect() {
    if (typeof teardownActiveBattle === 'function') {
        teardownActiveBattle();
    }
    goToSelectScreen();
}

function initSelectScreenMenu() {
    startSelectScreenEmberCanvas();
    const btnBackMain = document.getElementById('btnSelectBackToMain');
    if (btnBackMain) {
        btnBackMain.addEventListener('click', () => {
            sfx.playHit(false);
            if (gameMode === 'campaign' && typeof pendingCampaignEra !== 'undefined' && pendingCampaignEra && typeof openCampaignMap === 'function') {
                pendingCampaignEra = null;
                openCampaignMap();
            } else {
                goToMainMenu();
            }
        });
    }

    const btnP1 = document.getElementById('btnSelectSlotP1');
    if (btnP1) {
        btnP1.addEventListener('click', () => {
            activeSelectSlot = 1;
            updateSelectScreenUI();
        });
    }
    const btnP2 = document.getElementById('btnSelectSlotP2');
    if (btnP2) {
        btnP2.addEventListener('click', () => {
            if (gameMode !== 'campaign') {
                activeSelectSlot = 2;
                updateSelectScreenUI();
            }
        });
    }

    function toggleVsMode() {
        if (gameMode === 'campaign') return;
        if (typeof sfx !== 'undefined' && sfx.playHit) sfx.playHit(false);
        gameMode = (gameMode === 'cpu') ? 'pvp' : 'cpu';
        updateSelectScreenUI();
    }

    const toggleVsModeBtn = document.getElementById('btnToggleVsMode');
    if (toggleVsModeBtn) {
        toggleVsModeBtn.addEventListener('click', toggleVsMode);
    }

    const btnRnd = document.getElementById('btnRandomFighters');
    if (btnRnd) {
        btnRnd.addEventListener('click', () => {
            sfx.playHit(false);
            const unlockedIndices = DINO_ROSTER.map((d, i) => (!d.isUnlockable || isFighterUnlocked(d.id)) ? i : -1).filter(i => i !== -1);
            p1ChoiceIndex = unlockedIndices[Math.floor(Math.random() * unlockedIndices.length)];
            if (gameMode !== 'campaign') {
                do {
                    p2ChoiceIndex = unlockedIndices[Math.floor(Math.random() * unlockedIndices.length)];
                } while (p2ChoiceIndex === p1ChoiceIndex && unlockedIndices.length > 1);
            }
            updateSelectScreenUI();
        });
    }

    const btnGoToArena = document.getElementById('btnGoToArena');
    if (btnGoToArena) {
        btnGoToArena.addEventListener('click', () => {
            sfx.playHit(false);
            if (gameMode === 'campaign') {
                launchCampaignFromSelectScreen();
            } else {
                openArenaChooser();
            }
        });
    }
}

function showFighterUnlockedModal(fighterId = 'smilodon') {
    const existing = document.getElementById('unlockedFighterModal');
    if (existing) existing.remove();

    sfx.playGong();
    sfx.playRoar(70, 0.7);

    const dino = DINO_ROSTER.find(d => d.id === fighterId)
        || (fighterId === 'dragon' && typeof DRAGON_BOSS !== 'undefined' && DRAGON_BOSS ? DRAGON_BOSS : null)
        || DINO_ROSTER[DINO_ROSTER.length - 1];
    const portraitUrl = getFighterPortraitUrl(dino.id);
    const unlockedIdx = DINO_ROSTER.findIndex(d => d.id === dino.id);

    const crownHtml = (typeof EF_UI !== 'undefined' && EF_UI.ICONS) ? EF_UI.ICONS.crown : '';
    const titlePlaque = (typeof EF_UI !== 'undefined' && EF_UI.titlePlaqueHTML)
        ? EF_UI.titlePlaqueHTML({ title: 'COMBATTANT DÉBLOQUÉ', subtitle: `${dino.name} • ${dino.fullName.toUpperCase()}`, size: 'sm' })
        : `<h2 class="mk-title text-2xl font-black">COMBATTANT DÉBLOQUÉ</h2>`;

    const unlockedModalNode = new UIKit.Dialog({
        id: 'unlockedFighterModal',
        open: true,
        className: 'fixed inset-0 bg-black/90 backdrop-blur-md z-50 flex items-center justify-center p-4 select-none',
        children: [
            new UIKit.Card({
                className: 'ef-slab-panel max-w-lg w-full p-6 text-center flex flex-col items-center gap-3',
                create3DMesh: false,
                children: [
                    new UIKit.Container({
                        className: 'w-11 h-11 rounded-full bg-amber-950/90 border border-amber-400 text-amber-300 flex items-center justify-center shadow-lg',
                        innerHTML: crownHtml
                    }),
                    new UIKit.Container({
                        className: 'w-full flex justify-center',
                        innerHTML: titlePlaque
                    }),
                    new UIKit.Container({
                        className: 'w-32 h-32 rounded-xl border-2 border-amber-400/80 p-1 bg-stone-950 shadow-inner flex items-center justify-center overflow-hidden',
                        children: [
                            new UIKit.Image({
                                src: portraitUrl,
                                alt: dino.name,
                                className: 'w-full h-full object-cover rounded-lg'
                            })
                        ]
                    }),
                    new UIKit.Text({ tag: 'p', className: 'text-xs sm:text-sm text-amber-200 italic', text: dino.title }),
                    new UIKit.Container({
                        tag: 'p',
                        className: 'text-xs text-stone-300 max-w-md leading-relaxed',
                        innerHTML: `Victoire en Campagne ! Le redoutable <strong>${dino.fullName}</strong> rejoint définitivement votre roster.`
                    }),
                    new UIKit.Container({
                        className: 'grid grid-cols-3 gap-2 w-full max-w-xs text-center',
                        children: [
                            new UIKit.Card({
                                className: 'ef-stat-plaque p-2',
                                children: [
                                    new UIKit.Text({ className: 'text-[10px] text-stone-400 uppercase font-bold block', text: 'Attaque' }),
                                    new UIKit.Text({ className: 'text-sm font-bold text-red-400 block', text: `${dino.stats.pow}%` })
                                ]
                            }),
                            new UIKit.Card({
                                className: 'ef-stat-plaque p-2',
                                children: [
                                    new UIKit.Text({ className: 'text-[10px] text-stone-400 uppercase font-bold block', text: 'Vitesse' }),
                                    new UIKit.Text({ className: 'text-sm font-bold text-amber-400 block', text: `${dino.stats.spd}%` })
                                ]
                            }),
                            new UIKit.Card({
                                className: 'ef-stat-plaque p-2',
                                children: [
                                    new UIKit.Text({ className: 'text-[10px] text-stone-400 uppercase font-bold block', text: 'Défense' }),
                                    new UIKit.Text({ className: 'text-sm font-bold text-sky-400 block', text: `${dino.stats.def}%` })
                                ]
                            })
                        ]
                    }),
                    new UIKit.Container({
                        className: 'flex flex-col sm:flex-row gap-3 w-full mt-1',
                        children: [
                            new UIKit.Button({
                                id: 'btnPlayWithUnlocked',
                                className: 'ef-btn-slab ef-btn-slab-cta flex-1',
                                text: `CHOISIR ${dino.name}`,
                                onClick: () => {
                                    unlockedModalNode.dispose();
                                    const m = document.getElementById('unlockedFighterModal');
                                    if (m) m.remove();
                                    sfx.playHit(false);
                                    if (unlockedIdx >= 0) {
                                        p1ChoiceIndex = unlockedIdx;
                                        activeSelectSlot = 1;
                                    }
                                    returnToSelect();
                                }
                            }),
                            new UIKit.Button({
                                id: 'btnCloseUnlockedModal',
                                className: 'ef-btn-compact px-5',
                                text: 'CONTINUER',
                                onClick: () => {
                                    unlockedModalNode.dispose();
                                    const m = document.getElementById('unlockedFighterModal');
                                    if (m) m.remove();
                                    sfx.playHit(false);
                                    initRosterUI(true);
                                }
                            })
                        ]
                    })
                ]
            })
        ]
    });

    unlockedModalNode.mount(document.body);
}
