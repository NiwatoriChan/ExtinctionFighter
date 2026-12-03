/* ============================================================================
 * ANIMATIONS PARASAUROLOPHUS : SAUT (JUMPING & AIRBORNE)
 * ============================================================================ */

registerFighterAnimation('parasaurolophus', {
    animateJump(ctx) {
        const { fighter, rig, baseHipsY } = ctx;
        const isRising = fighter.vy > 0;
        rig.hips.position.y = baseHipsY + 0.18;
        rig.torso.rotation.z = isRising ? 0.22 : -0.06;
        rig.neck.rotation.z = isRising ? 0.18 : 0.04;
        rig.headGroup.rotation.z = isRising ? 0.16 : -0.04;
        if (rig.arms && rig.arms.length >= 2) {
            rig.arms[0].rotation.z = isRising ? 0.42 : -0.22;
            rig.arms[1].rotation.z = isRising ? 0.42 : -0.22;
        }
        if (rig.legs) {
            if (rig.legs[0]) rig.legs[0].rotation.z = isRising ? 0.48 : 0.16;
            if (rig.legs[1]) rig.legs[1].rotation.z = isRising ? -0.38 : -0.16;
        }
    }
});
