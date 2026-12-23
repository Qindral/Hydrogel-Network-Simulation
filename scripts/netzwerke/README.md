# scripts/netzwerke

Two reconstruction pipelines (user, 2026-12-10, `docs/task_netzwerke_torch_gauss.md`):

- **Gauss Simulation** (`gauss`, V3, standard, `C.RECON_PIPELINE`): occlusion renderer with the bell fitted to V1.
- **Torch Simulation** (`torch`, V1): never recomputed; read from the frozen archive `Netzwerke_Torch_Gauss/Torch_Simulation_V1`.

Order of the scripts:

1. `torch_archiv.py`: freezes all V1 results into the archive (sha256 manifest, read-only). Use `--pruefen` to check it.
2. `rekonstruktion.py [--pipeline gauss|torch]`: gauss runs `scripts/reconstruction/occlusion_batch.py` on `C.NET_IMAGES`; torch checks the archive.
3. `netzwerke_vergleich.py`: position, depth, counts and network measures of both pipelines (HTML page 37).
4. `netzwerke_diffusion.py [--pipeline gauss|torch|beide]`: 3D states, HyPoPy 3D and 0.3 s BD for λ 1–1.3 and 12–70 nm (`C.NET_PARTICLES_NM`, user 2026-12-11). Takes many hours.
5. `netzwerke_diffusion_abb.py`: Amsden λ 1 and 1.3, 35/50 nm against λ with SPT, HyPoPy 3D (HTML page 38).
6. `netzwerke_3d_ansicht.py`: both networks of every image side by side in 3D with their depth distributions (PDF per image, HTML page 41 rotatable).
7. `netzwerke_diffusion.py --pipeline gauss --rf-variante [--lambdas 1.0]`: the same Gauss networks with fibril radius `C.NET_RF_VARIANT_NM` = 4 nm (user 2026-12-12), λ 1 and 1.3, output `C.NET_RF_VARIANT_OUT`.
8. `netzwerke_rf_vergleich.py`: r_f 4 against 5 nm: factor D/D0 per network and size (Wilcoxon), Amsden fits, structure (HTML page 42).
9. `wuerfel_500nm.py`: 500 nm cube of worm-like fibrils (`hydrosim.wlc`) with the length density and Lp of the Gauss networks, λ 1 and 1.2 (affine), 0.3 s BD as netzwerke_diffusion.py (user 2026-12-13).
10. `beispiel_render_2d.py`: Gauss Simulation of the crop 350kx_011_Excample and five 2D presentations of the 3D network (HTML page 43, user 2026-12-13).
11. `render_varianten.py`: renderer study of the example crop (material, colour, transparency, roughness, ground plane with shadow; PyTorch GPU, HTML page 44, user 2026-12-13).
12. `blender_export.py`: centre lines and tube mesh of the example crop for Blender (curve import script, OBJ; 1 unit = 1 nm), final rendering in Blender (user 2026-12-13).
13. `wuerfel_500nm_seite.py`: results page of the 500 nm cube (HTML page 45) with the 3D pore analysis of the cube networks (HyPoPy in 3D, `hydrosim.pores3d`) and the comparison with the reconstructions and SPT (user 2026-12-13).
14. `wuerfel_render.py`: rendered view of the 500 nm cube network as closed tube meshes (`hydrosim.tube_render`, Phong normals; never chains of spheres, user decision 2026-12-14): default the centred box 400 x 200 x 300 nm (fibril pieces of 100 nm drawn whole if more than half inside, so nothing is cut at the faces), `--ganz` the whole box; tubes, soft sun shadows and ambient occlusion, drop shadow on an invisible floor, 100 nm scale bar under the box, PDF 1 : 1.42 landscape (`--format hoch` portrait) (user 2026-12-14).
15. `persistenzlaenge.py`: persistence length of the long, top-lying fibrils in 2D (xy projection) and 3D from the direction correlation <cos θ(s)>, per image and pooled, Gauss and Torch (`hydrosim.persistenz`, output `C.LP_OUT`, HTML page 47; user 2026-12-15).
16. `oberste_schicht_bild.py [--nur-rekonstruktion]`: Gauss Simulation of the whole image `C.TOPLAYER_IMAGE` (20mg_150nm_80kx_004, no V1), centre lines in 2D and 3D (closed tubes), length and Lp of the top layer (output `C.TOPLAYER_OUT`, HTML page 46; user 2026-12-15).
17. `v1_v3_bd_referenz.py`: reference table of the BD (35/50 nm) of the V1 and V3 networks at every computed λ (42 mg/mL at λ 1 only), pooled D/D0 and λ* against SPT per pipeline (output `C.NET_OUT/Vergleich`, user 2026-12-22).

Library code: `hydrosim.recon.netzwerke`, `hydrosim.persistenz`. Tests: `tests/test_validation.py::test_netzwerke_*`.
