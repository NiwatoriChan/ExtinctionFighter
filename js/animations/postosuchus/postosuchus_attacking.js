// ============================================================================
// js/animations/postosuchus/postosuchus_attacking.js — Postosuchus Attack Choreography
// Chorégraphies biomécaniques triasiques complètes :
//   - Morsures en tenaille à claquement d'impact (ouverture en armement -> claquement fermé)
//   - Cabrage facultativement bipède sur les piliers postérieurs (Anti-Air / Up-Light / Croc Mortel)
//   - Tonneau de la Mort crocodilien intégral sur Bone_Hips (Heavy — zéro membres détachés!)
//   - Fouet caudal blindé au ras du sol, Chope secoueuse & Catapultage de rocher Triasique
// ============================================================================

registerFighterAnimation('postosuchus', {
    hasCustomDirectionals: true,

    animateAttack(ctx) {
        const { rig, act, prog, swing, strike, anticipate, baseHipsY, time } = ctx;
        const s = strike !== undefined ? strike : swing;
        const ant = anticipate || 0;
        const has4Legs = Boolean(rig.legs && rig.legs.length >= 4);

        // Utilitaire : courbe de morsure réaliste (ouvre grand avant l'impact -> CLAQUE fermé au snap!)
        const biteJaw = (openMax, snapProg = 0.36) => {
            if (prog < snapProg) {
                const openT = Math.sin((prog / snapProg) * Math.PI * 0.5);
                return -0.10 - openT * openMax;
            }
            const closeT = Math.min(1.0, (prog - snapProg) / 0.14);
            const recoverT = Math.max(0.0, (prog - (snapProg + 0.18)) / (1.0 - (snapProg + 0.18)));
            return -0.06 - (1.0 - closeT) * openMax * 0.65 - Math.sin(recoverT * Math.PI) * 0.14;
        };

        // Réinitialisation propre des axes secondaires pour éviter les résidus du socle universel
        rig.hips.position.y = baseHipsY;
        rig.hips.rotation.set(0, 0, 0);
        rig.torso.rotation.set(0, 0, 0);
        if (rig.neck) rig.neck.rotation.set(0, 0, 0);
        if (rig.headGroup) rig.headGroup.rotation.set(0, 0, 0);

        if (act === 'light') {
            // COUP LÉGER 1 : Claquement de tenaille rapide vers l'avant-gauche
            rig.hips.position.x = s * 0.62;
            rig.hips.position.y = baseHipsY - ant * 0.10 + swing * 0.05;
            rig.hips.rotation.z = -s * 0.10;
            rig.torso.rotation.set(s * 0.12, s * 0.24, -s * 0.12);
            if (rig.neck) rig.neck.rotation.set(0, s * 0.18, -s * 0.14);
            if (rig.headGroup) rig.headGroup.rotation.set(s * 0.18, s * 0.20, -s * 0.10);
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(0.82, 0.35);

            if (has4Legs) {
                rig.legs[0].rotation.z = 0.56 * s;
                rig.legs[1].rotation.z = -0.26 * s;
                rig.legs[2].rotation.z = -0.32 * s;
                rig.legs[3].rotation.z = 0.38 * s;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) seg.rotation.y = -s * (0.18 + i * 0.08);
                });
            }
        } else if (act === 'light2') {
            // COUP LÉGER 2 (COMBO) : Morsure croisée déchiqueteuse + coup de patte avant droit
            rig.hips.position.x = s * 0.78;
            rig.hips.position.y = baseHipsY - ant * 0.08 + swing * 0.10;
            rig.hips.rotation.z = 0.12 * swing;
            rig.torso.rotation.set(-s * 0.16, -s * 0.38, -s * 0.12);
            if (rig.neck) rig.neck.rotation.set(0, -s * 0.26, -s * 0.12);
            if (rig.headGroup) rig.headGroup.rotation.set(-s * 0.22, -s * 0.28, -s * 0.14);
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(0.92, 0.36);

            if (has4Legs) {
                rig.legs[0].rotation.z = -0.30 * s;
                rig.legs[1].rotation.z = 1.05 * swing - 0.35 * ant;
                rig.legs[2].rotation.z = 0.32 * s;
                rig.legs[3].rotation.z = -0.44 * s;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) seg.rotation.y = s * (0.24 + i * 0.09);
                });
            }
        } else if (act === 'fwd_light') {
            // AVANT LÉGER : Dard cervical triasique (fente basse fulgurante)
            rig.hips.position.x = s * 1.15;
            rig.hips.position.y = baseHipsY * (0.94 - swing * 0.10);
            rig.hips.rotation.z = -swing * 0.14;
            rig.torso.rotation.z = -s * 0.16;
            if (rig.neck) rig.neck.rotation.z = -s * 0.22;
            if (rig.headGroup) rig.headGroup.rotation.z = swing * 0.18;
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(0.90, 0.37);

            if (has4Legs) {
                rig.legs[0].rotation.z = 0.64 * s;
                rig.legs[1].rotation.z = -0.48 * s;
                rig.legs[2].rotation.z = -0.68 * s;
                rig.legs[3].rotation.z = -0.52 * s;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) {
                        seg.rotation.z = -0.10 * swing;
                        seg.rotation.y = Math.sin(prog * Math.PI * 2 - i * 0.5) * 0.18;
                    }
                });
            }
        } else if (act === 'low_light') {
            // BAS LÉGER : Morsure fauchante rase aux chevilles (4 pattes ancrées au sol!)
            rig.hips.position.y = baseHipsY * (0.84 - swing * 0.04);
            rig.hips.position.x = s * 0.62;
            rig.hips.rotation.z = -0.06;
            rig.torso.rotation.set(0, Math.sin(prog * Math.PI) * 0.36, -0.14);
            if (rig.neck) rig.neck.rotation.set(0, Math.sin(prog * Math.PI) * 0.24, -0.18);
            if (rig.headGroup) rig.headGroup.rotation.set(0, Math.sin(prog * Math.PI) * 0.22, -0.14);
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(0.78, 0.36);

            if (has4Legs) {
                rig.legs[0].rotation.set(-0.40, 0, 0.38);
                rig.legs[1].rotation.set(0.40, 0, 0.30);
                rig.legs[2].rotation.set(-0.42, 0, -0.44);
                rig.legs[3].rotation.set(0.42, 0, -0.36);
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) {
                        seg.rotation.z = -0.04;
                        seg.rotation.y = -s * (0.34 + i * 0.16);
                    }
                });
            }
        } else if (act === 'low_heavy') {
            // BAS LOURD : Coup de fouet caudal blindé ras du sol (balayage dévastateur)
            rig.hips.position.y = baseHipsY * (0.85 - swing * 0.04);
            rig.hips.position.x = s * 0.42;
            rig.hips.rotation.y = -s * 0.55;
            rig.hips.rotation.z = -0.05;
            rig.torso.rotation.set(0, -s * 0.48, -0.12);
            if (rig.neck) rig.neck.rotation.y = s * 0.36;
            if (rig.headGroup) rig.headGroup.rotation.set(0, s * 0.32, -0.18);
            if (rig.jaw) rig.jaw.rotation.z = -0.20 - swing * 0.52;

            if (has4Legs) {
                rig.legs[0].rotation.set(-0.38, 0, 0.36);
                rig.legs[1].rotation.set(0.38, 0, -0.28);
                rig.legs[2].rotation.set(-0.40, 0, -0.40);
                rig.legs[3].rotation.set(0.40, 0, 0.30);
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) {
                        seg.rotation.z = -0.02;
                        seg.rotation.y = -s * (0.58 + i * 0.24);
                    }
                });
            }
        } else if (act === 'anti_air' || act === 'up_light') {
            // ANTI-AIR / HAUT : CABRAGE FACULTATIVEMENT BIPÈDE & MORSURE CÉLESTE!
            // Bone_Hips pivote vers le ciel -> les pattes avant restent 100% solidaires du poitrail
            // pendant que les piliers postérieurs restent plantés et la queue balancière rase l'air!
            const isAntiAir = act === 'anti_air';
            const rearPitch = swing * (isAntiAir ? 0.58 : 0.46) - ant * 0.14;
            rig.hips.position.y = baseHipsY - ant * 0.20 + swing * (isAntiAir ? 0.44 : 0.30);
            rig.hips.position.x = s * 0.36;
            rig.hips.rotation.z = rearPitch;
            rig.torso.rotation.z = swing * (isAntiAir ? 0.16 : 0.12);

            if (rig.neck) rig.neck.rotation.z = swing * (isAntiAir ? 0.30 : 0.24);
            if (rig.headGroup) rig.headGroup.rotation.z = swing * (isAntiAir ? 0.32 : 0.24);
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(1.05, 0.38);

            if (has4Legs) {
                // Pattes avant griffes pointées vers l'avant-bas (menaçantes, jamais paumes en l'air!)
                rig.legs[0].rotation.set(-0.18 * swing, 0, -0.22 * swing);
                rig.legs[1].rotation.set(0.18 * swing, 0, -0.14 * swing);
                // Contre-rotation des pattes arrière : les pieds restent ancrés dans l'arène!
                rig.legs[2].rotation.z = -rearPitch - 0.10 * swing;
                rig.legs[3].rotation.z = -rearPitch + 0.10 * swing;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) {
                        // Contre-courbe négative : queue en balancier horizontal au-dessus du sol!
                        seg.rotation.z = -(i === 0 ? 0.52 : (i === 1 ? 0.16 : 0.04)) * swing;
                        seg.rotation.y = Math.sin(prog * Math.PI * 2 - i * 0.4) * 0.16;
                    }
                });
            }
        } else if (act === 'back_light') {
            // ARRIÈRE LÉGER : Esquive en recul + claquement défensif & revers de queue
            const rearPitch = 0.22 * swing;
            rig.hips.position.x = -s * 0.80;
            rig.hips.position.y = baseHipsY + swing * 0.12;
            rig.hips.rotation.z = rearPitch;
            rig.torso.rotation.set(0, s * 0.24, 0.10 * swing);
            if (rig.neck) rig.neck.rotation.z = 0.12 * swing;
            if (rig.headGroup) rig.headGroup.rotation.z = -0.18 * swing;
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(0.84, 0.35);

            if (has4Legs) {
                rig.legs[0].rotation.z = 0.52 * swing;
                rig.legs[1].rotation.z = 0.34 * swing;
                rig.legs[2].rotation.z = -rearPitch - 0.36 * s;
                rig.legs[3].rotation.z = -rearPitch + 0.42 * s;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) seg.rotation.y = s * (0.26 + i * 0.10);
                });
            }
        } else if (act === 'air_light' || act === 'air_heavy') {
            // ATTAQUE AÉRIENNE : Piqué plongeant mâchoires broyeuses
            const isHeavyAir = act === 'air_heavy';
            rig.hips.rotation.z = -0.26 - swing * (isHeavyAir ? 0.32 : 0.20);
            rig.torso.rotation.z = -0.14 * swing;
            if (rig.neck) rig.neck.rotation.z = -0.10 * swing;
            if (rig.headGroup) rig.headGroup.rotation.z = -0.12 * swing;
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(0.98, 0.38);

            if (has4Legs) {
                rig.legs[0].rotation.z = 0.85 * swing;
                rig.legs[1].rotation.z = 0.72 * swing;
                rig.legs[2].rotation.z = -0.68 * swing;
                rig.legs[3].rotation.z = -0.54 * swing;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) seg.rotation.z = -0.18 - i * 0.05;
                });
            }
        } else if (act === 'fwd_heavy') {
            // AVANT LOURD : Bond prédateur écrasant & morsure broyeuse
            const pounceArc = Math.sin(prog * Math.PI);
            rig.hips.position.x = s * 1.38;
            rig.hips.position.y = baseHipsY - ant * 0.22 + pounceArc * 0.28;
            rig.hips.rotation.z = ant * 0.18 - swing * 0.20;
            rig.torso.rotation.set(swing * 0.14, 0, -swing * 0.16);
            if (rig.neck) rig.neck.rotation.z = -swing * 0.16;
            if (rig.headGroup) rig.headGroup.rotation.set(swing * 0.22, 0, swing * 0.14);
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(1.08, 0.39);

            if (has4Legs) {
                rig.legs[0].rotation.z = 0.82 * swing - 0.32 * ant;
                rig.legs[1].rotation.z = 0.74 * swing - 0.28 * ant;
                rig.legs[2].rotation.z = -0.78 * swing + 0.32 * ant;
                rig.legs[3].rotation.z = -0.68 * swing + 0.28 * ant;
            }
            if (rig.tailSegments) {
                rig.tailSegments.forEach((seg, i) => {
                    if (seg) {
                        seg.rotation.z = -0.14 * swing;
                        seg.rotation.y = Math.sin(prog * Math.PI * 3 - i * 0.5) * 0.20;
                    }
                });
            }
        } else if (act === 'throw') {
            // CHOPE : Saisie en étau -> Secousse crocodilienne violente -> Projection!
            if (prog < 0.28) {
                const p = prog / 0.28;
                rig.hips.position.x = p * 1.02;
                rig.hips.position.y = baseHipsY - p * 0.12;
                rig.hips.rotation.z = -0.14 * p;
                if (rig.jaw) rig.jaw.rotation.z = p < 0.72 ? (-1.05 * (p / 0.72)) : -0.12;
                if (has4Legs) {
                    rig.legs[0].rotation.z = 0.48 * p;
                    rig.legs[1].rotation.z = 0.38 * p;
                    rig.legs[2].rotation.z = -0.45 * p;
                    rig.legs[3].rotation.z = -0.35 * p;
                }
            } else if (prog < 0.72) {
                const thrash = Math.sin((prog - 0.28) * 34.0);
                rig.hips.position.x = 0.94;
                rig.hips.position.y = baseHipsY + 0.06 + Math.abs(thrash) * 0.08;
                rig.hips.rotation.z = 0.16;
                rig.torso.rotation.set(thrash * 0.18, thrash * 0.46, 0.08);
                if (rig.neck) rig.neck.rotation.set(thrash * 0.14, thrash * 0.42, 0.10);
                if (rig.headGroup) rig.headGroup.rotation.set(thrash * 0.34, thrash * 0.56, 0.06);
                if (rig.jaw) rig.jaw.rotation.z = -0.10; // Mâchoire verrouillée sur la proie!
                if (has4Legs) {
                    rig.legs[0].rotation.z = 0.42 + thrash * 0.18;
                    rig.legs[1].rotation.z = 0.42 - thrash * 0.18;
                    rig.legs[2].rotation.z = -0.44 - thrash * 0.16;
                    rig.legs[3].rotation.z = -0.44 + thrash * 0.16;
                }
                if (rig.tailSegments) {
                    rig.tailSegments.forEach((seg, i) => {
                        if (seg) seg.rotation.y = -thrash * (0.28 + i * 0.10);
                    });
                }
            } else {
                const p = (prog - 0.72) / 0.28;
                const fling = Math.sin(p * Math.PI * 0.65);
                const rearPitch = 0.44 * fling;
                rig.hips.position.x = 0.94 * (1 - p * 0.45);
                rig.hips.position.y = baseHipsY + 0.26 * fling;
                rig.hips.rotation.z = rearPitch;
                if (rig.neck) rig.neck.rotation.z = 0.26 * fling;
                if (rig.headGroup) rig.headGroup.rotation.z = 0.34 * fling;
                if (rig.jaw) rig.jaw.rotation.z = -0.88 * fling;
                if (has4Legs) {
                    rig.legs[0].rotation.z = 0.62 * fling;
                    rig.legs[1].rotation.z = 0.54 * fling;
                    rig.legs[2].rotation.z = -rearPitch;
                    rig.legs[3].rotation.z = -rearPitch;
                }
            }
        } else if (act === 'throw_whiff') {
            const whiff = Math.sin(prog * Math.PI);
            rig.hips.position.x = whiff * 0.76;
            rig.hips.position.y = baseHipsY - whiff * 0.20;
            rig.hips.rotation.z = -whiff * 0.22;
            if (rig.headGroup) rig.headGroup.rotation.y = Math.sin(prog * Math.PI * 2) * 0.28;
            if (rig.jaw) rig.jaw.rotation.z = biteJaw(0.75, 0.42);
        } else if (act === 'heavy') {
            // COUP LOURD : TONNEAU DE LA MORT CROCODILIEN INTÉGRAL (Sur Bone_Hips = 0 membre détaché!)
            if (prog < 0.22) {
                const coil = prog / 0.22;
                rig.hips.position.y = baseHipsY - coil * 0.36;
                rig.hips.position.x = -coil * 0.28;
                rig.hips.rotation.z = -coil * 0.16;
                if (rig.jaw) rig.jaw.rotation.z = -0.82 * coil;
                if (has4Legs) {
                    rig.legs[0].rotation.z = 0.52 * coil;
                    rig.legs[1].rotation.z = 0.52 * coil;
                    rig.legs[2].rotation.z = -0.52 * coil;
                    rig.legs[3].rotation.z = -0.52 * coil;
                }
            } else if (prog < 0.82) {
                const rp = (prog - 0.22) / 0.60;
                const arc = Math.sin(rp * Math.PI);
                rig.hips.position.y = baseHipsY + arc * 0.62;
                rig.hips.position.x = Math.sin(rp * Math.PI) * 0.92;
                // Double vrille intégrale du corps entier (hanches + 4 membres plaqués + queue!)
                rig.hips.rotation.x = rp * Math.PI * 4.0;
                rig.hips.rotation.z = -0.06 * arc;
                if (rig.jaw) rig.jaw.rotation.z = -0.45 - arc * 0.35;
                if (has4Legs) {
                    // Membres plaqués aérodynamiquement contre les flancs pendant la vrille!
                    rig.legs[0].rotation.set(0.42 * arc, 0, -0.74 * arc);
                    rig.legs[1].rotation.set(-0.42 * arc, 0, -0.74 * arc);
                    rig.legs[2].rotation.set(0.46 * arc, 0, -0.84 * arc);
                    rig.legs[3].rotation.set(-0.46 * arc, 0, -0.84 * arc);
                }
                if (rig.tailSegments) {
                    rig.tailSegments.forEach((seg, i) => {
                        if (seg) {
                            seg.rotation.y = Math.sin(rp * Math.PI * 4 - i * 0.6) * (0.20 + i * 0.08);
                            seg.rotation.z = -0.10 * arc;
                        }
                    });
                }
            } else {
                // Réception lourde et ancrage sur les 4 pattes
                const lp = (prog - 0.82) / 0.18;
                const squash = Math.sin(lp * Math.PI);
                rig.hips.position.y = baseHipsY - squash * 0.24;
                rig.hips.position.x = (1 - lp) * 0.25;
                rig.hips.rotation.z = -squash * 0.12;
                if (rig.jaw) rig.jaw.rotation.z = -0.20 * (1 - lp);
                if (has4Legs) {
                    rig.legs[0].rotation.z = 0.36 * squash;
                    rig.legs[1].rotation.z = 0.36 * squash;
                    rig.legs[2].rotation.z = -0.32 * squash;
                    rig.legs[3].rotation.z = -0.32 * squash;
                }
            }
        } else if (act === 'special') {
            // SPÉCIAL 1 — CROC MORTEL (H) : Cabrage bipède terrifiant -> Plongeon guillotine broyeur!
            if (prog < 0.34) {
                const coil = Math.sin((prog / 0.34) * Math.PI * 0.5);
                const rearPitch = 0.54 * coil;
                rig.hips.position.y = baseHipsY + 0.36 * coil;
                rig.hips.position.x = -0.22 * coil;
                rig.hips.rotation.z = rearPitch;
                rig.torso.rotation.z = 0.16 * coil;
                if (rig.neck) rig.neck.rotation.z = 0.24 * coil;
                if (rig.headGroup) rig.headGroup.rotation.z = 0.22 * coil;
                if (rig.jaw) rig.jaw.rotation.z = -1.12 * coil;
                if (has4Legs) {
                    rig.legs[0].rotation.set(-0.16 * coil, 0, -0.22 * coil);
                    rig.legs[1].rotation.set(0.16 * coil, 0, -0.14 * coil);
                    rig.legs[2].rotation.z = -rearPitch;
                    rig.legs[3].rotation.z = -rearPitch;
                }
                if (rig.tailSegments) {
                    rig.tailSegments.forEach((seg, i) => {
                        if (seg) seg.rotation.z = -(i === 0 ? 0.48 : 0.12) * coil;
                    });
                }
            } else {
                const sp = (prog - 0.34) / 0.66;
                const crunch = Math.sin(Math.min(1.0, sp * 1.45) * Math.PI * 0.5) * (1.0 - Math.max(0, (sp - 0.55) / 0.45));
                rig.hips.position.x = crunch * 1.24;
                rig.hips.position.y = baseHipsY - crunch * 0.24;
                rig.hips.rotation.z = -0.22 * crunch;
                rig.torso.rotation.set(Math.sin(sp * 22) * 0.14 * crunch, 0, -0.18 * crunch);
                if (rig.neck) rig.neck.rotation.z = -0.20 * crunch;
                if (rig.headGroup) rig.headGroup.rotation.set(Math.sin(sp * 22) * 0.22 * crunch, 0, 0.10 * crunch);
                // Mâchoire qui claque brutalement à la descente puis verrouille!
                if (rig.jaw) rig.jaw.rotation.z = sp < 0.16 ? (-1.12 * (1.0 - sp / 0.16) - 0.06) : -0.06;
                if (has4Legs) {
                    rig.legs[0].rotation.z = 0.68 * crunch;
                    rig.legs[1].rotation.z = 0.56 * crunch;
                    rig.legs[2].rotation.z = -0.64 * crunch;
                    rig.legs[3].rotation.z = -0.52 * crunch;
                }
                if (rig.tailSegments) {
                    rig.tailSegments.forEach((seg, i) => {
                        if (seg) {
                            seg.rotation.z = -0.20 * crunch;
                            seg.rotation.y = Math.sin(sp * Math.PI * 3 - i * 0.5) * 0.26;
                        }
                    });
                }
            }
        } else if (act === 'special2') {
            // SPÉCIAL 2 — ROULADE TRIASIQUE (T) : Arrachage de rocher au museau blindé & catapultage!
            if (prog < 0.34) {
                const dig = Math.sin((prog / 0.34) * Math.PI * 0.5);
                rig.hips.position.y = baseHipsY * (1.0 - 0.30 * dig);
                rig.hips.position.x = -0.18 * dig;
                rig.hips.rotation.z = -0.24 * dig;
                rig.torso.rotation.z = -0.18 * dig;
                if (rig.neck) rig.neck.rotation.z = -0.26 * dig;
                if (rig.headGroup) rig.headGroup.rotation.z = -0.24 * dig;
                if (rig.jaw) rig.jaw.rotation.z = -0.35 * dig;
                if (has4Legs) {
                    rig.legs[0].rotation.z = 0.58 * dig;
                    rig.legs[1].rotation.z = 0.52 * dig;
                    rig.legs[2].rotation.z = -0.46 * dig;
                    rig.legs[3].rotation.z = -0.40 * dig;
                }
            } else {
                const hp = (prog - 0.34) / 0.66;
                const heave = Math.sin(hp * Math.PI);
                const rearPitch = 0.34 * heave;
                rig.hips.position.x = heave * 0.86;
                rig.hips.position.y = baseHipsY + heave * 0.22;
                rig.hips.rotation.z = rearPitch;
                rig.torso.rotation.z = 0.16 * heave;
                if (rig.neck) rig.neck.rotation.z = 0.30 * heave;
                if (rig.headGroup) rig.headGroup.rotation.z = 0.36 * heave;
                if (rig.jaw) rig.jaw.rotation.z = -0.84 * heave;
                if (has4Legs) {
                    rig.legs[0].rotation.set(-0.14 * heave, 0, -0.18 * heave);
                    rig.legs[1].rotation.set(0.14 * heave, 0, -0.12 * heave);
                    rig.legs[2].rotation.z = -rearPitch;
                    rig.legs[3].rotation.z = -rearPitch;
                }
                if (rig.tailSegments) {
                    rig.tailSegments.forEach((seg, i) => {
                        if (seg) {
                            seg.rotation.z = -(i === 0 ? 0.34 : 0.08) * heave;
                            seg.rotation.y = Math.sin(hp * Math.PI * 2 - i * 0.5) * 0.24;
                        }
                    });
                }
            }
        }
    }
});
