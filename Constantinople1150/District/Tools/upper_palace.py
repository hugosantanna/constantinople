"""First Hill overlay only. See Docs/UpperPalace.md for evidence and fiction."""
import stonework as sw


def architecture(world):
    import palace_court, palace_accounts, palace_stoa, palace_banquet
    import palace_onopous, palace_terraces, palace_octagon, palace_augusteus
    import palace_daphne, palace_oratories, palace_vaults, palace_deposits
    import palace_depths, palace_apollo_temple, palace_hekate, palace_instruments
    import palace_marmara, east_gardens
    stages=(palace_court, palace_accounts, palace_stoa, palace_banquet,
            palace_onopous, palace_terraces, palace_octagon, palace_augusteus,
            palace_daphne, palace_oratories, palace_vaults, palace_deposits,
            palace_depths, palace_apollo_temple, palace_hekate, palace_instruments,
            palace_marmara)
    before=set(sw.mesh_records)
    start=len(sw.chunks)
    lighting=len(sw.lights)
    report={m.__name__[7:]:m.build(world) for m in stages}
    report['east']=east_gardens.build(world)
    added=set(sw.mesh_records)-before
    from surface_policy import check_architecture
    check_architecture({k:sw.mesh_records[k] for k in added},world['materials'])
    materials={key for k in added for key in sw.mesh_records[k]['materials']}
    assert materials<=world['materials'].keys(),sorted(materials-world['materials'].keys())
    placed=sw.chunks[start:]
    assert all(a[0] in sw.mesh_records or a[0] in world['meshes'] for a in placed)
    # The running game binds each moving part by a unique tag in the cooked map.
    for key in ('DaphneSeal','DaphneGrille','ApolloGrille','ApolloLyre',
                *palace_instruments.BRAZIERS,*(b[0] for b in palace_instruments.BOWLS)):
        obj,=[a for a in placed if a[-1]==key]
        if key in ('DaphneSeal','DaphneGrille','ApolloGrille',*palace_instruments.BRAZIERS):
            assert not obj[-2],key
    report['counts']=dict(models=len(added),placements=len(placed),lights=len(sw.lights)-lighting,
                          triangles=sum(sw.mesh_records[k]['triangles'] for k in added))
    return report


def build(world,sound_folder):
    import palace_finishes, palace_vault_finish, palace_lyre, palace_routes, palace_views
    import east_paths, east_views
    import marmara_stone, east_tesserae
    surfaces=[f.register(world) for f in
              (palace_finishes,palace_vault_finish,marmara_stone,east_tesserae)]
    report=architecture(world)
    report['finishes']=surfaces
    report['sound']=palace_lyre.generate(sound_folder)
    import east_sounds
    report['eastSounds']=east_sounds.generate(sound_folder)
    report['routes']=palace_routes.write()
    report['eastRoutes']=east_paths.write()
    report['eastViews']=east_views.write()
    # Keep the original court comparison on overlay-only bakes too.
    sw.inspection('PalaceFlight',palace_views.registered())
    sw.emit(sw.TESTS/'UpperPalaceViews.json',palace_views.shots())
    sw.emit(sw.OUT/'Campaign'/'UpperPalace.json',report)
    return report['counts']
