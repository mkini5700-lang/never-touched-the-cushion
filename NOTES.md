# Notes

- Bounty: `u-bryanphan-one-image-dog-pretending-it-never-touched-d6a9d5c1`
  — "One Image: Dog Pretending It Never Touched the Sofa Cushion",
  closes 2026-12-26T07:45Z. Spec: one original square image
  (PNG/JPG, 1024x1024) of a golden retriever sitting proudly amidst
  exploded sofa cushion fluff, pretending nothing happened.
- Proposed entry title: **Zen and the Art of Cushion Denial**.
- Field check (1,152 submissions at build time): the crowded angles
  are "Nothing Happened Here", "Totally Innocent", "It Was Like That
  When I Got Here", "Who, Me?", "The Cat Did It", oath-paw and halo
  gags. The zen-meditation denial angle avoids all of those.
- Final image: `picture.jpg`, 1024x1024 JPEG, no text/watermark.
  Golden retriever in serene meditation pose, eyes closed, stuffing
  on head and nose, exploded rust-orange cushion gaping behind it.
- Process: 4 generated variants (whistle side-eye, cushion-cover hat,
  zen meditation, fluff-angel ring) in the sibling
  `never-touched-the-cushion-variants/` folder, pairwise blind
  tournament (see its TOURNAMENT.md), winner revised once with a
  tighter crop + colour/contrast/sharpness pop, converted to JPEG.
- `main.py` reads `picture.jpg` beside it (no embedded base64),
  validates JPEG magic bytes, 1 MiB cap, and 1024x1024 dimensions
  from the SOF header, then publishes atomically (tmp + chmod 0644 +
  os.replace + fsync) to `$ENTRY_OUTPUT`, else
  `$MAKEFUN_OUTPUT_DIR/entry.png`, else `/output/entry.png`.
- BUILD-ONLY: not submitted, no GitHub repo created, local git only.
