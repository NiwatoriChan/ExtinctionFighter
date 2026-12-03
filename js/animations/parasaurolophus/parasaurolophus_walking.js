/* ============================================================================
 * ANIMATIONS PARASAUROLOPHUS : MARCHE (WALK), COURSE (SPRINT) & RUÉE (DASH)
 * ============================================================================ */

registerFighterAnimation('parasaurolophus', {
    animateWalk(ctx) {
        const { fighter, rig, baseHipsY, time, isMovingBackward } = ctx;
        const freq = 13.5;
        const stride = Math.sin(time * freq);
        rig.hips.position.y = baseHipsY + Math.abs(stride) * 0.22;
        rig.torso.rotation.z = -0.06 + Math.abs(stride) * 0.04;
        rig.neck.rotation.z = stride * 0.09;
        rig.headGroup.rotation.z = -stride * 0.05;
        if (rig.arms && rig.arms.length >= 2) {
            rig.arms[0].rotation.z = -stride * 0.32;
            rig.arms[1].rotation.z = stride * 0.32;
        }
        if (rig.legs) {
            if (rig.legs[0]) rig.legs[0].rotation.z = stride * 0.62;
            if (rig.legs[1]) rig.legs[1].rotation.z = -stride * 0.62;
        }
        rig.tailSegments.forEach((seg, i) => {
            seg.rotation.y = Math.sin(time * 5.2 - i * 0.5) * 0.16;
        });

        if (fighter && (fighter.isSprinting || fighter.sprintDuration > 0.25)) {
            const sprintBoost = Math.min(1.0, fighter.sprintDuration * 1.8);
            rig.torso.rotation.z -= 0.18 * sprintBoost;
            rig.neck.rotation.z -= 0.14 * sprintBoost;
            rig.headGroup.rotation.z += 0.16 * sprintBoost;
        } else if (isMovingBackward) {
            rig.torso.rotation.z += 0.08;
            rig.neck.rotation.z += 0.05;
        }
    },

    animateDash(ctx) {
        const { rig, lunge, isBackDash, baseHipsY, time } = ctx;
        if (isBackDash) {
            rig.hips.position.y = baseHipsY * (0.86 + lunge * 0.20);
            rig.hips.position.x = -lunge * 0.35;
            rig.torso.rotation.z = 0.24;
            rig.neck.rotation.z = 0.16;
            rig.headGroup.rotation.z = -0.10;
            rig.jaw.rotation.z = 0;
            if (rig.arms && rig.arms.length >= 2) {
                rig.arms[0].rotation.z = 0.45;
                rig.arms[1].rotation.z = 0.45;
                rig.arms[0].rotation.y = 0.20;
                rig.arms[1].rotation.y = -0.20;
            }
            if (rig.legs) {
                if (rig.legs[0]) rig.legs[0].rotation.z = -0.45 + lunge * 0.65;
                if (rig.legs[1]) rig.legs[1].rotation.z = 0.35 - lunge * 0.55;
            }
            rig.tailSegments.forEach((s, i) => {
                s.rotation.z = -0.18;
                s.rotation.y = Math.sin(time * 24 - i * 0.5) * 0.18;
            });
            return;
        }

        rig.hips.position.y = baseHipsY * 0.76;
        rig.hips.position.x = lunge * 0.48;
        rig.torso.rotation.z = -0.42;
        rig.neck.rotation.z = -0.24;
        rig.headGroup.rotation.z = -0.12;
        rig.jaw.rotation.z = -0.32;
        if (rig.arms && rig.arms.length >= 2) {
            rig.arms[0].rotation.z = -1.05;
            rig.arms[1].rotation.z = -1.05;
            rig.arms[0].rotation.y = 0.24;
            rig.arms[1].rotation.y = -0.24;
        }
        if (rig.legs) {
            if (rig.legs[0]) rig.legs[0].rotation.z = 0.95 * Math.sin(time * 26);
            if (rig.legs[1]) rig.legs[1].rotation.z = -0.95 * Math.sin(time * 26);
        }
        rig.tailSegments.forEach((s, i) => {
            s.rotation.z = 0.16;
            s.rotation.y = Math.sin(time * 22 - i * 0.5) * 0.20;
        });
    }
});
