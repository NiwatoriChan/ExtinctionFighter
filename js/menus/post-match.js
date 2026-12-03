/* ============================================================================
 * MENU : FIN DE MATCH (EXTINCTION FIGHTER 3D — VISUAL LANGUAGE #1)
 * Plateau sculpté en pierre (stat_plaque_frame.png) avec dalles d'action
 * et boutons secondaires unifiés.
 * ============================================================================ */

const postMatchRematchLabelSignal = UIKit.signal('REVANCHE IMMÉDIATE');
const postMatchNextLabelSignal = UIKit.signal('ADVERSAIRE SUIVANT');
const postMatchNextHiddenSignal = UIKit.signal(false);

const postMatchMenuNode = new UIKit.Container({
    id: 'postMatchMenu',
    className: 'hidden absolute bottom-5 left-1/2 -translate-x-1/2 z-40 ef-stat-plaque px-4 py-3 flex flex-wrap items-center justify-center gap-3 pointer-events-auto border border-amber-500/45 shadow-2xl',
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    gap: 12,
    children: [
        new UIKit.Button({
            id: 'btnRematch',
            className: 'ef-btn-slab ef-btn-slab-cta',
            text: postMatchRematchLabelSignal
        }),
        new UIKit.Button({
            id: 'btnNextOpponent',
            hidden: postMatchNextHiddenSignal,
            className: 'ef-btn-slab',
            text: postMatchNextLabelSignal
        }),
        new UIKit.Button({
            id: 'btnReturnRoster',
            className: 'ef-btn-compact text-sky-200',
            text: 'CHANGER DE COMBATTANT'
        }),
        new UIKit.Button({
            id: 'btnPostMatchMainMenu',
            className: 'ef-btn-compact text-amber-200',
            text: 'MENU PRINCIPAL'
        })
    ]
});

function mountPostMatchMenu() {
    if (document.getElementById('postMatchMenu')) return;
    const superOverlay = document.getElementById('superFlashOverlay');
    if (superOverlay && superOverlay.parentNode) {
        postMatchMenuNode.mount(superOverlay, 'afterend');
        return;
    }
    const canvasWrapper = document.querySelector('#battleScreen > div') || document.getElementById('battleScreen');
    if (canvasWrapper) {
        postMatchMenuNode.mount(canvasWrapper, 'beforeend');
    }
}

mountPostMatchMenu();

function updatePostMatchMenuUI(winner) {
    if (gameMode === 'campaign') {
        if (winner && winner.isP1) {
            postMatchNextHiddenSignal.value = false;
            if (campaignStage < 6) {
                postMatchNextLabelSignal.value = `ÉTAPE SUIVANTE (${campaignStage + 1} / 6)`;
                postMatchRematchLabelSignal.value = `REJOUER L'ÉTAPE ${campaignStage}`;
            } else {
                postMatchNextLabelSignal.value = 'CARTE DE CAMPAGNE';
                postMatchRematchLabelSignal.value = "REJOUER CONTRE DRAK'ZUL";
            }
        } else {
            postMatchNextHiddenSignal.value = true;
            postMatchRematchLabelSignal.value = `RÉESSAYER L'ÉTAPE ${campaignStage}`;
        }
    } else {
        postMatchNextHiddenSignal.value = false;
        postMatchNextLabelSignal.value = 'ADVERSAIRE SUIVANT';
        postMatchRematchLabelSignal.value = 'REVANCHE IMMÉDIATE';
    }
}

function showPostMatchMenu(winner) {
    mountPostMatchMenu();
    updatePostMatchMenuUI(winner);
    const pmm = document.getElementById('postMatchMenu');
    if (pmm) pmm.classList.remove('hidden');
}

function hidePostMatchMenu() {
    const pmm = document.getElementById('postMatchMenu');
    if (pmm) pmm.classList.add('hidden');
}

window.showPostMatchMenu = showPostMatchMenu;
window.hidePostMatchMenu = hidePostMatchMenu;
window.updatePostMatchMenuUI = updatePostMatchMenuUI;

function initPostMatchMenu() {
    mountPostMatchMenu();

    const btnReturnRoster = document.getElementById('btnReturnRoster');
    if (btnReturnRoster) {
        btnReturnRoster.addEventListener('click', returnToSelect);
    }

    const btnMainMenu = document.getElementById('btnPostMatchMainMenu');
    if (btnMainMenu) {
        btnMainMenu.addEventListener('click', goToMainMenu);
    }

    const btnRematch = document.getElementById('btnRematch');
    if (btnRematch) {
        btnRematch.addEventListener('click', startMatch);
    }

    const btnNextOpponent = document.getElementById('btnNextOpponent');
    if (btnNextOpponent) {
        btnNextOpponent.addEventListener('click', () => {
            if (gameMode === 'campaign') {
                if (campaignStage < 6) {
                    campaignStage++;
                    startMatch();
                } else if (typeof openCampaignMap === 'function') {
                    if (typeof teardownActiveBattle === 'function') teardownActiveBattle();
                    openCampaignMap();
                } else {
                    returnToSelect();
                }
            } else {
                const unlocked = DINO_ROSTER.map((d, i) => (!d.isUnlockable || isFighterUnlocked(d.id)) ? i : -1).filter(i => i !== -1);
                let nextIdx = (p2ChoiceIndex + 1) % DINO_ROSTER.length;
                while (!unlocked.includes(nextIdx) || nextIdx === p1ChoiceIndex) {
                    nextIdx = (nextIdx + 1) % DINO_ROSTER.length;
                }
                p2ChoiceIndex = nextIdx;
                startMatch();
            }
        });
    }
}
