/* ============================================================================
 * ANIMATIONS OISEAU DE TERREUR (Phorusrhacos longissimus) :
 * ATTAQUES, COMBOS & COUPS SPÉCIAUX BIOMÉCANIQUES
 * - Frappes verticales en hache (stratégie "boxeur" FEA d'Andalgalornis/Phorusrhacos) :
 *   armement du cou en S puis détente dorso-ventrale rectiligne et retrait tranchant
 * - Coups de pied fauchants de casoar / sériéma avec la griffe interne tueuse (Doigt II)
 * - Piétinement broyeur de messager sagittaire (low_heavy) & saisie-fracas de sériéma (throw)
 * - Spécial 1 (Pique de Hache) & Spécial 2 (Foulée Furieuse : propulsion balistique du pied)
 * ============================================================================ */

registerFighterAnimation('terabird', {
    hasCustomDirectionals: true,

    animateAttack(ctx) {
        const { rig, act, prog, swing, strike, anticipate, baseHipsY, time } = ctx;
        const s = strike !== undefined ? strike : swing;
        const ant = anticipate !== undefined ? anticipate : Math.max(0, -s);
        const neckSegs = (rig.specialParts && rig.specialParts.neckSegments) || null;

        const setWings = (spread, lift = 0.15, sweep = 0.0) => {
            if (!rig.arms || rig.arms.length < 2) return;
            const sp = Math.max(0.05, spread);
            rig.arms[0].rotation.set(sp * 0.94, -sp * 0.50 - sweep, -lift);
            rig.arms[1].rotation.set(-sp * 0.94, sp * 0.50 + sweep, -lift);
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
            if (rig.tailSegments[1]) {
                rig.tailSegments[1].rotation.set(0, yawY, pitchZ * 0.9);
            }
        };

        // Réinitialisation propre des rotations parasites de applyUniversalAttackBase
        rig.hips.rotation.set(0, 0, 0);
        rig.torso.rotation.set(0, 0, 0);
        rig.hips.position.set(0, baseHipsY, 0);
        if (rig.legs && rig.legs.length >= 2) {
            rig.legs[0].rotation.set(0, 0, 0);
            rig.legs[1].rotation.set(0, 0, 0);
        }

        if (act === 'light') {
            // Jab de Hache (Boxeur Miocène) : cou en S bandé -> frappe avant-bas sèche (~52°) -> claquement du bec
            const snapShut = prog > 0.36 && prog < 0.62 ? 0.12 : 1.0;
            rig.hips.position.x = s * 0.66;
            rig.hips.position.y = baseHipsY - ant * 0.14 - swing * 0.08;
            rig.torso.rotation.z = ant * 0.18 - swing * 0.26;
            rig.torso.rotation.y = s * 0.14;
            setNeckS(ant * 0.34 - swing * 0.36, -ant * 0.24 - swing * 0.14, ant * 0.20 - swing * 0.06, -swing * 0.14, s * 0.12);
            rig.jaw.rotation.z = -(ant * 0.32 + swing * 0.54) * snapShut;
            setWings(0.24 + swing * 0.44, 0.18 + swing * 0.24, swing * 0.12);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = s * 0.48;
                rig.legs[1].rotation.z = -s * 0.42;
            }
            setTail(0.08 * swing, -s * 0.18);

        } else if (act === 'light2') {
            // Double Croc Déchirant : plongeon vertical incisif (~64°) puis arrachement rectiligne vers l'arrière !
            const ripBack = prog > 0.46 ? Math.sin(((prog - 0.46) / 0.54) * Math.PI) : 0;
            rig.hips.position.x = s * 0.80 - ripBack * 0.24;
            rig.hips.position.y = baseHipsY - swing * 0.18 + ripBack * 0.16;
            rig.torso.rotation.z = ant * 0.22 - swing * 0.32 + ripBack * 0.30;
            rig.torso.rotation.y = -s * 0.22;
            setNeckS(ant * 0.38 - swing * 0.42 + ripBack * 0.36, -swing * 0.16 + ripBack * 0.18, -swing * 0.08 + ripBack * 0.14, -swing * 0.16 + ripBack * 0.20, -s * 0.16);
            rig.jaw.rotation.z = -swing * 0.74 + ripBack * 0.52;
            setWings(0.38 + swing * 0.50, 0.26 + ripBack * 0.22, -s * 0.16);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = s * 0.58;
                rig.legs[1].rotation.z = -s * 0.52;
            }
            setTail(0.10 * swing - 0.14 * ripBack, s * 0.22);

        } else if (act === 'fwd_light') {
            // Estocade du Héron (Poke longue portée horizontale) : cou télescopé droit comme une lance
            rig.hips.position.x = s * 1.18;
            rig.hips.position.y = baseHipsY - 0.16 - swing * 0.10;
            rig.torso.rotation.z = -0.10 - swing * 0.32;
            setNeckS(ant * 0.32 - swing * 0.38, -ant * 0.20 - swing * 0.12, ant * 0.22 + swing * 0.24, 0.32 * swing - ant * 0.10);
            rig.jaw.rotation.z = -(prog < 0.44 ? (ant * 0.25 + swing * 0.64) : 0.08);
            setWings(0.55 + swing * 0.34, 0.42 * swing, 0.22 * swing);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = s * 0.74;
                rig.legs[1].rotation.z = -s * 0.72;
            }
            setTail(0.16 * swing, 0);

        } else if (act === 'low_light') {
            // Fauchage de la Griffe Tueuse (Doigt II) : appui bas sur une jambe, balayage rasant du talon interne
            rig.hips.position.y = baseHipsY * (0.76 - swing * 0.16);
            rig.hips.position.x = s * 0.46;
            rig.torso.rotation.z = 0.28 * swing - ant * 0.16;
            rig.torso.rotation.y = -s * 0.24;
            setNeckS(-0.20 * swing, 0.16 * swing, -0.12 * swing, -0.22 * swing);
            rig.jaw.rotation.z = -swing * 0.38;
            setWings(0.68 + swing * 0.28, 0.24, 0.14);
            if (rig.legs && rig.legs.length >= 2) {
                // Jambe avant fouette bas vers l'avant avec la griffe interne en faucille !
                rig.legs[0].rotation.set(swing * 0.26, swing * 0.34, s * 1.24);
                rig.legs[1].rotation.z = -0.44 - swing * 0.22;
            }
            setTail(0.20 * swing, -s * 0.28);

        } else if (act === 'low_heavy') {
            // Piétinement Broyeur de Messager Sagittaire + Bec au Ras du Sol (Zone LOW lourde, ~66°)
            const liftPhase = prog < 0.32 ? Math.sin((prog / 0.32) * (Math.PI * 0.5)) : 0;
            const stompPhase = prog >= 0.32 ? Math.sin(Math.min(1, (prog - 0.32) / 0.46) * Math.PI) : 0;
            rig.hips.position.y = baseHipsY * (0.94 + liftPhase * 0.12 - stompPhase * 0.38);
            rig.hips.position.x = stompPhase * 0.64 - liftPhase * 0.14;
            rig.torso.rotation.z = liftPhase * 0.32 - stompPhase * 0.44;
            setNeckS(liftPhase * 0.28 - stompPhase * 0.38, -stompPhase * 0.14, -stompPhase * 0.08, -stompPhase * 0.14);
            rig.jaw.rotation.z = -liftPhase * 0.45 - stompPhase * 0.68;
            setWings(0.82, 0.36 * liftPhase + 0.28 * stompPhase, 0.12);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = liftPhase * 1.32 - stompPhase * 0.15 + (stompPhase > 0 ? 0.55 : 0);
                rig.legs[1].rotation.z = -0.32 - stompPhase * 0.58;
            }
            setTail(liftPhase * 0.24 + stompPhase * 0.14, 0);

        } else if (act === 'up_light') {
            // Claquement Ascendant du Bec (Uppercut High)
            rig.hips.position.y = baseHipsY - ant * 0.24 + swing * 0.48;
            rig.hips.position.x = s * 0.36;
            rig.torso.rotation.z = -ant * 0.22 + swing * 0.46;
            setNeckS(-ant * 0.28 + swing * 0.50, -ant * 0.16 + swing * 0.28, swing * 0.22, swing * 0.34);
            rig.jaw.rotation.z = -swing * 0.86;
            setWings(0.75 + swing * 0.25, 0.44 * swing, 0.16);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = -swing * 0.35 + ant * 0.32;
                rig.legs[1].rotation.z = -swing * 0.52 - ant * 0.28;
            }
            setTail(0.32 * swing, 0);

        } else if (act === 'anti_air') {
            // Cri de Crête & Double Assaut Céleste (Anti-Air Launcher : serre haute + bec au ciel)
            rig.hips.position.y = baseHipsY - ant * 0.32 + swing * 0.96;
            rig.hips.position.x = s * 0.44;
            rig.hips.rotation.z = swing * 0.16;
            rig.torso.rotation.z = -ant * 0.26 + swing * 0.54;
            setNeckS(-ant * 0.26 + swing * 0.48, swing * 0.28, swing * 0.24, swing * 0.38);
            rig.jaw.rotation.z = -swing * 1.05;
            setWings(0.95, 0.56 * swing, 0.22);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = swing * 1.18 - ant * 0.20;
                rig.legs[1].rotation.z = -swing * 0.58;
            }
            setTail(0.42 * swing, 0);

        } else if (act === 'back_light') {
            // Contre-Pique de Repli (Tactique hit-and-run de Phorusrhacos)
            rig.hips.position.x = -s * 0.80;
            rig.hips.position.y = baseHipsY - ant * 0.10 + swing * 0.12;
            rig.torso.rotation.z = s * 0.28;
            setNeckS(-s * 0.54, -s * 0.24, s * 0.18, -s * 0.28);
            rig.jaw.rotation.z = -swing * 0.64;
            setWings(0.68 + swing * 0.28, 0.32, -0.14);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = -s * 0.52;
                rig.legs[1].rotation.z = s * 0.60;
            }
            setTail(0.24 * swing, 0);

        } else if (act === 'air_light' || act === 'air_heavy') {
            // Piqué Rapace Serres en Avant (Overhead aérien, tête verrouillée sur la cible ~62°)
            const isHeavyAir = act === 'air_heavy';
            rig.torso.rotation.z = isHeavyAir ? (-0.24 - swing * 0.30) : (-0.16 - swing * 0.22);
            setNeckS(-0.14 - swing * 0.20, -swing * 0.10, 0.14, -0.14 - swing * 0.14);
            rig.jaw.rotation.z = -0.35 - swing * (isHeavyAir ? 0.68 : 0.44);
            setWings(isHeavyAir ? 0.98 : 0.82, 0.54, 0.24 * swing);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = 0.25 + swing * (isHeavyAir ? 1.38 : 1.16);
                rig.legs[1].rotation.z = 0.15 + swing * (isHeavyAir ? 1.18 : 0.88);
            }
            setTail(0.10 + swing * 0.08, 0);

        } else if (act === 'heavy') {
            // Coup de Pied Double-Serre Bondissant de Casoar (Signature Heavy !)
            rig.hips.position.y = baseHipsY - ant * 0.36 + swing * 1.24;
            rig.hips.position.x = s * 0.62;
            rig.torso.rotation.z = -ant * 0.32 + swing * 0.46;
            setNeckS(-ant * 0.24 + swing * 0.22, swing * 0.16, -swing * 0.18, -swing * 0.26);
            rig.jaw.rotation.z = -swing * 0.88;
            setWings(1.0, 0.52 * swing + 0.16, 0.26 * swing);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.set(swing * 0.18, 0, -ant * 0.36 + swing * 1.36);
                rig.legs[1].rotation.set(-swing * 0.18, 0, -ant * 0.24 + swing * 1.14);
            }
            setTail(0.36 * swing, 0);

        } else if (act === 'fwd_heavy') {
            // Charge Aérienne Drop-Kick des Pampas (Heavy Advancing Mid)
            rig.hips.position.x = s * 1.30;
            rig.hips.position.y = baseHipsY - ant * 0.28 + swing * 0.78;
            rig.torso.rotation.z = -ant * 0.30 + swing * 0.38;
            setNeckS(-swing * 0.22, -swing * 0.14, 0.18 * swing, -0.14 * swing);
            rig.jaw.rotation.z = -swing * 0.82;
            setWings(0.95, 0.58 * swing, 0.32 * swing);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = -ant * 0.42 + swing * 1.42;
                rig.legs[1].rotation.z = -ant * 0.20 + swing * 0.66;
            }
            setTail(-0.24 * swing, 0);

        } else if (act === 'throw') {
            // Fracas de Sériéma : Saisie au Bec -> Levée Haute -> Fracas Vertical au Sol -> Rejet !
            if (prog < 0.28) {
                const p = prog / 0.28;
                const lunge = Math.sin(p * Math.PI * 0.5);
                rig.hips.position.x = lunge * 0.96;
                rig.hips.position.y = baseHipsY - lunge * 0.16;
                rig.torso.rotation.z = -0.34 * lunge;
                setNeckS(-0.42 * lunge, -0.22 * lunge, 0.12 * lunge, -0.18 * lunge);
                rig.jaw.rotation.z = p < 0.72 ? -0.98 * lunge : -0.16;
                setWings(0.55 * lunge, 0.25);
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = 0.52 * lunge;
                    rig.legs[1].rotation.z = -0.48 * lunge;
                }
            } else if (prog < 0.64) {
                const p = (prog - 0.28) / 0.36;
                if (p < 0.48) {
                    // Levée triomphante au-dessus de la tête
                    const lift = Math.sin((p / 0.48) * Math.PI * 0.5);
                    rig.hips.position.x = 0.85 - lift * 0.32;
                    rig.hips.position.y = baseHipsY + lift * 0.38;
                    rig.torso.rotation.z = 0.48 * lift;
                    setNeckS(0.46 * lift, 0.28 * lift, 0.20 * lift, 0.28 * lift);
                    rig.jaw.rotation.z = -0.14;
                    setWings(0.95, 0.48 * lift);
                    setTail(0.32 * lift);
                } else {
                    // Fracas vertical brutal au sol (~70° vers l'avant, biomécanique dorso-ventrale FEA!)
                    const slam = Math.sin(((p - 0.48) / 0.52) * Math.PI * 0.5);
                    rig.hips.position.x = 0.53 + slam * 0.52;
                    rig.hips.position.y = baseHipsY + 0.38 - slam * 0.74;
                    rig.torso.rotation.z = 0.46 - slam * 0.94;
                    setNeckS(0.42 - slam * 0.84, 0.22 - slam * 0.36, 0.16 - slam * 0.24, 0.22 - slam * 0.36);
                    rig.jaw.rotation.z = -0.14 - slam * 0.24;
                    setWings(0.95, 0.56);
                    setTail(0.22 * slam);
                }
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = 0.44;
                    rig.legs[1].rotation.z = -0.44;
                }
            } else {
                // Rejet & cri de domination
                const p = (prog - 0.64) / 0.36;
                const rise = Math.sin(p * Math.PI);
                rig.hips.position.x = 0.62 * (1 - p);
                rig.hips.position.y = baseHipsY + rise * 0.22;
                rig.torso.rotation.z = rise * 0.38;
                setNeckS(rise * 0.36, rise * 0.22, rise * 0.16, rise * 0.28);
                rig.jaw.rotation.z = -rise * 0.92;
                setWings(0.85 * rise + 0.15, 0.40 * rise);
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = rise * 0.92;
                    rig.legs[1].rotation.z = -rise * 0.36;
                }
                setTail(0.24 * rise);
            }

        } else if (act === 'throw_whiff') {
            const w = Math.sin(prog * Math.PI);
            rig.hips.position.x = w * 0.62;
            rig.hips.position.y = baseHipsY - w * 0.22;
            rig.torso.rotation.z = -w * 0.40;
            setNeckS(-w * 0.46, -w * 0.20, 0.14 * w, -w * 0.22, Math.sin(prog * Math.PI * 2) * 0.24);
            rig.jaw.rotation.z = -w * 0.68;
            setWings(0.75 * w + 0.15, 0.32 * w);
            if (rig.legs && rig.legs.length >= 2) {
                rig.legs[0].rotation.z = w * 0.52;
                rig.legs[1].rotation.z = -w * 0.52;
            }
            setTail(-0.22 * w);

        } else if (act === 'special') {
            // SPÉCIAL 1 : PIQUE DE HACHE (H) — Saut prédateur + Guillotine verticale du Bec Hache !
            if (prog < 0.28) {
                const c = Math.sin((prog / 0.28) * Math.PI * 0.5);
                rig.hips.position.y = baseHipsY - c * 0.42;
                rig.hips.position.x = -c * 0.22;
                rig.torso.rotation.z = -c * 0.18;
                // Cou bandé haut en S-ressort comme une hache levée
                setNeckS(c * 0.46, -c * 0.34, c * 0.28, -c * 0.12);
                rig.jaw.rotation.z = -c * 0.52;
                setWings(0.78 * c + 0.18, 0.26 * c);
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = 0.56 * c;
                    rig.legs[1].rotation.z = -0.56 * c;
                }
                setTail(0.24 * c);
            } else if (prog < 0.68) {
                const p = (prog - 0.28) / 0.40;
                const arc = Math.sin(p * Math.PI);
                const cleave = Math.pow(Math.min(1, p * 1.45), 1.3);
                rig.hips.position.y = baseHipsY + arc * 1.65;
                rig.hips.position.x = cleave * 0.94;
                rig.torso.rotation.z = 0.26 * (1 - cleave) - cleave * 0.42;
                // Détente en hache vertigineuse (~72° vers l'avant-bas) : couperet frontal mortel !
                setNeckS(0.40 * (1 - cleave) - cleave * 0.44, -cleave * 0.16, -cleave * 0.10, -cleave * 0.16);
                rig.jaw.rotation.z = p < 0.58 ? (-0.88 * arc) : -0.14;
                setWings(1.0, 0.62 * arc + 0.18, 0.28 * cleave);
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = 0.68 * arc;
                    rig.legs[1].rotation.z = -0.42 * arc;
                }
                setTail(0.18 * cleave);
            } else {
                const rec = 1.0 - (prog - 0.68) / 0.32;
                rig.hips.position.y = baseHipsY - rec * 0.24;
                rig.hips.position.x = rec * 0.72;
                rig.torso.rotation.z = -rec * 0.30;
                setNeckS(-rec * 0.32, -rec * 0.12, rec * 0.12, -rec * 0.12);
                rig.jaw.rotation.z = -rec * 0.25;
                setWings(0.65 * rec + 0.15, 0.30 * rec);
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = rec * 0.52;
                    rig.legs[1].rotation.z = -rec * 0.52;
                }
                setTail(0.10 * rec);
            }

        } else if (act === 'special2') {
            // SPÉCIAL 2 : FOULÉE FURIEUSE (T) — Coup de pied propulseur lançant le projectile rocheux !
            if (prog < 0.28) {
                const wind = Math.sin((prog / 0.28) * Math.PI * 0.5);
                rig.hips.position.y = baseHipsY - wind * 0.34;
                rig.hips.position.x = -wind * 0.26;
                rig.torso.rotation.z = -wind * 0.30;
                setNeckS(-wind * 0.20, wind * 0.22, -wind * 0.12, -wind * 0.14);
                rig.jaw.rotation.z = -wind * 0.36;
                setWings(0.84 * wind + 0.16, 0.32 * wind);
                if (rig.legs && rig.legs.length >= 2) {
                    // Arme la jambe droite/avant loin en arrière pour décocher un tir de pied dévastateur
                    rig.legs[0].rotation.z = -wind * 0.88;
                    rig.legs[1].rotation.z = wind * 0.46;
                }
                setTail(-0.22 * wind);
            } else if (prog < 0.66) {
                const p = (prog - 0.28) / 0.38;
                const kick = Math.sin(Math.min(1, p * 1.35) * Math.PI * 0.5);
                const hop = Math.sin(p * Math.PI);
                rig.hips.position.y = baseHipsY + hop * 0.52;
                rig.hips.position.x = kick * 0.68;
                rig.torso.rotation.z = 0.38 * kick;
                setNeckS(0.32 * kick, 0.18 * kick, -0.14 * kick, 0.16 * kick);
                rig.jaw.rotation.z = -0.92 * hop;
                setWings(1.0, 0.48 * hop + 0.14, 0.24 * kick);
                if (rig.legs && rig.legs.length >= 2) {
                    // Fouetté balistique surpuissant qui propulse le rocher vers l'adversaire !
                    rig.legs[0].rotation.z = -0.88 + kick * 2.28;
                    rig.legs[1].rotation.z = -0.44 * kick;
                }
                setTail(0.34 * kick);
            } else {
                const rec = 1.0 - (prog - 0.66) / 0.34;
                rig.hips.position.y = baseHipsY - rec * 0.14;
                rig.hips.position.x = rec * 0.46;
                rig.torso.rotation.z = rec * 0.16;
                setNeckS(rec * 0.14, rec * 0.08, -rec * 0.06, 0);
                rig.jaw.rotation.z = -rec * 0.22;
                setWings(0.55 * rec + 0.12, 0.20 * rec);
                if (rig.legs && rig.legs.length >= 2) {
                    rig.legs[0].rotation.z = rec * 0.62;
                    rig.legs[1].rotation.z = -rec * 0.42;
                }
                setTail(0.14 * rec);
            }
        }
    }
});
