# Constantinople · AD 562

A personal reconstruction of Hagia Sophia and the Augustaion in the reign of Justinian. The detailed district includes the church, atrium fountain, porticoes and equestrian monument. The peninsula beyond it is a planning model. See the [model notes](Constantinople562/README.md) and [site references](Constantinople562/Planning%20notes.md) for the evidence and the limits of the reconstruction.

![The Augustaion and Hagia Sophia](Constantinople562/Preview/Augustaion.png)

## Open the project

Use Git LFS for the Blender, Unreal, simulation and media files. After cloning, run `git lfs pull` in the repository. The gallery stills and source code are stored in regular Git.

- Open `Constantinople562/Constantinople.html` locally in a browser for the illustrated tour and fountain films.
- On Windows with Unreal Engine 5.9, open `Constantinople562/Explore Constantinople.cmd` for free flight or `Constantinople562/Fountain.cmd` to start in the atrium. Use WASD and the mouse. Keys J, K, L and M recall four close-ups.
- Open `Constantinople562/Phiale.blend` in Blender 5.3 for the animated scene. The textured static model is `Constantinople562/Augustaion.glb`.

## Inspect the reconstruction

| J · Sanctuary | K · Eastern half-dome |
| --- | --- |
| ![Canopy](Constantinople562/Preview/Detail-Canopy.png) | ![Lower vaults](Constantinople562/Preview/Detail-Vault.png) |
| **L · Western tower** | **M · Atrium roof** |
| ![Tower](Constantinople562/Preview/Detail-Tower.png) | ![Roof](Constantinople562/Preview/Detail-Roof.png) |

[View the fountain in Unreal](Constantinople562/Preview/Detail-Fountain.png)

## Working files

Keep the two directories together. [HagiaSophia](HagiaSophia/README.md) contains the church generator, texture credits and an earlier standalone presentation. [Constantinople562](Constantinople562/README.md) contains the combined project and the current Unreal experience. Rebuild instructions are in the two project notes.

Run `python Constantinople562/Checks/validate.py` to verify assets and cameras and `node Constantinople562/Checks/gallery_test.cjs` to check gallery controls. The optional browser test requires Python Playwright and Microsoft Edge.
