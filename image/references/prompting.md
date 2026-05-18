# Prompting FLUX.2 [klein-9b] for production output

klein-9b is the cheapest tier and responds best to **concrete, specific, photographically literate** prompts. Generic prompts ("a happy chef cooking food") produce stock-photo slop. Specific prompts ("a private chef in chef whites plating sashimi on a wooden bali villa terrace at golden hour, shot on 50mm at f/2.0") produce production-grade results on the first try.

## The five-element prompt formula

Every prompt should contain at least four of these:

1. **Subject** — a specific noun, not a category. "wagyu beef tataki" beats "beef dish".
2. **Action / verb** — what is happening. "plating", "pouring", "cutting", "walking through".
3. **Environment** — where. "Bali villa terrace", "rice field at dawn", "open-plan kitchen".
4. **Light** — what the light is doing. "golden-hour side-lit", "soft north-window daylight", "candlelit close-up".
5. **Lens / camera language** — how it's captured. "50mm f/2.0, shallow depth of field", "35mm wide-angle environmental shot", "macro 90mm".

The `--style` preset already injects #4 and #5, so user prompts only need to specify subject + action + environment.

## Words that work

- **Light**: golden hour, north-window daylight, candlelit, side-lit, rim light, soft natural daylight, overcast diffuse light
- **Lens**: 35mm, 50mm, 85mm, macro, anamorphic, prime
- **Aperture / DOF**: shallow depth of field, f/2.0, f/1.4, sharp across the frame
- **Texture**: weathered teak, hand-cracked plaster, hammered brass, natural linen, wet stone, ceramic glaze
- **Mood**: editorial, intimate, candid, atmospheric, restrained, generous negative space
- **Composition**: rule-of-thirds, leading lines, asymmetric framing, centered subject, top-down 90°, three-quarter angle

## Words that produce slop

Avoid these — they push the model toward stock imagery:

- "beautiful", "stunning", "amazing", "perfect", "incredible"
- "high quality", "8k", "ultra-realistic", "photorealistic" (the model already knows)
- "professional photographer", "award-winning"
- "happy people smiling at the camera"
- "businessman in suit", "team meeting at laptop"
- Generic stock-photo emotional descriptors

## Subject-specific recipes

### Food photography (mychef.id, restaurants)
```
"a [DISH] [VERB e.g. being plated / steaming / poured]
 on a [SURFACE e.g. weathered teak board, white linen, slate slab],
 [ENVIRONMENT e.g. Bali villa kitchen pass / restaurant chef's table],
 [GARNISH/DETAIL e.g. micro herbs and a citrus oil drizzle]"
```
Use `--style food-photo --aspect 3:2` or `4:5`.

### Villa / property interior (reppo, real-estate)
```
"a [ROOM TYPE] in a [ARCHITECTURAL STYLE e.g. modern tropical, Joglo, brutalist concrete]
 Bali villa, [TIME OF DAY],
 [LIGHT SOURCE through specific window/aperture],
 [MATERIAL PALETTE: 3-4 materials],
 [FOCAL POINT e.g. infinity pool visible through bifold doors]"
```
Use `--style villa-interior --aspect 3:2` or `16:9`.

### Lifestyle / candid people
```
"a [PERSON DESCRIPTION] [ACTION] in [SPECIFIC ENVIRONMENT],
 candid, not looking at the camera,
 [CLOTHING PALETTE],
 [TIME / LIGHT]"
```
Use `--style lifestyle --aspect 3:2` or `4:5`.

### Editorial hero
```
"[SUBJECT] [ACTION] in [ENVIRONMENT],
 with generous negative space [DIRECTION],
 [MUTED PALETTE WORDS],
 fine-art editorial composition"
```
Use `--style editorial --aspect 16:9` or `1.91:1`.

## When the output looks AI-y

Symptoms: plastic skin, blurry hands, eight fingers, melted text, repeating patterns, surreal background objects.

Fixes:
1. Add specific physical detail to the part that broke. "weathered hands with a faint kitchen burn scar" forces realistic hand anatomy.
2. Lock to a tighter focal length. "macro 90mm, f/5.6, sharp" is harder for the model to fake than "wide shot of the whole kitchen".
3. Remove generic descriptors. "professional chef" → "a chef in plain white chef's coat with rolled sleeves".
4. Don't try to render readable text in-image. The model can't reliably do typography. Add text in code (overlay) or via post-processing.

## Reproducibility

Pass `--seed N` to lock a seed. Same prompt + same seed + same dimensions = identical image (deterministic). Useful for:

- A/B testing the prompt while holding composition constant.
- Generating a series at different aspects of the same scene.
- Regenerating an image after a content tweak without losing the established look.

Recommended seed convention per project:
- Hero images: seeds `1000-1099`
- About / story images: seeds `1100-1199`
- Blog post leads: seeds `1200-1299`
- Product / service tiles: seeds `1300-1399`
- OG / social previews: seeds `1400-1499`

Record the seed for each shipped image in the project asset manifest if you ever need to regenerate at a different size.
