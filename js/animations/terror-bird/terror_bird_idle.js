/* ============================================================================
 * ANIMATIONS OISEAU DE TERREUR (Phorusrhacos longissimus) :
 * ATTENTE PRÉDATRICE (IDLE), SCAN RAPACE & AFFÛT ACCROUPI (CROUCH)
 * - Posture bipède semi-horizontale de prédateur cursorial
 * - Cou en S articulé (Bone_Neck + Special_NeckSeg0..1) avec stabilisation
 *   céphalique aviaire et micro-scans vifs d'oiseau de proie
 * - Frémissements d'ailes vestigiales (sans clipping) et balancier caudal
 * ============================================================================ */

registerFighterAnimation('terabird', {
    animateIdle(ctx) {
        if (ctx.isWalk && FIGHTER_IMPLS.terabird && FIGHTER_IMPLS.terabird.animateWalk) {
            FIGHTER_IMPLS.terabird.animateWalk(ctx);
            return;
        }
        const { fighter, rig, baseHipsY, time, act } = ctx;
        const neckSegs = (rig.specialParts && rig.specialParts.neckSegments) || null;
        const isCrouching = act === 'crouch' || Boolean(fighter && fighter.isCrouching);

        // 1. Respiration alerte de sprinteur hyperkinétique & balancement athlétique
        const breath = Math.sin(time * 4.4);
        const pulse = Math.sin(time * 8.8);

        // Micro-scan saccadé typique d'un rapace / cariama observant sa proie
        const scanCycle = (time * 0.72) % (Math.PI * 2);
        const scanPulse = Math.pow(Math.max(0, Math.sin(scanCycle)), 6) * Math.sign(Math.cos(time * 0.36));
        const headCock = Math.pow(Math.max(0, Math.sin(time * 1.15 + 1.2)), 8);

        if (isCrouching) {
            // Posture d'affût bas de sériéma / casoar prêt à bondir
            rig.hips.position.y = baseHipsY * 0.62 + breath * 0.025;
            rig.hips.position.x = 0.14;
            rig.torso.rotation.z = -0.26 + breath * 0.025;
            rig.torso.rotation.y = scanPulse * 0.08;

            // Cou en S comprimé en ressort prêt à frapper droit devant
            rig.neck.rotation.z = -0.22 - breath * 0.03;
            if (neckSegs && neckSegs.length >= 2) {
                neckSegs[0].rotation.z = 0.32 + breath * 0.04;
                neckSegs[1].rotation.z = 0.22;
            }
            rig.headGroup.rotation.z = -0.10 - breath * 0.03;
            rig.headGroup.rotation.y = scanPulse * 0.22;
            rig.headGroup.rotation.x = headCock * 0.14;
            rig.jaw.rotation.z = -0.04 - Math.max(0, breath) * 0.05;

            // Ailes vestigiales semi-écartées pour l'équilibre de détente
            if (rig.arms && rig.arms.length >= 2) {
                const spread = 0.36 + Math.abs(breath) * 0.08;
                rig.arms[0].rotation.set(spread * 0.90, -spread * 0.45, -0.14);
                rig.arms[1].rotation.set(-spread * 0.90, spread * 0.45, -0.14);
            }
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = 0.42;
                rig.legs[1].rotation.z = -0.42;
            }
            if (rig.tailSegments && rig.tailSegments.length >= 1) {
                rig.tailSegments[0].rotation.z = -0.24 - breath * 0.04;
                rig.tailSegments[0].rotation.y = Math.sin(time * 4.0) * 0.08;
                if (rig.tailSegments[1]) {
                    rig.tailSegments[1].rotation.z = -0.14;
                    rig.tailSegments[1].rotation.y = Math.sin(time * 4.0 - 0.5) * 0.12;
                }
            }
            return;
        }

        // Posture d'attente debout : garde athlétique, pattes légèrement décalées, cou en S vigilant
        rig.hips.position.y = baseHipsY - 0.02 + Math.abs(breath) * 0.055;
        rig.torso.rotation.z = -0.04 + breath * 0.035;
        rig.torso.rotation.y = Math.sin(time * 2.1) * 0.05 + scanPulse * 0.06;

        // Articulation aviaire en S : contre-rotation du haut du cou pour verrouiller le regard
        rig.neck.rotation.z = -0.05 + breath * 0.06;
        if (neckSegs && neckSegs.length >= 2) {
            neckSegs[0].rotation.z = 0.06 - breath * 0.04;
            neckSegs[1].rotation.z = -0.04 + breath * 0.03 + headCock * 0.06;
            neckSegs[1].rotation.y = scanPulse * 0.14;
        }
        rig.headGroup.rotation.z = 0.03 - breath * 0.05 - headCock * 0.08;
        rig.headGroup.rotation.y = scanPulse * 0.26 + Math.sin(time * 1.9) * 0.06;
        rig.headGroup.rotation.x = headCock * 0.18 * Math.sign(Math.sin(time * 0.55));

        // Claquement de bec prédateur discret et respiration tendue
        const beakSnap = Math.pow(Math.max(0, Math.sin(time * 1.85 + 0.4)), 14);
        rig.jaw.rotation.z = -0.02 - Math.max(0, breath) * 0.045 - beakSnap * 0.22;

        // Ailes repliées le long des flancs avec frémissement nerveux vers l'extérieur (zéro clipping)
        if (rig.arms && rig.arms.length >= 2) {
            const twitch = Math.pow(Math.max(0, Math.sin(time * 3.1 + 0.8)), 10) * 0.28;
            const spread = 0.08 + Math.max(0, pulse) * 0.06 + twitch;
            rig.arms[0].rotation.set(spread * 0.90, -spread * 0.42, -spread * 0.25);
            rig.arms[1].rotation.set(-spread * 0.90, spread * 0.42, -spread * 0.25);
        }

        // Appui cursorial athlétique légèrement asymétrique
        if (rig.legs && rig.legs.length >= 2) {
            rig.legs[0].rotation.z = 0.06 - Math.abs(breath) * 0.03;
            rig.legs[1].rotation.z = -0.08 + Math.abs(breath) * 0.03;
        }

        // Gouvernail caudal aviaire (pygostyle + éventail de rectrices) en léger contre-balancier
        if (rig.tailSegments && rig.tailSegments.length >= 1) {
            rig.tailSegments[0].rotation.z = -0.04 - breath * 0.05;
            rig.tailSegments[0].rotation.y = Math.sin(time * 3.2) * 0.07;
            if (rig.tailSegments[1]) {
                rig.tailSegments[1].rotation.z = -0.06 - breath * 0.06;
                rig.tailSegments[1].rotation.y = Math.sin(time * 3.2 - 0.5) * 0.12 + scanPulse * 0.10;
            }
        }
    }
});
