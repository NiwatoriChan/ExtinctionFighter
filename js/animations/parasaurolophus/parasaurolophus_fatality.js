/* ============================================================================
 * ANIMATIONS PARASAUROLOPHUS : SUPER ATTAQUE & FATALITÉ 3D (SYMPHONIE ULTRASONIQUE)
 * ============================================================================ */

registerFighterAnimation('parasaurolophus', {
    animateSuper(ctx) {
        const { rig, prog, baseHipsY } = ctx;
        const vib = Math.sin(prog * Math.PI * 24);
        rig.hips.position.y = baseHipsY + 0.10 + Math.abs(vib) * 0.06;
        rig.torso.rotation.z = 0.20 + vib * 0.04;
        rig.neck.rotation.z = 0.26 + vib * 0.05;
        rig.headGroup.rotation.z = 0.24 + vib * 0.06;
        rig.jaw.rotation.z = -0.68 - Math.abs(vib) * 0.14;
        if (rig.arms && rig.arms.length >= 2) {
            rig.arms[0].rotation.z = 0.62 + vib * 0.12;
            rig.arms[1].rotation.z = 0.62 - vib * 0.12;
        }
        rig.tailSegments.forEach((s, i) => {
            s.rotation.y = Math.sin(prog * 18 - i * 0.5) * 0.26;
        });
        if (rig.specialParts.sonicCrest) {
            rig.specialParts.sonicCrest.scale.setScalar(1 + 0.08 + Math.sin(prog * 56) * 0.08);
        }
    },

    animateFatality(ctx) {
        const { rig, prog, baseHipsY } = ctx;
        const vib = Math.sin(prog * 52);
        rig.hips.position.y = baseHipsY + 0.08;
        rig.torso.rotation.z = 0.18;
        rig.neck.rotation.z = 0.22 + vib * 0.06;
        rig.headGroup.rotation.z = 0.20 + vib * 0.05;
        rig.jaw.rotation.z = -0.66 - Math.abs(vib) * 0.12;
        if (rig.arms && rig.arms.length >= 2) {
            rig.arms[0].rotation.z = 0.55;
            rig.arms[1].rotation.z = 0.55;
        }
        if (rig.specialParts.sonicCrest) {
            rig.specialParts.sonicCrest.scale.setScalar(1 + 0.08 + vib * 0.08);
        }
    },

    executeFatality(winner, loser) {
        const sonicInterval = setInterval(() => {
            if (matchState !== 'fatality_anim') { clearInterval(sonicInterval); return; }
            spawn3DProjectile(winner, 'sonic');
            loser.rig.headGroup.scale.multiplyScalar(1.22);
        }, 320);

        setTimeout(() => {
            clearInterval(sonicInterval);
            if (matchState !== 'fatality_anim') return;
            sfx.playBoneCrack();
            loser.decapitated = true;
            loser.isDead = true;
            loser.hp = 0;
            spawn3DBloodAndBones(loser.x, 2.8, 75, true);
            screenShake = 0.9;
            showAnnouncer('FATALITY !', 'SYMPHONIE ULTRASONIQUE');
        }, 2150);
    }
});
