/* ============================================================================
 * ANIMATIONS OISEAU DE TERREUR (Phorusrhacos longissimus) :
 * MARCHE CURSORIALE À HEAD-BOBBING, SPRINT DE CHASSE & RUÉES AÉRODYNAMIQUES
 * - Biomécanique d'autruche / sériéma : phase de maintien céphalique ("hold")
 *   suivie d'une projection saccadée ("thrust") en marche normale
 * - En sprint : aplatissement horizontal aérodynamique (suppression du bobbing
 *   comme chez les grands oiseaux coureurs), cou tendu en lance, gouvernail caudal
 * ============================================================================ */

registerFighterAnimation('terabird', {
    animateWalk(ctx) {
        const { fighter, rig, baseHipsY, time, isMovingBackward } = ctx;
        const neckSegs = (rig.specialParts && rig.specialParts.neckSegments) || null;

        const isSprinting = Boolean(fighter && (fighter.isSprinting || fighter.sprintDuration > 0.25));
        const sprintBlend = isSprinting
            ? Math.min(1.0, ((fighter && fighter.sprintDuration) || 0.45) * 1.8)
            : 0.0;

        // Cadence rapide et élastique de coureur cursorial
        const freq = isSprinting ? 18.5 : 14.2;
        const phase = time * freq;
        const stride = Math.sin(phase);
        const strideCos = Math.cos(phase);
        const bounce = Math.abs(stride);

        // Asymétrie biomécanique aviaire : phase "hold" puis "thrust" saccadé du cou en marche
        const bobPhase = phase * 2.0;
        const headBob = Math.sin(bobPhase) + 0.34 * Math.sin(bobPhase * 2.0 - 0.7);
        const bobAmp = (1.0 - sprintBlend * 0.78) * (isMovingBackward ? 0.55 : 1.0);

        // Bassin : rebond élastique + léger roulis latéral de transfert d'appui bipède
        const hipDrop = sprintBlend * 0.20;
        rig.hips.position.y = baseHipsY - hipDrop + bounce * (0.26 + sprintBlend * 0.12);
        rig.hips.rotation.x = strideCos * (0.045 + sprintBlend * 0.03);
        rig.hips.rotation.y = stride * (0.06 + sprintBlend * 0.04);

        // Torse : horizontalisé en course (note: animation.js ajoute -0.18*sprintBlend en plus)
        rig.torso.rotation.z = -0.08 - sprintBlend * 0.16 + bounce * 0.055;
        rig.torso.rotation.y = -stride * (0.08 + sprintBlend * 0.05);

        // Cou en S : head-bobbing en marche -> flèche tendue horizontale en sprint !
        rig.neck.rotation.z = -0.16 - sprintBlend * 0.22 + headBob * 0.14 * bobAmp;
        if (neckSegs && neckSegs.length >= 2) {
            // En marche : S-curve souple ; en sprint : déploiement en lance vers l'avant
            neckSegs[0].rotation.z = (0.12 - headBob * 0.10 * bobAmp) * (1.0 - sprintBlend * 0.75) - sprintBlend * 0.08;
            neckSegs[1].rotation.z = (0.08 - headBob * 0.08 * bobAmp) * (1.0 - sprintBlend * 0.60) + sprintBlend * 0.18;
        }
        // Stabilisation du crâne face à l'adversaire
        rig.headGroup.rotation.z = 0.10 - headBob * 0.08 * bobAmp + sprintBlend * 0.10;
        rig.headGroup.rotation.y = stride * 0.05;
        rig.jaw.rotation.z = -0.05 - sprintBlend * 0.18 - bounce * 0.06;

        // Ailes vestigiales : battements stabilisateurs vers l'extérieur (zéro clipping)
        if (rig.arms && rig.arms.length >= 2) {
            const spread = 0.22 + sprintBlend * 0.36 + bounce * 0.14;
            const wingPump = stride * (0.14 + sprintBlend * 0.10);
            rig.arms[0].rotation.set(spread * 0.90 + wingPump, -spread * 0.48, -0.18 - sprintBlend * 0.22);
            rig.arms[1].rotation.set(-spread * 0.90 + wingPump, spread * 0.48, -0.18 - sprintBlend * 0.22);
        }

        // Foulée cursoriale ample avec légère propulsion vers l'avant
        if (rig.legs && rig.legs.length >= 2) {
            const legAmp = isMovingBackward ? 0.56 : (0.76 + sprintBlend * 0.24);
            const fwdBias = isMovingBackward ? -0.06 : (0.08 + sprintBlend * 0.08);
            rig.legs[0].rotation.z = stride * legAmp + fwdBias;
            rig.legs[1].rotation.z = -stride * legAmp + fwdBias;
            // Léger dégagement externe de hanche biomécanique (clearance d'autruche)
            rig.legs[0].rotation.x = Math.max(0, stride) * 0.08;
            rig.legs[1].rotation.x = -Math.max(0, -stride) * 0.08;
        }

        // Gouvernail caudal aviaire : reste profilé à l'horizontale en sprint (+Z compense la bascule du torse)
        if (rig.tailSegments && rig.tailSegments.length >= 1) {
            rig.tailSegments[0].rotation.z = -0.04 + sprintBlend * 0.22 - bounce * 0.08;
            rig.tailSegments[0].rotation.y = -stride * (0.12 + sprintBlend * 0.08);
            if (rig.tailSegments[1]) {
                rig.tailSegments[1].rotation.z = -0.04 + sprintBlend * 0.14 - bounce * 0.10;
                rig.tailSegments[1].rotation.y = -stride * (0.20 + sprintBlend * 0.12);
            }
        }
    },

    animateDash(ctx) {
        const { rig, lunge, isBackDash, baseHipsY, time } = ctx;
        const neckSegs = (rig.specialParts && rig.specialParts.neckSegments) || null;

        if (isBackDash) {
            // Bond de retrait explosif d'oiseau agile avec freinage des ailes et de la queue
            rig.hips.position.y = baseHipsY * (0.86 + lunge * 0.24);
            rig.hips.position.x = -lunge * 0.42;
            rig.torso.rotation.z = 0.28 * lunge + 0.06;

            rig.neck.rotation.z = 0.20 * lunge;
            if (neckSegs && neckSegs.length >= 2) {
                neckSegs[0].rotation.z = 0.16 * lunge;
                neckSegs[1].rotation.z = -0.18 * lunge;
            }
            rig.headGroup.rotation.z = -0.22 * lunge;
            rig.jaw.rotation.z = -0.28 * lunge;

            if (rig.arms && rig.arms.length >= 2) {
                const flare = 0.72 * lunge + 0.22;
                rig.arms[0].rotation.set(flare * 0.95, -flare * 0.55, -0.35 * lunge);
                rig.arms[1].rotation.set(-flare * 0.95, flare * 0.55, -0.35 * lunge);
            }
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = -0.35 + lunge * 0.85;
                rig.legs[1].rotation.z = 0.42 - lunge * 0.82;
            }
            if (rig.tailSegments && rig.tailSegments.length >= 1) {
                // Queue rabattue vers le bas comme aérofrein
                rig.tailSegments[0].rotation.z = 0.28 * lunge;
                rig.tailSegments[0].rotation.y = Math.sin(time * 24) * 0.16;
                if (rig.tailSegments[1]) {
                    rig.tailSegments[1].rotation.z = 0.24 * lunge;
                    rig.tailSegments[1].rotation.y = Math.sin(time * 24 - 0.5) * 0.22;
                }
            }
            return;
        }

        // Ruée avant rase-mottes aérodynamique : torse horizontal, cou en javelot, ailes profilées
        rig.hips.position.y = baseHipsY * (0.74 + (1.0 - lunge) * 0.08);
        rig.hips.position.x = lunge * 0.58;
        rig.torso.rotation.z = -0.44 * lunge - 0.08;

        rig.neck.rotation.z = -0.34 * lunge;
        if (neckSegs && neckSegs.length >= 2) {
            neckSegs[0].rotation.z = -0.14 * lunge;
            neckSegs[1].rotation.z = 0.22 * lunge;
        }
        rig.headGroup.rotation.z = 0.24 * lunge;
        rig.jaw.rotation.z = -0.42 * lunge;

        if (rig.arms && rig.arms.length >= 2) {
            const flare = 0.68 * lunge + 0.20;
            rig.arms[0].rotation.set(flare * 0.92, -flare * 0.58, -0.42 * lunge);
            rig.arms[1].rotation.set(-flare * 0.92, flare * 0.58, -0.42 * lunge);
        }
        if (rig.legs && rig.legs.length >= 2) {
            const sprintBlur = Math.sin(time * 30);
            rig.legs[0].rotation.z = 1.08 * sprintBlur + 0.10;
            rig.legs[1].rotation.z = -1.08 * sprintBlur + 0.10;
        }
        if (rig.tailSegments && rig.tailSegments.length >= 1) {
            // Queue profilée à l'horizontale derrière le torse en ruée supersonique
            rig.tailSegments[0].rotation.z = 0.24 * lunge;
            rig.tailSegments[0].rotation.y = Math.sin(time * 24) * 0.18;
            if (rig.tailSegments[1]) {
                rig.tailSegments[1].rotation.z = 0.14 * lunge;
                rig.tailSegments[1].rotation.y = Math.sin(time * 24 - 0.5) * 0.24;
            }
        }
    }
});
