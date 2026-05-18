# Style presets

Each `--style` preset appends a fixed visual-direction suffix to the prompt so a batch of images shares a coherent look. Pick **one preset per project surface** and reuse it; mixing styles on the same page looks like a stock-photo collage.

## Presets and when to use each

### `food-photo`
- **Use for**: menu items, plating shots, ingredient close-ups, chef-at-work, food-business hero images
- **Look**: 50mm lens at f/2.0, soft side daylight, shallow depth of field, slight steam motion blur, restaurant-grade plating, muted natural palette
- **Best aspect**: `3:2` or `4:5`
- **Avoid for**: lifestyle group shots, exteriors

### `villa-interior`
- **Use for**: villa/hotel rooms, real-estate hero images, lifestyle architecture
- **Look**: golden hour, low-angle sunlight, 35mm wide lens, balanced interior+exterior exposure, teak/stone/linen palette
- **Best aspect**: `3:2`, `16:9`, `21:9`
- **Avoid for**: products, headshots

### `lifestyle`
- **Use for**: people in real environments — guests dining, families relaxing, candid moments
- **Look**: editorial photojournalism, natural light, real candid expressions, slight film grain, muted color grade
- **Best aspect**: `3:2`, `4:5`
- **Avoid for**: any "stock smiling people on white background" look — that's the opposite of this preset

### `editorial`
- **Use for**: magazine-style hero images, premium-brand OG images, content-heavy article leads
- **Look**: muted desaturated palette, generous negative space, asymmetric framing, soft directional light
- **Best aspect**: `1.91:1` (OG), `16:9`, `3:2`
- **Avoid for**: product shots that need crisp focus everywhere

### `product`
- **Use for**: e-commerce product cards, packaging, isolated-on-white shots
- **Look**: studio lighting, off-white seamless background, hard sharp focus across the product, minimal shadow
- **Best aspect**: `1:1`
- **Avoid for**: context shots, lifestyle photography

### `hero`
- **Use for**: above-the-fold landing-page heroes that need to feel cinematic
- **Look**: anamorphic lens character, dramatic directional light, rich color grade, atmospheric depth
- **Best aspect**: `21:9` (ultrawide) or `16:9`
- **Avoid for**: anything that needs to render compactly on mobile (the wide aspect crops poorly)

### `real-estate`
- **Use for**: villa/property interior shots that need to look like a listing photo
- **Look**: leveled horizon + verticals, 16-24mm wide lens, balanced window-light HDR, magazine real-estate quality
- **Best aspect**: `3:2`, `16:9`
- **Avoid for**: macro/detail shots

### `documentary`
- **Use for**: trust-building images, behind-the-scenes content, "real people doing real work"
- **Look**: photojournalism style, natural mixed light, candid not posed, slight grain, honest non-stylized color
- **Best aspect**: `3:2`, `4:5`
- **Avoid for**: glossy aspirational content

## Picking the right preset by section

| Page section | Preset |
|---|---|
| Restaurant/food site hero | `food-photo` or `hero` |
| Villa/rental site hero | `villa-interior` or `hero` |
| Service business hero (chef, cleaning, repair) | `lifestyle` |
| Blog post lead | `editorial` |
| OG/social card | `editorial` or `food-photo` |
| Product grid | `product` |
| Testimonial / "about us" portraits | `documentary` |
| Mobile vertical (story / 9:16) | `lifestyle` |

## Project-level style locking

For sites that need a single coherent visual identity:

- Note the chosen preset in the project status file (e.g. `~/claude/context/projects/mychef-id/status.md`).
- All images for that project use that preset unless there's a specific section reason to switch.
- Lock a project-wide seed family (e.g. seeds 1000-1099 = mychef batch A, 1100-1199 = batch B) for reproducible regeneration.
