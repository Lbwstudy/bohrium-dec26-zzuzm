---
name: artwork-export-preflight-skill
description: Export matplotlib figures to journal-compliant TIFF/PDF/EPS with exact physical size, DPI, color mode, compression, and real-file preflight.json verification.
---
# Artwork Export & Preflight Skill
```bash
python3 export_artwork.py <要求.json> <作图脚本.py> <输出目录>
```
Outputs target TIFF/PDF/EPS, `preflight.json` (measured from actual saved file), and `result.json`.
