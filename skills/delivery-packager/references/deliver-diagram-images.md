# Delivering diagram / chart images (SVG → PNG → chat)

Recipe for turning a generated SVG diagram into a PNG the user can actually view, and delivering it into the chat.

## Export SVG → PNG (with CJK text)

1. Check for a converter: `which rsvg-convert inkscape cairosvg resvg`. On a bare box only `ffmpeg` + `Pillow` may exist — **neither renders SVG** (ffmpeg rasterizes without text shaping; Pillow has no SVG loader).
2. Install cairosvg (needs system `libcairo`): `pip install cairosvg`.
3. Export at 2x for crispness:
   ```python
   import cairosvg
   cairosvg.svg2png(url='in.svg', write_to='out.png',
                    output_width=2800, output_height=3000,
                    background_color='white')
   ```
4. **Set a CJK font in the SVG itself** — cairosvg does NOT fall back to a Chinese font. If the SVG says `font-family="system-ui,...sans-serif"`, every CJK glyph renders as a tofu box (□). Patch the root font-family to an installed CJK face first:
   ```bash
   fc-list :lang=zh   # confirm an installed CJK font, e.g. Noto Sans CJK SC / WenQuanYi Zen Hei
   sed 's/font-family="system-ui[^"]*"/font-family="Noto Sans CJK SC, WenQuanYi Zen Hei, sans-serif"/' in.svg > in-cjk.svg
   ```
5. **Detect the tofu failure by file size, not by eye**: a size jump of ~2x after re-export with the CJK font confirms the glyphs actually rendered (tofu boxes compress far smaller). Still verify readability once with vision_analyze before sending.

## Delivering into the chat

- **`MEDIA:` must appear in the assistant reply BODY, not inside a `terminal` command.** Echoing `echo "MEDIA:/path"` through the terminal only prints the string as tool output — nothing is sent. Write `MEDIA:/absolute/path.png` on its own line in the reply text.
- Send PNG/JPG/WebP as photos natively; verify the file exists and is a real raster (`file out.png`) before claiming it was delivered.
- Keep the SVG alongside the PNG when the user may want to re-edit; name them so the pair is obvious.
