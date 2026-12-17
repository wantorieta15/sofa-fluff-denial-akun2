# Sofa Fluff Denial

Entry for the make.fun bounty "Sofa Fluff Denial: Pairwise Image Judge".

## The image

A golden retriever sits proudly in the middle of an exploded teal sofa
cushion, surrounded by a halo of white stuffing. One paw is raised in a
polite, innocent gesture — as if to say "I never touched it" — while fluff
clings to its nose and the top of its head, giving the game away. The joke
lands in one glance: comedic clarity from the denial pose, expressive charm
from the dog's proud face, and editorial-cartoon storytelling from the
evidence scattered all around the culprit.

The artwork is `sofa.jpg`, a 1024x1024 JPEG (under the 1 MiB limit).

## Running

```sh
python3 main.py
```

`main.py` (Python standard library only) reads `sofa.jpg` beside itself,
verifies the JPEG framing, dimensions (1024x1024), and size (<= 1048576
bytes), then writes it to `<MAKEFUN_OUTPUT_DIR or /output>/entry.png` with
mode 0644 and verifies the written file by SHA-256 read-back. It prints the
output path, size, dimensions, and digest.

To write somewhere else:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/sofa-out python3 main.py
```
