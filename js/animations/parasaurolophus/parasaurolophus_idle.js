/* ============================================================================
 * ANIMATIONS PARASAUROLOPHUS : ATTENTE (IDLE) & ACCROUPISSEMENT (CROUCH)
 * ============================================================================ */

registerFighterAnimation('parasaurolophus', {
    animateIdle(ctx) {
        if (ctx.isWalk && FIGHTER_IMPLS.parasaurolophus && FIGHTER_IMPLS.parasaurolophus.animateWalk) {
            FIGHTER_IMPLS.parasaurolophus.animateWalk(ctx);
            return;
        }
        const { rig, baseHipsY, time, act } = ctx;
        const freq = 4.6;
        const breath = Math.sin(time * freq);
        rig.hips.position.y = baseHipsY + Math.abs(breath) * 0.06;
        rig.torso.rotation.z = breath * 0.03;
        rig.neck.rotation.z = breath * 0.08;
        rig.headGroup.rotation.z = -breath * 0.05;
        if (rig.arms && rig.arms.length >= 2) {
            rig.arms[0].rotation.z = 0.08 + breath * 0.06;
            rig.arms[1].rotation.z = 0.08 - breath * 0.06;
        }
        if (rig.legs) {
            if (rig.legs[0]) rig.legs[0].rotation.z = 0;
            if (rig.legs[1]) rig.legs[1].rotation.z = 0;
        }
        rig.tailSegments.forEach((seg, i) => {
            seg.rotation.y = Math.sin(time * 4.5 - i * 0.55) * (0.14 + i * 0.04);
        });

        if (act === 'crouch') {
            rig.hips.position.y = baseHipsY * 0.66;
            rig.torso.rotation.z = -0.26;
            rig.neck.rotation.z = 0.14;
            rig.headGroup.rotation.z = 0.10;
            if (rig.arms && rig.arms.length >= 2) {
                rig.arms[0].rotation.z = -0.45;
                rig.arms[1].rotation.z = -0.45;
            }
            if (rig.legs) {
                if (rig.legs[0]) rig.legs[0].rotation.z = 0.42;
                if (rig.legs[1]) rig.legs[1].rotation.z = -0.42;
            }
        }
    }
});
