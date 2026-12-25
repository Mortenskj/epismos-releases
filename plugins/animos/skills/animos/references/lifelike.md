# Lifelike models

Use this when a real thing must be recognised as the real thing: an animal, a plant, a product, a vehicle. The rule
behind it: **take the surface from photographs and measure the shape from them; do not invent either in code.** A bird
drawn in shader code went through several rounds of polish and still looked artificial. Rebuilt from photographic plates
it was clearly better in its first round.

Stylised, abstract and plainly geometric subjects do not need this.

## 1. Try two methods before polishing one

Make a rough version with two different methods from the table, at the size and angle the viewer will see, and put both
beside a photo (`plate.py sheet`). Show that sheet to the person before spending effort on detail. If two rounds of
repairs on the chosen method do not visibly close the gap, change the method instead of starting a third round.

| Subject | Shape | Surface |
| --- | --- | --- |
| Seen mostly from one side: fish, leaf, shell | `plate.py inflate` | one side plate |
| Animal seen from all around | lofted body and separate limbs in Blender, measured from the plates | plates from below, above and the side |
| Product or vehicle with a known design | parts modelled in Blender against traced edges in real photos | real materials; labels and marks redrawn from the photos |
| Simple solids, glass, metal, water | code | physically based material and a good environment |

## 2. Collect the evidence

- Find photos for every side the viewer can reach. Note file, photographer, licence and address for each as you collect
  them, and hand the list over with the model. Use only pictures the person may use.
- Keep one or two photos out of the building. They are the test at the end.
- For a product, list every visible detail with the photo it is seen in, before modelling. Mark each one later as
  matches, close (with the difference written down) or cannot be known.
- A generated picture is never evidence of how a specific product looks. Use generated plates for species and other
  general subjects, with real photos as references, and check them against the photos: count, markings, proportions.

## 3. Make plates

A plate is a texture source, not a pretty picture. Use the host's own image tool. Without one, ask the person for
plates, or cut out real photos. Paid image services need the person's yes first. Ask for:

- exactly from one side (below, above, left), orthographic, symmetrical where the subject is;
- a completely flat pure green `#00FF00` background with no shadow, or blue `#0000FF` for a green subject;
- soft even light from all sides, no sunlight, neutral colours, real surface detail, sharp;
- the whole subject inside the picture with a margin, filling about 94 percent of the width;
- the pose the model needs at rest, and nothing covering a part you must texture. For a side plate of a bird, ask for
  the body without wings.

Make the second plate **from the first one**: "keep the outline, size, position and every tip in exactly the same
place". Then the plates share an outline and the seams meet. Name the known weak spots in the prompt, for example "a
broad, rounded head, not a pointed cone". Look at each plate beside its photo before you use it.

```sh
python3 scripts/photo-model/plate.py cut plate.png cut/ --expect 1
```

This removes the background and its colour cast, carries the surface colour out under the edge and writes the outline
per row and column as JSON. It stops if the background is not flat or the number of subjects is wrong. Look at the
cut on a neutral background: a see-through red or orange edge on green can keep a lime tint, because it cannot be told
from the background. Then repair that edge, or ask for a plate where it is solid.

## 4. Build the shape from the measurements

**Quick shape.** `plate.py inflate cut/plate-1.png model.glb` makes a rounded, closed body with the plate on both
sides, in about a second. Thin parts stay flat. Keep a large fin or wing flat with `--flat X0,Y0,X1,Y1`, and give the
opposite side its own plate with `--back`. The flanks stretch when seen along the edge and any text is mirrored on the
back, so it suits subjects seen mostly from the side, and it serves as one of the two trials.

**Full shape, in Blender by script.** Run Blender in the background with a script, so each round can be repeated.

- Loft the body: width from the plate seen from above, height and centre line from the side plate.
- Build wings, fins and tail as thin curved surfaces between the measured front and rear edge. Let the plate's
  transparency cut the ragged outline instead of modelling every tip.
- Give each vertex the coordinates of its place on each plate. Blend the plates by the normal of the **resting** pose,
  so the pattern does not swim when the model moves. For a plain GLB, bake the blend to one texture.
- Put joints where the real ones are (for a wing: shoulder, elbow, wrist) with soft weights, and look at the extreme
  poses before texturing.
- For a product, solve the camera of each photo, render from it, and measure the distance from the traced edges.

Give eyes, wet and polished parts their own gloss. Let light through thin parts. Plates already hold soft light, so
keep added shading gentle and match brightness to the photo in the final scene.

## 5. The minimum

Every line must be met, or named as open when you hand over.

1. **Recognised at normal size.** In the planned view it reads as this species or model, not as a type of animal or
   vehicle.
2. **Same angle, side by side.** A sheet shows photo and model from the same angle for each main side, including at
   least one photo that was not used for building.
3. **Holds close up.** The part people look at first (face and eye, front and badge) is inspected at the nearest camera
   distance.
4. **Closed all the way round.** An orbit shows no holes, background colour in the edge, seam between plates, mirrored
   text or parts poking through.
5. **Moves like itself.** Every joint is seen at both extremes without tearing or folding. A static model skips this.
6. **Runs where it will be used.** File size, triangles and frame rate are measured in the real page, with the device
   named. See [performance](performance.md) and [the asset workflow](assets.md).
7. **Sources kept.** Photographers, licences, prompts and build scripts are stored with the model.
8. **Differences named.** The closing message says what still differs from the photo and what was not tested.

## 6. Stop in time

Repair the worst visible difference first, then compare again. For a large product, one or two rounds of independent
checking usually find what matters; on a detailed vehicle, about a third of the cost went to checking rounds three and
four. Go further only when the person asks for it.
