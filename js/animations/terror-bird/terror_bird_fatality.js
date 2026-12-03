/* ============================================================================
 * ANIMATIONS OISEAU DE TERREUR (Phorusrhacos longissimus) :
 * PRIMAL SUPER CINÉMATIQUE & FATALITÉ 3D (TRÉPANATION SAUVAGE)
 * - Beat 1 (0.00..0.34) : Rush Supersonique & plaquage double-serre de casoar
 * - Beat 2 (0.34..0.68) : Rafale verticale fulgurante du Bec Hache (3 frappes FEA)
 * - Beat 3 (0.68..1.00) : Bond céleste, Trépanation guillotine & Cri de victoire rapace
 * ============================================================================ */

registerFighterAnimation('terabird', {
    animateSuper(ctx) {
        const { rig, prog, baseHipsY, time } = ctx;
        const neckSegs = (rig.specialParts && rig.specialParts.neckSegments) || null;

        const setWings = (spread, lift = 0.20, sweep = 0.0) => {
            if (!rig.arms || rig.arms.length < 2) return;
            const sp = Math.max(0.05, spread);
            rig.arms[0].rotation.set(sp * 0.96, -sp * 0.54 - sweep, -lift);
            rig.arms[1].rotation.set(-sp * 0.96, sp * 0.54 + sweep, -lift);
        };
        const setNeckS = (lowerZ, seg0Z, seg1Z, headZ, yaw = 0.0) => {
            rig.neck.rotation.set(0, yaw * 0.35, lowerZ);
            if (neckSegs && neckSegs.length >= 2) {
                neckSegs[0].rotation.set(0, yaw * 0.25, seg0Z);
                neckSegs[1].rotation.set(0, yaw * 0.20, seg1Z);
            }
            rig.headGroup.rotation.set(0, yaw * 0.20, headZ);
        };
        const setTail = (pitchZ, yawY = 0.0) => {
            if (!rig.tailSegments || rig.tailSegments.length < 1) return;
            rig.tailSegments[0].rotation.set(0, yawY * 0.6, pitchZ);
            if (rig.tailSegments[1]) rig.tailSegments[1].rotation.set(0, yawY, pitchZ * 0.9);
        };

        if (prog < 0.34) {
            // BEAT 1 : RUSH SUPERSONIQUE — Bond prédateur & double coup de serre plaquant la proie
            const p = prog / 0.34;
            const arc = Math.sin(p * Math.PI);
            rig.hips.position.x = 0.30 + p * 0.68;
            rig.hips.position.y = baseHipsY + arc * 1.15;
            rig.torso.rotation.z = -0.30 + arc * 0.62;
            setNeckS(0.28 * arc - 0.18, -0.18 * arc, 0.14 * arc, -0.18);
            rig.jaw.rotation.z = -0.78 * arc - 0.18;
            setWings(0.95, 0.48 * arc + 0.18, 0.24);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = 1.28 * arc;
                rig.legs[1].rotation.z = 1.02 * arc;
            }
            setTail(0.28 * arc, Math.sin(time * 24) * 0.16);

        } else if (prog < 0.68) {
            // BEAT 2 : FRAPPE DU BEC HACHE — Triple pilonnage vertical ultrarapide du bec crochu (~68°) !
            const p = (prog - 0.34) / 0.34;
            const chopWave = Math.sin(p * Math.PI * 6.0); // 3 cycles complets levée->frappe
            const downStrike = Math.max(0, -chopWave);
            const cockUp = Math.max(0, chopWave);

            rig.hips.position.x = 0.78 + downStrike * 0.24;
            rig.hips.position.y = baseHipsY - 0.18 - downStrike * 0.26 + cockUp * 0.16;
            rig.torso.rotation.z = cockUp * 0.24 - downStrike * 0.38;
            setNeckS(
                cockUp * 0.44 - downStrike * 0.44,
                -cockUp * 0.22 - downStrike * 0.16,
                cockUp * 0.20 - downStrike * 0.08,
                cockUp * 0.18 - downStrike * 0.16
            );
            rig.jaw.rotation.z = -(cockUp * 0.85 + downStrike * 0.26);
            setWings(0.86 + cockUp * 0.14, 0.24 + downStrike * 0.36, downStrike * 0.16);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = 0.54 + downStrike * 0.22;
                rig.legs[1].rotation.z = -0.52;
            }
            setTail(0.16 * downStrike + 0.14 * cockUp, Math.sin(time * 30) * 0.18);

        } else {
            // BEAT 3 : TRÉPANATION SAUVAGE — Bond céleste -> Guillotine finale (~76°) -> Cri royal !
            const p = (prog - 0.68) / 0.32;
            if (p < 0.62) {
                const sub = p / 0.62;
                const vault = Math.sin(sub * Math.PI);
                const drop = Math.pow(Math.max(0, (sub - 0.32) / 0.68), 1.4);
                rig.hips.position.x = 0.52 + drop * 0.58;
                rig.hips.position.y = baseHipsY + vault * 1.85 - drop * 0.42;
                rig.torso.rotation.z = 0.34 * (1 - drop) - drop * 0.46;
                setNeckS(0.42 * (1 - drop) - drop * 0.46, -drop * 0.18, -drop * 0.08, -drop * 0.16);
                rig.jaw.rotation.z = sub < 0.62 ? -1.05 * vault : -0.15;
                setWings(1.0, 0.68 * vault + 0.16, 0.30 * drop);
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = 0.75 * vault;
                    rig.legs[1].rotation.z = -0.55 * vault;
                }
                setTail(0.22 * drop + 0.26 * (1 - drop));
            } else {
                // Cri de victoire triomphant : poitrail bombé, cou en S cabré au ciel, ailes déployées !
                const v = (p - 0.62) / 0.38;
                const roar = Math.sin(v * Math.PI * 0.5);
                const vib = Math.sin(time * 38) * 0.06;
                rig.hips.position.x = 0.45 * (1 - roar * 0.5);
                rig.hips.position.y = baseHipsY + roar * 0.24;
                rig.torso.rotation.z = roar * 0.42;
                setNeckS(roar * 0.42 + vib, roar * 0.22, roar * 0.16, roar * 0.36 + vib * 1.4);
                rig.jaw.rotation.z = -roar * 1.02 - Math.abs(vib) * 0.4;
                setWings(1.0, 0.54 * roar, -0.18 * roar);
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = 0.22;
                    rig.legs[1].rotation.z = -0.28;
                }
                setTail(0.32 * roar, Math.sin(time * 18) * 0.16);
            }
        }
    },

    animateFatality(ctx) {
        if (this.animateSuper) {
            this.animateSuper(ctx);
        }
    },

    executeFatality(winner, loser) {
        [900, 1250, 1600].forEach(delay => {
            setTimeout(() => {
                if (matchState !== 'fatality_anim') return;
                sfx.playHit(true);
                spawn3DBloodAndBones(loser.x, 2.1, 18, false);
            }, delay);
        });
        setTimeout(() => {
            if (matchState !== 'fatality_anim') return;
            sfx.playBoneCrack();
            sfx.playRoar(130, 0.7);
            loser.isDead = true;
            loser.hp = 0;
            const heart = new THREE.Mesh(
                new THREE.SphereGeometry(0.38, 10, 10),
                new THREE.MeshStandardMaterial({ color: 0xdc2626, emissive: 0x991b1b })
            );
            heart.position.set(winner.x + winner.facing * 1.3, 3.8, 0);
            fxGroup.add(heart);
            particles3D.push({ mesh: heart, vx: 0, vy: 1.2, vz: 0, life: 1.5 });

            spawn3DBloodAndBones(loser.x, 2.3, 65, true);
            screenShake = 0.85;
            showAnnouncer('FATALITY !', 'CŒUR ARRACHÉ PAR LE TERABIRD');
        }, 2100);
    }
});
