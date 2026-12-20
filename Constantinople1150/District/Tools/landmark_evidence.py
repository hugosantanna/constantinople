"""Inspectable per-site status. Use IDs from landmark_sites, never array offsets.

Evidence for a place and evidence for its rendered appearance are separate.
The third item in STUDIES grades the model overall. Components and sources
are described in Docs/Landmarks.md. Every new model is scenic.
"""

STUDIES = {
    'hippodrome': ('Sphendone Hippodrome Carceres Spina', 'scenic study', 'D',
        'Late Roman racecourse, active in the Komnenian period',
        'Obelisk axis, excavated curved end and palace side. The length, starting gates and upper stands are interpretations.'),
    'eirene': ('Eirene', 'scenic study', 'C',
        'Justinianic lower church, 8th-century rebuilding',
        'Two unequal domes, transverse vaults, three-sided apse and window groups. Atrium and roof finishes are conjectural.'),
    'sergios': ('Sergios', 'scenic study', 'C',
        '6th-century church, restored in the 9th century',
        'Octagonal central core under a sixteen-part cap. The uneven outer envelope is simplified.'),
    'pantokrator': ('Pantokrator', 'scenic study', 'C',
        'Komnenian foundation, first half of the 12th century',
        'North and south churches joined by a two-bay funerary chapel. Heights and the courtyard are estimates.'),
    'apostles': ('Apostles', 'scenic proxy', 'D',
        'Justinianic church, lost after 1453',
        'Five domes and a cruciform body. No claim to original elevations, surfaces or exact site boundary.'),
    'constantine': ('Constantine', 'scenic study', 'D',
        '4th-century column after the storm of 1106',
        'Surviving porphyry drums and inferred circular precinct. No statue. The cap anticipates a repair under Manuel I.'),
    'valens': ('Valens', 'scenic study', 'C',
        'Late Roman bridge with Byzantine repairs',
        'Two tiers span the low valley. Modern control points fix the working course. The bay rhythm is approximate.'),
    'goths': ('Goths', 'scenic proxy', 'D',
        'Late Antique, dedication disputed',
        'Standing marble column. The capital is simplified and a lost statue is omitted.'),
    'marcian': ('Marcian', 'scenic proxy', 'D',
        '5th-century column',
        'Standing Aswan granite shaft and a schematic pedestal. The crowning figure is omitted.'),
    'arcadius': ('Arcadius', 'scenic proxy', 'D',
        'Early 5th-century column, largely demolished in 1719',
        'Preserved base and earlier descriptions. Spiral bands mark the missing relief without inventing a narrative.'),
    'theodosius-column': ('Taurus', 'scenic proxy', 'D',
        'Late 4th-century monument',
        'Approximate location of the column in the Forum of Theodosius. Scale by analogy.'),
}


CAUTIONS = {
    'seyh-suleyman':'A surviving building with debated origin and function.',
    'krisei':'Precautionary buffer for a former monastery with later rebuilding.',
    'vefa':'Existing converted church. Original dedication unresolved.',
    'zeyrek-cistern':'Substructure planning buffer. It does not identify what stood over the cistern.',
    'hirami':'Existing structure with later changes. Medieval naming remains uncertain.',
    'sancaktar':'Surviving structure. Function and attribution require separate evaluation.',
    'gulhane-ruins':'An 1894 account allows a church or another large building. Position and identity uncertain.',
    'hodegon':'Proposed monastic site. Identity and geographic extent remain uncertain.',
    'mangana-east':'Archaeological planning area. Its relationship to St George is uncertain.',
    'mangana-cistern':'Substructure near Mangana. No claim about which building stood above it.',
}


def evidence(key,status,source):
    """Add human-readable support without coupling placement to runtime art."""
    if key in STUDIES:
        names,representation,grade,period,support = STUDIES[key]
    else:
        names,grade = '',None
        if status=='comparison':
            representation,period = 'later, toggleable','Genoese, 14th century and later'
            support = 'Existing optional Galata comparison. Outside the 1150 period.'
        elif status=='existing':
            scenic = key in ('chain','kastellion')
            representation = 'existing scenic' if scenic else 'existing district'
            period = '1150 setting'
            support = ('Existing Galata scene, see Docs/Galata.md.' if scenic else
                       'Protected game construction. Access varies within its boundary.')
        else:
            representation,period = 'footprint only','City study, 1150 horizon'
            if key in CAUTIONS:
                period = 'Archaeological safeguard. Date or use in 1150 unknown.'
                support = CAUTIONS[key]
            elif source.startswith('Q'):
                support = 'Gazetteer map point. Identification, date and extent require individual review.'
            elif source in ('main_routes','gate_indices'):
                support = 'Reconstructed route or gate interval from the city study. Access corridor protected.'
            else:
                support = 'Planning area from the city study. Extent and state in 1150 remain uncertain.'
    return dict(representation=representation,period=period,support=support,
                model_grade=grade,meshes=tuple('Landmark_'+s for s in names.split()))
