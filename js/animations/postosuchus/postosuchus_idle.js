// ============================================================================
// js/animations/postosuchus/postosuchus_idle.js — Postosuchus Idle & Ambush Crouch
// Biomécanique rauisuchienne : respiration profonde d'archosaurien cuirassé,
// balayage prédateur de la tête, grondement rythmique des mâchoires, ondulation
// caudale sinusoïdale et posture d'embuscade crocodilienne basse au sol.
// (Compatible avec animBaseId: 'postosuchus' de Dunkleosteus & Dimetrodon)
// ============================================================================

registerFighterAnimation('postosuchus', {
    animateIdle(ctx) {
        const { fighter, rig, baseHipsY, time, isWalk, act } = ctx;
        if (isWalk && this.animateWalk) {
            this.animateWalk(ctx);
            return;
        }

        const breath = Math.sin(time * 3.1);
        const scan = Math.sin(time * 1.45);
        const snarlCycle = Math.pow(0.5 + 0.5 * Math.sin(time * 2.7), 2.2);

        // Respiration thoracique lourde & posture prédatrice en éveil
        rig.hips.position.y = baseHipsY + breath * 0.045;
        rig.hips.rotation.z = breath * 0.018;
        rig.hips.rotation.x = Math.sin(time * 1.45) * 0.022;

        rig.torso.rotation.z = breath * 0.026;
        rig.torso.rotation.y = scan * 0.042;

        // Balayage prédateur du cou et du crâne (yeux rivés sur la proie)
        if (rig.neck) {
            rig.neck.rotation.z = 0.04 - breath * 0.025;
            rig.neck.rotation.y = Math.sin(time * 1.45 - 0.55) * 0.075;
        }
        if (rig.headGroup) {
            rig.headGroup.rotation.z = -0.02 + breath * 0.020;
            rig.headGroup.rotation.y = Math.sin(time * 1.45 - 0.95) * 0.090;
            rig.headGroup.rotation.x = Math.sin(time * 2.05) * 0.036;
        }

        // Grondement subtil & ouverture respiratoire des mâchoires ziphodontes
        if (rig.jaw) {
            rig.jaw.rotation.z = -0.03 - snarlCycle * 0.16;
        }

        // Ancrage athlétique des 4 membres en piliers (léger transfert d'appui)
        if (rig.legs && rig.legs.length >= 4) {
            const shift = scan * 0.04;
            rig.legs[0].rotation.z = 0.05 + shift;
            rig.legs[1].rotation.z = -0.04 - shift;
            rig.legs[2].rotation.z = -0.04 + shift * 0.8;
            rig.legs[3].rotation.z = 0.05 - shift * 0.8;
        }

        // Onde sinusoïdale crocodilienne glissant le long des 4 segments caudaux
        if (rig.tailSegments) {
            rig.tailSegments.forEach((seg, i) => {
                if (!seg) return;
                seg.rotation.y = Math.sin(time * 4.2 - i * 0.68) * (0.11 + i * 0.068);
                seg.rotation.z = Math.sin(time * 2.1 - i * 0.55) * (0.025 + i * 0.012);
            });
        }

        // Posture d'embuscade crocodilienne basse (Crouch) — pattes écartées & ancrées au sol!
        if ((fighter && fighter.isCrouching) || act === 'crouch') {
            rig.hips.position.y = baseHipsY * 0.86 + breath * 0.02;
            rig.hips.rotation.z = -0.04;
            rig.torso.rotation.z = -0.10 + breath * 0.02;
            if (rig.neck) rig.neck.rotation.z = 0.14;
            if (rig.headGroup) {
                rig.headGroup.rotation.z = 0.06;
                rig.headGroup.rotation.y = Math.sin(time * 2.2) * 0.06;
            }
            if (rig.jaw) {
                rig.jaw.rotation.z = -0.24 - Math.abs(breath) * 0.09;
            }
            if (rig.legs && rig.legs.length >= 4) {
                // Flexion + écartement crocodilien (rotation.x) gardant les 4 pattes exactement sur le sol
                rig.legs[0].rotation.set(-0.42, 0, 0.38);
                rig.legs[1].rotation.set(0.42, 0, 0.34);
                rig.legs[2].rotation.set(-0.44, 0, -0.44);
                rig.legs[3].rotation.set(0.44, 0, -0.40);
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (!seg) return;
                    seg.rotation.z = -0.04;
                    seg.rotation.y = Math.sin(time * 6.5 - i * 0.6) * (0.14 + i * 0.075);
                });
            }
        }
    }
});
