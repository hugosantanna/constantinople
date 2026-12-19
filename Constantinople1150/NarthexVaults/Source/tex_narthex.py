"""Hero mosaic map for a groin-vaulted bay of the inner narthex (8.50 m
across the hall, drawn for a bay 6.9 m long; used on all nine bays, which
are 6.49 to 7.17 m long).  Gold ground, bands along the four groins, crown
medallion, four cross roundels, vine border: the non-figural kind of
decoration that survives in the narthex vaults.   python tex_narthex.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'AisleVaults', 'Source')))
sys.path.insert(0, HERE)
import tex_vault_end as TV
import ndims as N
TV.L.BAY_L, TV.L.BAY_W = N.W, N.TEX_D
TV.L.XN_MAX_X = TV.L.XN_MAX_Y = N.XN_MAX
TV.T.TEX_DIR = os.path.normpath(os.path.join(HERE, '..', 'Textures'))
TV.gen('NarthexVault', groin=True)
