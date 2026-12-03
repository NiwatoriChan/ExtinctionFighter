// ============================================================================
// js/animations/postosuchus/postosuchus_jumping.js — Postosuchus Jump & Pounce Arc
// Impulsion puissante des piliers postérieurs, extension aérienne prédatrice à l'apex,
// puis piqué préparatoire à l'atterrissage avec queue stabilisatrice.
// ============================================================================

registerFighterAnimation('postosuchus', {
    animateJump(ctx) {
        const { fighter, rig, baseHipsY, time } = ctx;
        const vy = (fighter && fighter.vy) || 0;
        const isRising = vy > 1.0;
        const isFalling = vy < -1.0;

        if (isRising) {
            const riseNorm = Math.min(1.0, vy / 13.0);
            rig.hips.position.y = baseHipsY + 0.18 + riseNorm * 0.12;
            rig.hips.rotation.z = 0.22 + riseNorm * 0.24;
            rig.torso.rotation.z = 0.12 * riseNorm;

            if (rig.neck) rig.neck.rotation.z = 0.16 * riseNorm;
            if (rig.headGroup) rig.headGroup.rotation.z = 0.14 * riseNorm;
            if (rig.jaw) rig.jaw.rotation.z = -0.26 - riseNorm * 0.24;

            if (rig.legs && rig.legs.length >= 4) {
                // Pattes avant repliées griffes vers le bas, pattes arrière détendues par l'impulsion
                rig.legs[0].rotation.set(-0.18, 0, -0.22 - riseNorm * 0.14);
                rig.legs[1].rotation.set(0.18, 0, -0.14 - riseNorm * 0.12);
                rig.legs[2].rotation.z = -0.48 - riseNorm * 0.20;
                rig.legs[3].rotation.z = -0.38 - riseNorm * 0.18;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (!seg) return;
                    seg.rotation.z = -(i === 0 ? 0.24 : 0.04) * riseNorm;
                    seg.rotation.y = Math.sin(time * 9 - i * 0.6) * 0.10;
                });
            }
        } else if (isFalling) {
            const fallNorm = Math.min(1.0, Math.abs(vy) / 14.0);
            rig.hips.position.y = baseHipsY + 0.08;
            rig.hips.rotation.z = -0.14 - fallNorm * 0.14;
            rig.torso.rotation.z = -0.06 * fallNorm;

            if (rig.neck) rig.neck.rotation.z = 0.12 * fallNorm;
            if (rig.headGroup) rig.headGroup.rotation.z = 0.18 * fallNorm;
            if (rig.jaw) rig.jaw.rotation.z = -0.18 - fallNorm * 0.18;

            if (rig.legs && rig.legs.length >= 4) {
                // Membres antérieurs tendus vers le sol pour amortir / plaquer la proie
                rig.legs[0].rotation.z = 0.46 + fallNorm * 0.24;
                rig.legs[1].rotation.z = 0.36 + fallNorm * 0.22;
                rig.legs[2].rotation.z = -0.18 + fallNorm * 0.18;
                rig.legs[3].rotation.z = -0.28 + fallNorm * 0.16;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (!seg) return;
                    seg.rotation.z = -(0.12 + i * 0.04) * fallNorm;
                    seg.rotation.y = Math.sin(time * 11 - i * 0.55) * 0.14;
                });
            }
        } else {
            // Apex aérien horizontal : silhouette féline-archosaurienne tendue
            rig.hips.position.y = baseHipsY + 0.16;
            rig.hips.rotation.z = 0.05;
            rig.torso.rotation.z = 0.04;
            if (rig.neck) rig.neck.rotation.z = 0.08;
            if (rig.headGroup) rig.headGroup.rotation.z = 0.06;
            if (rig.jaw) rig.jaw.rotation.z = -0.22;

            if (rig.legs && rig.legs.length >= 4) {
                rig.legs[0].rotation.z = 0.52;
                rig.legs[1].rotation.z = 0.44;
                rig.legs[2].rotation.z = -0.36;
                rig.legs[3].rotation.z = -0.44;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (!seg) return;
                    seg.rotation.z = -0.04;
                    seg.rotation.y = Math.sin(time * 8 - i * 0.5) * 0.16;
                });
            }
        }
    }
});
