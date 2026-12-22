# IF OXYGEN — Canonical Reference Review

Canonical references:
- فيديو مرجعي1.mp4
- فيديو مرجعي2.mp4
- فيديو مرجعي3.mp4

Every major renderer change must be reviewed against all three.

Review dimensions:
1. shot density and shot length
2. camera push/pan/tracking
3. character pose and action timing
4. composition and staging
5. environment and prop layering
6. impact/effects timing
7. subtitle placement/readability
8. transitions and visual rhythm
9. lighting/depth/atmosphere
10. 1920x1080 / 60fps delivery

Run:
python tools/reference_audit.py --out build/reference_audit

The audit creates report.json and sampled contact sheets.