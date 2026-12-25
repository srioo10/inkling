# inkling

**This is part of [gambit](https://github.com/srioo10/gambit) now.** Use that one, this repo stays as it was.

In a CTF I scribble boxes and arrows on my iPad. inkling turns that mess into an Obsidian note with a proper flowchart, and puts what I already know under every step.

**I draw this:**

![A rough drawing of a forensics puzzle, one idea crossed out, two with question marks](docs/drawing.png)

**About 20 seconds later it's this:**

```mermaid
flowchart LR
  s0["usb.img"] --> s1["mount it"]
  s1 --x s2["nothing there"]:::dead
  s0 -.-> s3["ext4 - deleted files?"]:::try
  s3 --> s4["carve jpgs"]
  s4 --> s5["flag in one of them"]:::worked
  s4 -.-> s6["check photo metadata ?"]:::try
  s3 -.-> m0["ext4's journal"]:::missed
  classDef missed fill:#ede4ff,color:#4c1d95,stroke:#7c3aed,stroke-dasharray:4
  classDef worked fill:#1f7a4d,color:#fff,stroke:#14532d
  classDef dead fill:#e5e5e5,color:#888,stroke:#bbb,stroke-dasharray:4
  classDef try fill:#fff3c4,color:#5c4400,stroke:#d9a400,stroke-width:2px
```

Green worked, grey is a dead end, yellow I still have to try. **Purple is something I didn't draw**, but wrote about in an older writeup.

## What's under each step

- **My older notes and writeups** about the same trick, with a line on why they fit.
- **The commands I used back then**, copied from those notes. It never makes up commands.
- **A page to read or practise on**, from a fixed list of good ones.
- **A box to tick if it worked.** Notes that helped come first next time.

## Use it

```
./inkling.py read drawing.png
./inkling.py watch
```

`watch` reads every drawing or PDF that lands in one folder, so I export a page on the iPad and the note shows up. Set `INKLING_VAULT` to your Obsidian vault and `INKLING_INBOX` to that folder.

It needs Python 3.10, ImageMagick, `pdftoppm` and Claude Code.

## Good to know

- The drawing and short pieces of the notes that might fit are sent to Claude, through your own Claude Code. The search itself runs on the laptop.
- If you change a note, it never writes over it.
- So far I've only tried it on test drawings like the one above, not on a real CTF page.
- Check if your CTF allows AI help before you use it.
