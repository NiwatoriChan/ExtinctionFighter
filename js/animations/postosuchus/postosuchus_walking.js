// ============================================================================
// js/animations/postosuchus/postosuchus_walking.js — Postosuchus Walk, Sprint & Dash
// Biomécanique rauisuchienne :
//   - Marche normale : "High Walk" diagonal d'archosaurien (paires FL+RR / FR+RL)
//     avec ondulation latérale du rachis, contre-stabilisation cervicale & balancier caudal
//   - Sprint : Charge bondissante / semi-bipède rapide (inspirée de la locomotion
//     facultativement bipède & du galop haut crocodilien)
//   - Dash Avant : Torpille rase d'embuscade toutes mâchoires ouvertes
//   - Dash Arrière : Repli bondissant sur les puissants membres postérieurs en piliers
// ============================================================================

registerFighterAnimation('postosuchus', {
    animateWalk(ctx) {
        const { fighter, rig, baseHipsY, time, isMovingBackward } = ctx;

        const moveDir = fighter ? (fighter.vx * fighter.facing) : 0;
        const isSprinting = Boolean(
            fighter && (fighter.isSprinting || fighter.sprintDuration > 0.25 || moveDir > 6.5)
        );
        const isRetreat = Boolean(isMovingBackward || (fighter && moveDir < -0.5));

        if (isSprinting && !isRetreat) {
            // --- SPRINT : GALOP PRÉDATEUR BONDISSANT / POURSUITE SEMI-BIPÈDE ---
            const sprintBoost = fighter && fighter.sprintDuration
                ? Math.min(1.0, 0.55 + fighter.sprintDuration * 1.4)
                : 1.0;
            const gPhase = time * 15.2;
            const gallop = Math.sin(gPhase);
            const gallopCos = Math.cos(gPhase);

            rig.hips.position.y = baseHipsY * 0.88 + Math.abs(gallop) * 0.20 * sprintBoost;
            rig.hips.rotation.z = (-0.08 + gallop * 0.14) * sprintBoost;
            rig.hips.rotation.x = gallopCos * 0.06;

            rig.torso.rotation.z = (-0.12 - gallop * 0.08) * sprintBoost;
            rig.torso.rotation.y = gallopCos * 0.10;

            if (rig.neck) {
                rig.neck.rotation.z = (-0.14 + gallop * 0.06) * sprintBoost;
                rig.neck.rotation.y = -gallopCos * 0.08;
            }
            if (rig.headGroup) {
                rig.headGroup.rotation.z = 0.22 * sprintBoost;
                rig.headGroup.rotation.y = -gallopCos * 0.05;
            }
            if (rig.jaw) {
                rig.jaw.rotation.z = -0.30 - Math.abs(gallop) * 0.22;
            }

            // Galop asymétrique bondissant : amplitudes calibrées pour 0 croisement entre pattes avant/arrière
            if (rig.legs && rig.legs.length >= 4) {
                const frontA = Math.sin(gPhase) * 0.46;
                const frontB = Math.sin(gPhase + 0.55) * 0.44;
                const rearA = Math.sin(gPhase + Math.PI) * 0.50;
                const rearB = Math.sin(gPhase + Math.PI + 0.55) * 0.48;
                rig.legs[0].rotation.z = 0.10 + frontA;
                rig.legs[1].rotation.z = 0.10 + frontB;
                rig.legs[2].rotation.z = -0.12 + rearA;
                rig.legs[3].rotation.z = -0.12 + rearB;
            }

            // Queue tendue en gouvernail horizontal dynamique
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (!seg) return;
                    seg.rotation.z = -0.08 - gallop * (0.04 + i * 0.015);
                    seg.rotation.y = Math.sin(gPhase - i * 0.55) * (0.12 + i * 0.045);
                });
            }
            return;
        }

        // --- MARCHE NORMALE : "HIGH WALK" DIAGONAL D'ARCHOSAURIEN & RECUL DÉFENSIF ---
        const freq = isRetreat ? 9.8 : 11.4;
        const phase = time * freq;
        const s = Math.sin(phase);
        const c = Math.cos(phase);

        // Double rebond vertical doux synchronisé sur chaque poser diagonal
        rig.hips.position.y = baseHipsY + Math.abs(s) * (isRetreat ? 0.07 : 0.11);
        rig.hips.rotation.x = s * (isRetreat ? 0.04 : 0.065);
        rig.hips.rotation.z = isRetreat ? 0.09 : (-0.03 + Math.abs(c) * 0.03);

        // Ondulation latérale reptilienne du tronc
        rig.torso.rotation.y = c * (isRetreat ? 0.09 : 0.14);
        rig.torso.rotation.z = isRetreat ? 0.06 : -0.04;

        // Contre-stabilisation cervicale : la tête reste verrouillée sur l'adversaire
        if (rig.neck) {
            rig.neck.rotation.y = -c * 0.10;
            rig.neck.rotation.z = isRetreat ? 0.10 : (0.04 + s * 0.03);
        }
        if (rig.headGroup) {
            rig.headGroup.rotation.y = -c * 0.06;
            rig.headGroup.rotation.z = isRetreat ? -0.08 : (-0.02 - s * 0.02);
        }
        if (rig.jaw) {
            rig.jaw.rotation.z = isRetreat
                ? (-0.16 - Math.abs(Math.sin(time * 5.0)) * 0.18)
                : (-0.06 - Math.abs(Math.sin(time * 3.4)) * 0.14);
        }

        // Foulée diagonale asymétrique (FL+RR opposés à FR+RL) avec dégagement net entre pattes avant/arrière
        if (rig.legs && rig.legs.length >= 4) {
            const ampF = isRetreat ? 0.32 : 0.38;
            const ampR = isRetreat ? 0.34 : 0.42;
            const strideA = s + 0.10 * Math.sin(phase * 2.0);
            const strideB = -s - 0.10 * Math.sin(phase * 2.0);
            rig.legs[0].rotation.z = 0.04 + strideA * ampF;
            rig.legs[3].rotation.z = -0.04 + strideA * ampR;
            rig.legs[1].rotation.z = 0.04 + strideB * ampF;
            rig.legs[2].rotation.z = -0.04 + strideB * ampR;
        }

        // Balancier latéral sinusoïdal de la queue cuirassée en opposition de phase
        if (rig.tailSegments) {
            rig.tailSegments.forEach((seg, i) => {
                if (!seg) return;
                seg.rotation.y = -Math.sin(phase - i * 0.65) * (0.16 + i * 0.068);
                seg.rotation.z = (isRetreat ? 0.06 : 0.02) + Math.cos(phase - i * 0.5) * 0.025;
            });
        }
    },

    animateDash(ctx) {
        const { rig, lunge, isBackDash, baseHipsY, time } = ctx;

        if (isBackDash) {
            // Repli bondissant facultativement bipède : se cabre sur les piliers postérieurs!
            const rearPitch = 0.36 * lunge;
            rig.hips.position.y = baseHipsY + lunge * 0.28;
            rig.hips.position.x = -lunge * 0.54;
            rig.hips.rotation.z = rearPitch;
            rig.torso.rotation.z = 0.14 * lunge;

            if (rig.neck) rig.neck.rotation.z = 0.12 * lunge;
            if (rig.headGroup) rig.headGroup.rotation.z = -0.28 * lunge;
            if (rig.jaw) rig.jaw.rotation.z = -0.42 * lunge;

            if (rig.legs && rig.legs.length >= 4) {
                // Pattes avant repliées griffes vers l'avant-bas sous le poitrail levé
                rig.legs[0].rotation.z = -0.24 * lunge;
                rig.legs[1].rotation.z = -0.18 * lunge;
                // Pattes arrière en impulsion & contre-rotation d'appui
                rig.legs[2].rotation.z = -rearPitch - 0.28 + lunge * 0.44;
                rig.legs[3].rotation.z = -rearPitch + 0.24 - lunge * 0.36;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (!seg) return;
                    // Contre-angle négatif maintenant la queue au-dessus du sol en balancier!
                    seg.rotation.z = -(i === 0 ? 0.34 : 0.08) * lunge;
                    seg.rotation.y = Math.sin(time * 22 - i * 0.5) * 0.18;
                });
            }
            return;
        }

        // Dash Avant : ruée rasante en torpille d'embuscade toutes dents dehors!
        rig.hips.position.y = baseHipsY * 0.68;
        rig.hips.position.x = lunge * 0.64;
        rig.hips.rotation.z = -0.20 * lunge;
        rig.torso.rotation.z = -0.18 * lunge;

        if (rig.neck) rig.neck.rotation.z = -0.08 * lunge;
        if (rig.headGroup) rig.headGroup.rotation.z = 0.34 * lunge;
        if (rig.jaw) rig.jaw.rotation.z = -0.58 * lunge;

        if (rig.legs && rig.legs.length >= 4) {
            const drive = Math.sin(time * 28);
            rig.legs[0].rotation.z = 0.52 + drive * 0.48;
            rig.legs[1].rotation.z = 0.52 - drive * 0.48;
            rig.legs[2].rotation.z = -0.68 - drive * 0.44;
            rig.legs[3].rotation.z = -0.68 + drive * 0.44;
        }
        if (rig.tailSegments) {
            rig.tailSegments.forEach((seg, i) => {
                if (!seg) return;
                seg.rotation.z = -0.12 - i * 0.02;
                seg.rotation.y = Math.sin(time * 24 - i * 0.55) * 0.16;
            });
        }
    }
});
