/* ============================================================================
 * COMBATTANT : PARASAUROLOPHUS (Parasaurolophus Walkeri)
 * Modèle 3D paléontologique haute définition sculpté sous Blender 5.2 (ROM 768) :
 *   - Textures PBR 1024x1024 / 512x512 (écailles polygonales uniformes vert-forêt
 *     & vert-de-gris, rayures tigrées sombres, ventre ocre doré, crête tubulaire
 *     terracotta-ambre à doubles bandes acoustiques sombres)
 *   - Longue crête crânienne tubulaire creuse arquée vers l'arrière (Special_SonicCrest)
 *   - Large bec de canard spatulé en kératine sombre, mains en moufles sabotées,
 *     pieds tridactyles à sabots plats et haute queue rubanée comprimée latéralement
 * ============================================================================ */

registerFighter({
    id: 'parasaurolophus',
    name: 'PARASAUROLOPHUS',
    fullName: 'Parasaurolophus Walkeri',
    role: 'Héraut Sonique',
    title: '« La Trompette du Crétacé »',
    primaryColor: 0x436552,
    secondaryColor: 0x2a4438,
    accentColor: 0xc84b28,
    cssPrimary: '#436552',
    scale: 0.98,
    previewScale: 0.88,
    stats: { pow: 82, spd: 86, def: 78 },
    maxHp: 980,
    walkSpeed: 9.2,
    special1Name: 'Ruade du Troupeau (H)',
    special2Name: 'Résonance de la Crête (T)',
    fatalityName: 'Symphonie Ultrasonique (R)',
    moveStyle: 'Galop agile bipède, coups de queue fouettés et ondes de choc acoustiques amplifiées par sa crête tubulaire.',
    fatalityDesc: 'Fait vibrer sa crête creuse à une fréquence dévastatrice qui paralyse sa proie avant de faire imploser son crâne sous une rafale ultrasonique.',
    skins: [
        { name: 'Crested Herald', primary: 0x436552, secondary: 0x2a4438, accent: 0xc84b28, belly: 0xc2995f, isDefaultPBR: true }
    ]
}, {
    animBaseHipsY: 1.95,

    onSpecial2(attacker, defender, dist, basePow) {
        spawn3DProjectile(attacker, 'sonic');
    }
});
