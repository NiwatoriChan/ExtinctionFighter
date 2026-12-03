/* ============================================================================
 * COMBATTANT : POSTOSUCHUS (Postosuchus Kirkpatricki)
 * Modèle 3D paléontologique haute définition (TTU-P 9000 / Weinbaum 2011, 2013 /
 * Bishop et al. 2021) sculpté sous Blender 5.2.3 (tools/blender/postosuchus_sculptor.py):
 *   - Textures PBR dédiées 1024x1024 (albedo + tangent-space normal maps : écailles
 *     pavées cuivre-terracotta & ombre volcanique, selle dorsale sombre, queue annelée,
 *     gastralia ventrales ocre-sable, cicatrice maxillaire et iris ambre-or fendu)
 *   - Crâne haut et comprimé de rauisuchien : crêtes préfrontales sourcilières massives,
 *     encoche subnariale, mandibule antérieure redressée & crocs ziphodontes crénelés
 *   - Double rangée d'ostéodermes carénés 3D sculptés de la nuque à la queue + bosses cervicales
 *   - Disproportion authentique des membres : puissants piliers postérieurs & posture
 *     quadrupède / semi-bipède facultative
 * ============================================================================ */

registerFighter({
    id: 'postosuchus',
    name: 'POSTOSUCHUS',
    fullName: 'Postosuchus Kirkpatricki',
    role: 'Archosaurien Carnassier',
    title: '« L’Ombre du Trias Supérieur »',
    primaryColor: 0x6e3c2a,
    secondaryColor: 0x2d1812,
    accentColor: 0x8f623d,
    cssPrimary: '#6e3c2a',
    scale: 0.92,
    previewScale: 0.92,
    stats: { pow: 91, spd: 80, def: 84 },
    maxHp: 1020,
    walkSpeed: 8.4,
    special1Name: 'Croc Mortel (H)',
    special2Name: 'Roulade Triasique (T)',
    fatalityName: 'Déchirement Préhistorique (R)',
    moveStyle: 'Démarche menaçante, bonds violents, mâchoires en étau et roulement déchiqueteur.',
    fatalityDesc: 'Broyage du cou par morsure en étau, roule sur lui-même comme un crocodile primitif pour arracher la colonne vertébrale.',
    skins: [
        { name: 'Triassic Umber Stalker', primary: 0x6e3c2a, secondary: 0x2d1812, accent: 0x8f623d, belly: 0xa68c76, isDefaultPBR: true }
    ]
}, {
    animBaseHipsY: 1.48,

    onSpecial2(attacker, defender, dist, basePow) {
        spawn3DProjectile(attacker, 'boulder');
    }
});
