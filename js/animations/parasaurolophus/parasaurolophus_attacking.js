/* ============================================================================
 * ANIMATIONS PARASAUROLOPHUS : ATTAQUES, COMBOS & COUPS SPÉCIAUX
 * ============================================================================ */

registerFighterAnimation('parasaurolophus', {
    hasCustomDirectionals: true,

    animateAttack(ctx) {
        const { rig, act, prog, swing, baseHipsY } = ctx;
        if (act === 'light') {
            rig.arms[0].rotation.z = swing * 1.15;
            rig.headGroup.rotation.z = -swing * 0.28;
        } else if (act === 'light2') {
            rig.arms[1].rotation.z = swing * 1.15;
            rig.headGroup.rotation.z = swing * 0.28;
        } else if (act === 'fwd_light') {
            rig.hips.position.x = swing * 0.75;
            rig.neck.rotation.z = -swing * 0.52;
            rig.headGroup.rotation.z = -swing * 0.36;
        } else if (act === 'low_light' || act === 'low_heavy') {
            rig.hips.position.y = baseHipsY - swing * 0.28;
            rig.torso.rotation.z = -swing * 0.18;
            rig.tailSegments.forEach(s => { s.rotation.y = -swing * 0.85; });
        } else if (act === 'anti_air' || act === 'up_light') {
            rig.neck.rotation.z = swing * 0.62;
            rig.headGroup.rotation.z = swing * 0.45;
            rig.jaw.rotation.z = -swing * 0.48;
            if (rig.specialParts.sonicCrest) {
                rig.specialParts.sonicCrest.scale.setScalar(1 + swing * 0.16);
            }
        } else if (act === 'back_light') {
            rig.hips.position.x = -swing * 0.70;
            rig.headGroup.rotation.z = swing * 0.38;
            rig.tailSegments.forEach(s => { s.rotation.y = swing * 0.55; });
        } else if (act === 'air_light' || act === 'air_heavy') {
            rig.hips.rotation.z = -swing * 0.40;
            rig.legs[0].rotation.z = swing * 0.90;
        } else if (act === 'fwd_heavy') {
            rig.hips.position.x = swing * 1.10;
            rig.neck.rotation.z = -swing * 0.48;
            rig.arms[0].rotation.z = swing * 1.15;
            rig.arms[1].rotation.z = swing * 1.15;
        } else if (act === 'throw') {
            rig.arms[0].rotation.z = 0.80;
            rig.arms[1].rotation.z = 0.80;
            rig.headGroup.rotation.z = -0.52;
            rig.jaw.rotation.z = -0.40;
        } else if (act === 'throw_whiff') {
            rig.hips.position.x = swing * 0.35;
            rig.arms[0].rotation.z = 0.50;
        } else if (act === 'heavy') {
            rig.hips.position.y = baseHipsY + swing * 1.25;
            rig.hips.rotation.z = prog * Math.PI * 2;
            rig.legs[0].rotation.z = 0.85;
            rig.legs[1].rotation.z = -0.85;
        } else if (act === 'special2') {
            // Résonance de la Crête : cabrage sonique & projection d'onde acoustique
            rig.hips.position.y = baseHipsY + swing * 0.14;
            rig.torso.rotation.z = swing * 0.18;
            rig.neck.rotation.z = swing * 0.24;
            rig.headGroup.rotation.z = swing * 0.22;
            rig.jaw.rotation.z = -swing * 0.62;
            if (rig.arms && rig.arms.length >= 2) {
                rig.arms[0].rotation.z = swing * 0.55;
                rig.arms[1].rotation.z = swing * 0.55;
            }
            if (rig.specialParts.sonicCrest) {
                rig.specialParts.sonicCrest.scale.setScalar(1 + swing * 0.16);
            }
        } else if (act === 'special') {
            // Ruade du Troupeau : charge puissante en coup de bélier & ruade
            rig.hips.position.x = swing * 0.85;
            rig.torso.rotation.z = -swing * 0.24;
            rig.neck.rotation.z = -swing * 0.34;
            rig.headGroup.rotation.z = swing * 0.22;
            if (rig.arms && rig.arms.length >= 2) {
                rig.arms[0].rotation.z = swing * 0.95;
                rig.arms[1].rotation.z = swing * 0.95;
            }
        }
    }
});
