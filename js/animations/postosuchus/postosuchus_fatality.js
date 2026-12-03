// ============================================================================
// js/animations/postosuchus/postosuchus_fatality.js — Postosuchus Primal Super & Fatality
// Synchronisé avec js/core/super-attack.js ("Roulade du Trias" — 3 beats) :
//   Beat 1 (0.00 -> 0.34) : 🐊 MORSURE EN ÉTAU — Fente prédatrice & verrouillage maxillaire
//   Beat 2 (0.34 -> 0.66) : 🌀 TORSION VERTÉBRALE — Secousse cervicale haute-tension
//   Beat 3 (0.66 -> 1.00) : 💥 ROULADE DU TRIAS — Tonneau de la Mort intégral & projection
// + Fatality 3D : Verrouillage -> Vrille déchiqueteuse intégrale -> Rugissement bipède victorieux
// ============================================================================

registerFighterAnimation('postosuchus', {
    animateSuper(ctx) {
        const { rig, prog, baseHipsY } = ctx;
        const has4Legs = Boolean(rig.legs && rig.legs.length >= 4);

        if (prog < 0.34) {
            // BEAT 1 : Morsure en Étau — approche explosive & claquement broyeur
            const p = prog / 0.34;
            const lunge = Math.sin(p * Math.PI * 0.5);
            rig.hips.position.x = lunge * 0.96;
            rig.hips.position.y = baseHipsY - 0.14 * lunge;
            rig.hips.rotation.z = -0.14 * lunge;
            rig.torso.rotation.z = -0.16 * lunge;
            if (rig.neck) rig.neck.rotation.z = -0.14 * lunge;
            if (rig.headGroup) rig.headGroup.rotation.z = 0.10 * lunge;
            if (rig.jaw) {
                rig.jaw.rotation.z = p < 0.65 ? (-1.12 * (p / 0.65)) : (-0.12);
            }
            if (has4Legs) {
                rig.legs[0].rotation.z = 0.58 * lunge;
                rig.legs[1].rotation.z = 0.44 * lunge;
                rig.legs[2].rotation.z = -0.56 * lunge;
                rig.legs[3].rotation.z = -0.44 * lunge;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) seg.rotation.y = Math.sin(p * Math.PI * 2 - i * 0.5) * 0.18;
                });
            }
        } else if (prog < 0.66) {
            // BEAT 2 : Torsion Vertébrale — redressement & déchirure latérale furieuse
            const p = (prog - 0.34) / 0.32;
            const thrash = Math.sin(p * Math.PI * 6.0);
            const rearPitch = 0.28 * Math.sin(p * Math.PI * 0.85);
            rig.hips.position.x = 0.88;
            rig.hips.position.y = baseHipsY + 0.18 + Math.abs(thrash) * 0.10;
            rig.hips.rotation.z = rearPitch;
            rig.torso.rotation.set(thrash * 0.24, thrash * 0.48, 0.10);
            if (rig.neck) rig.neck.rotation.set(thrash * 0.18, thrash * 0.44, 0.12);
            if (rig.headGroup) rig.headGroup.rotation.set(thrash * 0.38, thrash * 0.58, 0.08);
            if (rig.jaw) rig.jaw.rotation.z = -0.12; // Verrouillé!
            if (has4Legs) {
                rig.legs[0].rotation.z = 0.54 + thrash * 0.22;
                rig.legs[1].rotation.z = 0.54 - thrash * 0.22;
                rig.legs[2].rotation.z = -rearPitch - 0.18;
                rig.legs[3].rotation.z = -rearPitch + 0.18;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) seg.rotation.y = -thrash * (0.30 + i * 0.11);
                });
            }
        } else if (prog < 0.90) {
            // BEAT 3A : Roulade du Trias — Tonneau de la Mort intégral à haute vélocité!
            const rp = (prog - 0.66) / 0.24;
            const arc = Math.sin(rp * Math.PI);
            rig.hips.position.x = 0.88 + arc * 0.36;
            rig.hips.position.y = baseHipsY + 0.34 + arc * 0.46;
            // Vrille complète sur Bone_Hips : tout le corps + membres plaqués + queue blindée!
            rig.hips.rotation.x = rp * Math.PI * 6.0;
            rig.hips.rotation.z = 0.06;
            if (rig.jaw) rig.jaw.rotation.z = -0.22;
            if (has4Legs) {
                rig.legs[0].rotation.set(0.45, 0, -0.78);
                rig.legs[1].rotation.set(-0.45, 0, -0.78);
                rig.legs[2].rotation.set(0.48, 0, -0.86);
                rig.legs[3].rotation.set(-0.48, 0, -0.86);
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) {
                        seg.rotation.y = Math.sin(rp * Math.PI * 6 - i * 0.55) * (0.24 + i * 0.08);
                        seg.rotation.z = -0.10;
                    }
                });
            }
        } else {
            // BEAT 3B : Relâchement & rugissement bipède victorieux projetant la proie!
            const ep = (prog - 0.90) / 0.10;
            const rearPitch = 0.48 * Math.sin(ep * Math.PI * 0.5);
            rig.hips.position.x = 0.88 * (1 - ep * 0.35);
            rig.hips.position.y = baseHipsY + 0.28 * ep;
            rig.hips.rotation.z = rearPitch;
            rig.torso.rotation.z = 0.16 * ep;
            if (rig.neck) rig.neck.rotation.z = 0.26 * ep;
            if (rig.headGroup) rig.headGroup.rotation.z = 0.36 * ep;
            if (rig.jaw) rig.jaw.rotation.z = -1.04 * ep;
            if (has4Legs) {
                rig.legs[0].rotation.set(-0.18 * ep, 0, -0.22 * ep);
                rig.legs[1].rotation.set(0.18 * ep, 0, -0.14 * ep);
                rig.legs[2].rotation.z = -rearPitch;
                rig.legs[3].rotation.z = -rearPitch;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) seg.rotation.z = -(i === 0 ? 0.44 : 0.10) * ep;
                });
            }
        }
    },

    animateFatality(ctx) {
        const { rig, prog, baseHipsY } = ctx;
        const has4Legs = Boolean(rig.legs && rig.legs.length >= 4);

        if (prog < 0.24) {
            // Acte 1 : Cabrage menaçant puis morsure verrouillée sur la nuque
            const p = prog / 0.24;
            const rearPitch = p < 0.55 ? (0.42 * (p / 0.55)) : (0.42 * (1 - (p - 0.55) / 0.45) - 0.14);
            rig.hips.position.y = baseHipsY + (p < 0.55 ? 0.26 * (p / 0.55) : 0.10);
            rig.hips.position.x = p * 0.82;
            rig.hips.rotation.z = rearPitch;
            if (rig.neck) rig.neck.rotation.z = p < 0.55 ? 0.20 : -0.14;
            if (rig.headGroup) rig.headGroup.rotation.z = p < 0.55 ? 0.24 : -0.10;
            if (rig.jaw) rig.jaw.rotation.z = p < 0.72 ? (-1.08 * Math.min(1, p / 0.55)) : -0.14;
            if (has4Legs) {
                rig.legs[0].rotation.z = 0.68 * (p < 0.55 ? p / 0.55 : 0.6);
                rig.legs[1].rotation.z = 0.56 * (p < 0.55 ? p / 0.55 : 0.6);
                rig.legs[2].rotation.z = -rearPitch;
                rig.legs[3].rotation.z = -rearPitch;
            }
        } else if (prog < 0.78) {
            // Acte 2 : Tonneau de la Mort intégral à haute vitesse sur Bone_Hips!
            const rp = (prog - 0.24) / 0.54;
            rig.hips.position.x = 0.82;
            rig.hips.position.y = baseHipsY + 0.48 + Math.sin(rp * Math.PI * 6) * 0.08;
            rig.hips.rotation.x = rp * Math.PI * 14.0;
            if (rig.jaw) rig.jaw.rotation.z = -0.16;
            if (has4Legs) {
                rig.legs[0].rotation.set(0.45, 0, -0.80);
                rig.legs[1].rotation.set(-0.45, 0, -0.80);
                rig.legs[2].rotation.set(0.48, 0, -0.88);
                rig.legs[3].rotation.set(-0.48, 0, -0.88);
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) {
                        seg.rotation.y = Math.sin(rp * Math.PI * 12 - i * 0.5) * (0.24 + i * 0.08);
                        seg.rotation.z = -0.08;
                    }
                });
            }
        } else {
            // Acte 3 : Atterrissage & rugissement bipède de l'Ombre du Trias!
            const vp = (prog - 0.78) / 0.22;
            const roar = Math.sin(Math.min(1.0, vp * 1.35) * Math.PI * 0.5);
            const vib = Math.sin(prog * 72.0) * 0.045 * roar;
            const rearPitch = 0.50 * roar;
            rig.hips.position.x = 0.82 * (1 - vp * 0.40);
            rig.hips.position.y = baseHipsY + 0.34 * roar;
            rig.hips.rotation.z = rearPitch;
            rig.torso.rotation.set(0, vib * 1.4, 0.16 * roar + vib);
            if (rig.neck) rig.neck.rotation.set(0, vib * 1.6, 0.28 * roar);
            if (rig.headGroup) rig.headGroup.rotation.set(0, vib * 2.0, 0.34 * roar + vib);
            if (rig.jaw) rig.jaw.rotation.z = -1.04 * roar - Math.abs(vib) * 1.8;
            if (has4Legs) {
                rig.legs[0].rotation.set(-0.18 * roar, 0, -0.22 * roar);
                rig.legs[1].rotation.set(0.18 * roar, 0, -0.14 * roar);
                rig.legs[2].rotation.z = -rearPitch;
                rig.legs[3].rotation.z = -rearPitch;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) {
                        seg.rotation.z = -(i === 0 ? 0.46 : 0.10) * roar;
                        seg.rotation.y = Math.sin(prog * 22 - i * 0.5) * 0.18 * roar;
                    }
                });
            }
        }
    },

    executeFatality(winner, loser) {
        setTimeout(() => {
            if (matchState !== 'fatality_anim') return;
            sfx.playBoneCrack();
            spawnFloatingPopup(loser.x, 'MÂCHOIRE VERROUILLÉE !', '#fef08a');
            spawn3DBloodAndBones(loser.x, 2.0, 30, true);
        }, 720);
        const rollInterval = setInterval(() => {
            if (matchState !== 'fatality_anim') { clearInterval(rollInterval); return; }
            sfx.playHit(true);
            loser.rig.hips.rotation.x += 1.4;
            spawn3DBloodAndBones(loser.x, 2.1, 20, true);
        }, 280);
        setTimeout(() => {
            clearInterval(rollInterval);
            if (matchState !== 'fatality_anim') return;
            sfx.playBoneCrack();
            sfx.playRoar(58, 0.90);
            loser.decapitated = true;
            loser.isDead = true;
            loser.hp = 0;
            spawn3DBloodAndBones(loser.x, 2.2, 85, true);
            screenShake = 1.05;
            showAnnouncer('FATALITY !', 'TONNEAU DE LA MORT DU POSTOSUCHUS');
        }, 2150);
    }
});
