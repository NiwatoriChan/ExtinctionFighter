/* ============================================================================
 * ANIMATIONS OISEAU DE TERREUR (Phorusrhacos longissimus) :
 * SAUT CURSORIAL EXPLOSIF, SUSPENSION RAPACE & RÉCEPTION PRÉDATRICE
 * - 3 phases lisibles selon fighter.vy : Impulsion -> Sommet -> Descente
 * - Battement dynamique des ailes vestigiales et gouvernail caudal en vol
 * ============================================================================ */

registerFighterAnimation('terabird', {
    animateJump(ctx) {
        const { fighter, rig, baseHipsY, time } = ctx;
        const neckSegs = (rig.specialParts && rig.specialParts.neckSegments) || null;
        const vy = (fighter && typeof fighter.vy === 'number') ? fighter.vy : 0;

        // Facteur continu [-1 (chute rapide) .. 0 (sommet) .. +1 (impulsion montante)]
        const climb = Math.max(-1.0, Math.min(1.0, vy / 9.5));
        const flap = Math.sin(time * 16.0);

        if (climb > 0.22) {
            // PHASE 1 : Impulsion ascendante (détente des jarrets + battement d'ailes)
            rig.hips.position.y = baseHipsY + 0.22 * climb;
            rig.torso.rotation.z = 0.26 * climb;
            rig.neck.rotation.z = 0.18 * climb;
            if (neckSegs && neckSegs.length >= 2) {
                neckSegs[0].rotation.z = -0.12 * climb;
                neckSegs[1].rotation.z = -0.10 * climb;
            }
            rig.headGroup.rotation.z = -0.06 * climb;
            rig.jaw.rotation.z = -0.22 * climb;

            if (rig.arms && rig.arms.length >= 2) {
                const spread = 0.80 + flap * 0.18;
                rig.arms[0].rotation.set(spread * 0.95, -spread * 0.52, -0.38 - flap * 0.24);
                rig.arms[1].rotation.set(-spread * 0.95, spread * 0.52, -0.38 - flap * 0.24);
            }
            if (rig.legs && rig.legs.length >= 2) {
                // Genou avant replié haut, jambe d'appel tendue en arrière
                rig.legs[0].rotation.z = 0.62 * climb;
                rig.legs[1].rotation.z = -0.56 * climb;
            }
            if (rig.tailSegments && rig.tailSegments.length >= 1) {
                rig.tailSegments[0].rotation.z = 0.24 * climb;
                if (rig.tailSegments[1]) rig.tailSegments[1].rotation.z = 0.20 * climb;
            }
        } else if (climb >= -0.22) {
            // PHASE 2 : Apogée / Suspension rapace (serres armées, regard verrouillé vers le bas)
            rig.hips.position.y = baseHipsY + 0.14;
            rig.torso.rotation.z = -0.06;
            rig.neck.rotation.z = -0.14;
            if (neckSegs && neckSegs.length >= 2) {
                neckSegs[0].rotation.z = 0.12;
                neckSegs[1].rotation.z = -0.08;
            }
            rig.headGroup.rotation.z = -0.18;
            rig.jaw.rotation.z = -0.12;

            if (rig.arms && rig.arms.length >= 2) {
                const spread = 0.88 + flap * 0.10;
                rig.arms[0].rotation.set(spread * 0.95, -spread * 0.55, -0.26);
                rig.arms[1].rotation.set(-spread * 0.95, spread * 0.55, -0.26);
            }
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = 0.48;
                rig.legs[1].rotation.z = 0.18;
            }
            if (rig.tailSegments && rig.tailSegments.length >= 1) {
                rig.tailSegments[0].rotation.z = -0.10;
                if (rig.tailSegments[1]) rig.tailSegments[1].rotation.z = -0.12;
            }
        } else {
            // PHASE 3 : Descente & préparation d'atterrissage (ailes hautes, pattes vers le sol)
            const drop = -climb;
            rig.hips.position.y = baseHipsY + 0.08 * (1.0 - drop);
            rig.torso.rotation.z = -0.16 * drop;
            rig.neck.rotation.z = -0.10 * drop;
            if (neckSegs && neckSegs.length >= 2) {
                neckSegs[0].rotation.z = 0.16 * drop;
                neckSegs[1].rotation.z = 0.08 * drop;
            }
            rig.headGroup.rotation.z = -0.12 * drop;
            rig.jaw.rotation.z = -0.06;

            if (rig.arms && rig.arms.length >= 2) {
                const spread = 0.72 + drop * 0.22;
                rig.arms[0].rotation.set(spread * 0.95, -spread * 0.45, -0.52 * drop);
                rig.arms[1].rotation.set(-spread * 0.95, spread * 0.45, -0.52 * drop);
            }
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = 0.30 * drop;
                rig.legs[1].rotation.z = -0.14 * drop;
            }
            if (rig.tailSegments && rig.tailSegments.length >= 1) {
                // Queue relevée en aérofrein stabilisateur
                rig.tailSegments[0].rotation.z = -0.28 * drop;
                if (rig.tailSegments[1]) rig.tailSegments[1].rotation.z = -0.26 * drop;
            }
        }
    }
});
