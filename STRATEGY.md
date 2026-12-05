# Strategy — Draw the Cutest Puppy

## Goal
Win the pairwise "aww at first glance" vote of an AI judge. The judge weighs
cuteness first, then craft, originality and theme fit — so the image must read
as an adorable puppy in the first half-second, before any detail is examined.

## Approach
A big-headed cartoon puppy fills the frame, drawn entirely with procedural
shapes in pure Python stdlib (`main.py`, hand-rolled PNG encoder, no PIL, no
network, deterministic output). Cartoon style was chosen over watercolour or
pixel art because bold, simple shapes survive the judge's downscaling and read
instantly at thumbnail size.

## Cuteness levers
- **Oversized head and eyes**: the head is ~65% of the canvas width and the
  eyes are huge dark circles with big white highlights — the classic
  baby-schema trigger.
- **Floppy ears**: long dark-brown ears framing the face, with lighter inner
  ears for depth.
- **Tongue out + smile**: a pink tongue poking out of a curved smile, plus a
  wet nose with a shine spot, makes the pup feel alive and happy.
- **Small details that sell it**: rosy blush, freckles, a forehead tuft, a
  darker patch over one eye, tiny front paws with toe lines, a red collar
  with a gold tag, a red ball, faint paw prints and floating hearts.
- **Warm palette**: peach gradient background with a soft glow keeps the
  whole image cosy and makes the golden fur pop.

## Risks and mitigations
- **Anatomy looking wrong at 1024px**: render and look at the PNG, then
  iterate on ear angle, eye spacing and snout proportions until the face
  reads cleanly.
- **Gate**: output is a single 1024x1024 PNG well under 1 MiB, written
  twice with identical bytes (no randomness, no timestamps in the file).
- **Originality**: the drawing is original code-drawn art, not a copy of any
  photo or artwork, and the composition (ball, hearts, collar tag) gives it
  a distinctive take rather than a generic puppy portrait.
