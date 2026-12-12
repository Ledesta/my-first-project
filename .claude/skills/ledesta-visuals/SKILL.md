---
name: ledesta-visuals
description: Produce, export, check and publish a Ledesta Visuals episode (Dereje Desta's no-narration show of original Amharic cartoons and poems, opening with the OUR GUY cartoon and closing with the Ledesta logo and piano card). Use when asked to make a new Ledesta Visuals episode, change an episode's cartoon order or music, re-export the 4K / 1080p / share / vertical versions, verify the Amharic text survived encoding, or hand an episode to Muse AI, YouTube or the website.
---

# Ledesta Visuals: episode workflow

## Non-negotiable rules (from Dereje)

1. **Amharic is sacred.** Keep the original Amharic text, wording, spelling, punctuation, fonts and layout exactly as provided. Use the original cartoon files directly; never regenerate, retype, translate or "fix" Amharic. Animate elements separately if needed, never the text. Verify every cartoon against its original before delivering (see Checks).
2. **Ask before spending credits.** Quote the cost first (ElevenLabs tools take `estimate_only: true`, which is free) and generate only after Dereje approves.
3. **Never join or edit videos inside ElevenLabs.** Assemble locally with these scripts and ffmpeg.
4. **Text on screen is set by script**, never drawn by an image model.
5. **The closing uses the real logo and the real piano photo**, never generated replacements.
6. **Don't generate anything new until Dereje approves the concept and the cost.**

## Episode format (1920×1080, 30 fps, premium and minimal)

| Part | Length | Picture | Sound |
|---|---|---|---|
| Opening | 17.1 s | OUR GUY "The Late Arrival" (`late_arrival_v2.py`, cut-out poses P1–P10 plus sandal) | `audio/happy-bridge.mp3` |
| Cartoons | 95 s | Six original cartoons shown 1:1, never scaled, joined by 0.8 s dissolves | Show music bed (default: ElevenLabs option 2) |
| Closing | 14 s | Wordmark card, then the piano photo with "Written and Produced by / Dereje Desta", then the round ለ logo with "Ledesta.com" | `audio/intro.mp3` (LD Intro) |

Episode 1 order and hold times are in `scripts/build_ep1.py`: `CARTOONS = [('c01',12),('c06',20),('c20',15),('c03',13),('c12',22),('c08',13)]` (No. 1, No. 6 Selfie, No. 20, No. 3, No. 12, No. 8). For a new episode, copy `build_ep1.py`, change `CARTOONS` (the holds must add up to 95 s, or change `MAIN`), and set `LEDESTA_EP`.

## Workspace layout (`$LEDESTA_WORK`, default `/tmp/ledesta-work`)

```
anim/cut/P1.png … P10.png, sandal   OUR GUY cut-outs      (Drive: "OUR GUY · Animation library" cut-out zips)
fonts/CG.ttf, CGi.ttf               Cormorant Garamond    (github.com/google/fonts, ofl/cormorantgaramond)
audio/happy-bridge.mp3, intro.mp3   opening/closing music (Dereje's originals)
audio/show-music_option-2.wav       cartoon bed           (Drive: Publishing Kit / Ledesta-show-music_option-2.mp3,
                                                            prepared at -12 LUFS, 48 kHz; override with LEDESTA_MUSIC)
<episode>/src/cNN.png               16:9 cartoon originals, 1920×1080
<episode>/src/vNN.png               4:5 originals, 1080×1350 (for the vertical version)
<episode>/src/logo_wordmark.png, logo_round_la.png, piano.jpg
```

To prepare a new music bed at the right level, use the same two-pass loudnorm the scripts use: 95 s, `I=-12:TP=-1.5:LRA=11`, `linear=true`, 48 kHz, 24-bit WAV.

## Build and export

```bash
export LEDESTA_WORK=/path/to/workspace LEDESTA_EP=ep1
S=.claude/skills/ledesta-visuals/scripts
python3 $S/export_ep1.py stills     # vertical check stills -> $LEDESTA_EP/work/v_*.png (look at them)
python3 $S/export_ep1.py masters    # lossless picture masters (libx264rgb qp 0) and the audio master
python3 $S/export_ep1.py encode     # the four deliverables, thumbnail and cover -> $LEDESTA_EP/deliverables/
python3 $S/verify_ep1.py            # checks (below)
```

The 4K encode takes several minutes, so run `encode` in the background. Every deliverable is encoded from the same lossless master, so there's no generation loss between versions.

| Deliverable | Picture | Encode | Use |
|---|---|---|---|
| `_4K-Master_YouTube.mp4` (~127 MB) | 3840×2160, exact 2× nearest-neighbour doubling | crf 12, slow, level 5.1, AAC 320k | YouTube main video, archive |
| `_1080p_Social.mp4` (~44 MB) | 1920×1080, 1:1 | crf 15, maxrate 16M, AAC 256k | Facebook, Instagram feed, Telegram channel, website |
| `_1080p_Share-Compressed.mp4` (~26 MB) | 1920×1080, 1:1 | crf 21, veryslow, maxrate 5M, AAC 160k | WhatsApp (send as Document), Telegram chats, email |
| `_Vertical-9x16_Shorts-Reels.mp4` (~33 MB) | 1080×1920; the 4:5 originals pasted 1:1 at y=285 on edge-colour fill; the opening reframed by a virtual camera | crf 15, AAC 256k | YouTube Shorts, Instagram and Facebook Reels |

All four are H.264 High, yuv420p, BT.709-tagged, keyframe every 2 s, closed GOP, +faststart, AAC 48 kHz, with title/artist/comment metadata.

## Checks (must all pass before delivery)

- `verify_ep1.py`: for every file, the format, loudness and true peak, plus the PSNR of each cartoon's mid-hold frame against its original (vertical files against the 4:5 originals). **Pass: worst cartoon ≥ 38 dB.** Episode 1 scored 41–46 dB.
- Zoom into the densest Amharic block (No. 12) in the Share version and the vertical version, and compare it with the original by eye: no missing, altered or blurred characters.
- Audio: true peak ≤ −1 dBTP, no clipping. Look at a spectrogram for clicks or handling noise in any new music.
- After any music change, cross-correlate a 10 s slice of the final file against the intended bed (it should be about 1.0) and against the old bed (about 0), to prove the right music is in the file.

## Music and copyright

- The first upload's bed ("rumble_M14K1LSO") matched "Part Of You" (Cavalli Di Blasi) in Content ID. The claim cut earnings on the main video and **blocked the Short worldwide**, because claimed music in a Short over 60 s gets it blocked. Never use that track.
- The standard bed is now ElevenLabs music option 2 (eleven_music_v2_5, 4 takes cost about 3,280 credits at the time; flow `90NFuB8xNnu7D9ysyGWT`). Commercial use needs a paid ElevenLabs plan. Before uploading, check that no vocals slipped in.
- Dereje's own piano recordings (Drive folder "PIANO") are a free alternative. The 2021 file holds two pieces: D♭ major (0:00–2:11) and A minor (3:30–end). Splice only within one piece, on onsets matched by chroma and loudness, and avoid the noise at about 2:08.

## Delivery and publishing

- **Files over about 7 MB can't go to Drive** through the connector, and downloads from Drive are capped at 10 MB. Send big files to Dereje with SendUserFile.
- **To give large files to Muse AI without Dereje downloading them:** commit them under `transfer/` via Git LFS to the session's branch of `Ledesta/my-first-project` (a public repo). Send the `media.githubusercontent.com/media/Ledesta/my-first-project/<branch>/transfer/<file>` links. Remove the files once Muse confirms the download. The LFS push needs a session environment that allows `lfs.github.com` and `github-cloud.githubusercontent.com`; the personal environment "my-first-project" has both. This is a public link, so get Dereje's OK first, and never open a PR for transfer commits.
- **Muse AI** handles YouTube uploads. Its instruction docs live in Drive under "Ledesta Visuals – Ep01 Publishing Kit" ("Muse AI – YouTube posting instructions", "Muse AI – Replace Ep01 videos with the new music"). Copy that pattern for each episode: upload as Private, wait for 4K processing, confirm **no copyright claim**, then go Public. Start the end screen over the dark logo card only (2:01–2:06). The category is Film & Animation, the language Amharic, the playlist "Ledesta Visuals".
- **Website:** posts go on derejedesta.com (the `derejedesta_com` connector; ledesta.com isn't connected). Follow the "ፈቀቅ | Step Aside" post: a YouTube embed block, an intro paragraph, the chapter list, the credit line, and the Amharic subscribe line copied exactly from the existing post. Create posts as drafts, re-read them to confirm the Amharic matches character for character, and publish only when Dereje asks.
