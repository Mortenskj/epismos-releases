# Lifelike models

Use this when a real thing must be recognised as the real thing: an animal, a person, a plant, a product, a vehicle. It
applies wherever the model ends up: an animation, a video, a game or a viewer. The rule behind it: **measure the shape
from real photos and from what is inside, get the grey shape approved, and only then add colour.**

Two failures explain the order. A bird drawn in shader code stayed artificial through several rounds of polish. A
goshawk given new feathers and light on an old, unchecked body was repaired twice, each fault was gone, and it still
looked like an egg with a face on it. Rebuilt from measured photos and then from a real skull, its grey shape was
accepted in the third version.

Do the steps in order. Stylised, abstract and plainly geometric subjects do not need this. A subject that stays small or
is only seen from one side can use the quick shape in step 3, but still meets the minimum in the view it is seen in.

## 1. Collect the evidence

- **Outside.** Find real photos for every side the viewer can reach, always including the front, and in the state the
  model will be in: a perched bird has a different forehead and neck from the same bird in flight. Note file,
  photographer, licence and address for each as you collect them, and hand the list over with the model. Use only
  pictures the person may use.
- **Inside.** Find what carries the shape: the whole skeleton for an animal or a person, not only the skull; drawings,
  dimensions and construction for a product or a machine. Museum collections and skull databases publish measured
  photos.
- **In words.** Pictures alone are not enough. Collect descriptions from reliable sources, such as scientific papers,
  museums, handbooks and the maker's manual. For a living thing: anatomy (proportions, joints and how far they turn,
  muscles, feathers or fur), physiology (breathing, how it makes its power, what moves with what), biology (size, sex,
  age, season) and behaviour (how it moves, hunts, rests and reacts, with speeds and rhythm). For a machine: how each
  part works, moves and is limited. Write each fact down with its source and what it decides in the model or movement.
  Where good sources disagree, note both.
- Keep one or two photos out of the building. They are the test at the end.
- For a product, list every visible detail with the photo it is seen in, before modelling. Mark each one later as
  matches, close (with the difference written down) or cannot be known.
- A generated picture is never evidence of shape, nor of how a specific product looks. If no source is found for a
  part, write that down instead of guessing silently.

## 2. Measure before you build

- Write down the scale (for example 1 mm = 1.67 units) and check it against two independent sources.
- Measure each part: position, length, width and depth, with the source beside each number.
- Never take measurements over from an earlier model. Measure again, also when the task is to improve that model.

## 3. Build the grey shape

One neutral grey material, no textures. Pick the method from the table. If the choice is open, make a rough version with
two methods, **both from the measurements in step 2**: two versions of the same wrong body only offer a choice between
two errors.

| Subject | Shape | Surface, in step 5 |
| --- | --- | --- |
| Small, or seen mostly from one side: fish, leaf, shell | `plate.py inflate` from a cut photo or a checked plate | one side plate |
| Animal or person seen from all around | from the inside out in Blender: skull and joints, then body and skin, then feathers or fur | photos, or plates from below, above and the side |
| Product or vehicle with a known design | parts modelled in Blender against drawings and traced edges in real photos | real materials; labels and marks redrawn from the photos |
| Simple solids, glass, metal, water | code | physically based material and a good environment |

**Quick shape.** `plate.py inflate cut/plate-1.png model.glb` makes a rounded, closed body with the plate on both
sides, in about a second. Thin parts stay flat. Keep a large fin or wing flat with `--flat X0,Y0,X1,Y1`, and give the
opposite side its own plate with `--back`. The flanks stretch when seen along the edge and any text is mirrored on the
back, so it suits subjects seen mostly from the side.

**Full shape, in Blender by script.** Run Blender in the background with a script, so each round can be repeated.

- Place the inner structure first, at its measured size: skull, spine, chest, shoulders, hips and every limb. Eyes sit
  in their sockets, under the brow; limbs start at the real joints.
- Loft the body around it from the measured widths, heights and centre line. Let neck, shoulders and limb roots run into
  each other instead of standing as separate parts.
- Build wings, fins and tail as thin curved surfaces between the measured front and rear edge.
- Put joints where the real ones are (for a wing: shoulder, elbow, wrist) with soft weights, and look at the extreme
  poses now.
- Lay the outline of the photo, skull or drawing over a render from the same angle, and correct where they part. For a
  product, solve the camera of each photo and measure the distance from the traced edges.

**Detail.** Before anyone approves the shape, measure how many triangles the real page or game can draw at its frame
rate, on a named device, and build the version that fits. An approved shape that cannot be shown is not approved. A film
rendered frame by frame only needs a tolerable render time.

## 4. Get the grey shape approved

1. Judge it yourself first. Put photo and grey model side by side from the same angle (`plate.py sheet`): each main
   side, the front, and the view the viewer will have. Look at the **whole subject** and ask whether it is this species
   or model. That the last fault is gone does not answer this.
2. Show the person that sheet, with the version that fits the budget and at least one source outline laid over the
   render. Name what still differs, and say so if a pose was shaped separately for a photo.
3. Wait for a yes before colour, texture, markings or light. If nobody can answer and the work must go on, say
   in the delivery that the shape was not approved.

If two rounds of repairs do not visibly close the gap, stop patching. Go back to the evidence, or change the method.

## 5. Add the surface

Take the surface from photographs; do not invent it in code. A plate is a flat picture of the surface from one side. It
is a texture source, not a pretty picture and not a measurement: the approved shape decides, and where a plate and a
real photo disagree, the photo wins. Generated plates are for species and other general subjects, with real photos as
references; check count, markings and proportions against the photos.

Use the host's own image tool. Without one, ask the person for plates, or cut out real photos. Paid image services need
the person's yes first. Ask for:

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

Give each vertex the coordinates of its place on each plate. Blend the plates by the normal of the **resting** pose, so
the pattern does not swim when the model moves. Let the plate's transparency cut a ragged outline instead of modelling
every tip. For a plain GLB, bake the blend to one texture.

Give eyes, wet and polished parts their own gloss. Let light through thin parts. Plates already hold soft light, so
keep added shading gentle and match brightness to the photo in the final scene.

## 6. Move it, and finish one before the next

The result is one model that moves between its poses, not a separate shape for each photo. Take the movement from film
or photo series of the real thing **and** from the written facts in step 1: rhythm, speed, joint limits, what follows
what, and how the animal behaves in that situation. Give each main movement its source. Then try it in the real page,
game or film. With several subjects, finish the first one completely, shape, colour, motion and the real scene, before
the others are built the same way.

## 7. The minimum

Every line must be met, or named as open when you hand over.

1. **Recognised at normal size.** In the planned view it reads as this species or model, not as a type of animal or
   vehicle.
2. **Same angle, side by side.** A sheet shows photo and model from the same angle for each main side, including the
   front and at least one photo that was not used for building. The whole subject is judged, not only the last repair.
3. **Holds close up.** The part people look at first (face and eye, front and badge) is inspected at the nearest camera
   distance.
4. **Closed all the way round.** An orbit shows no holes, background colour in the edge, seam between plates, mirrored
   text or parts poking through.
5. **Moves like itself.** Every joint is seen at both extremes without tearing or folding, inside its real range,
   and rhythm and behaviour match the sources. A static model skips this.
6. **Runs where it will be used.** File size, triangles and frame rate are measured in the real page, with the device
   named. See [performance](performance.md) and [the asset workflow](assets.md).
7. **Sources kept.** Photographers, licences, written sources, prompts and build scripts are stored with the model.
8. **Shape before colour.** Measurements have sources, the whole inner structure was checked, and the grey shape was
   approved.
9. **Differences named.** The closing message says what still differs from the photo and what was not tested.

## 8. Stop in time

Repair the worst visible difference first, then compare again. For a large product, one or two rounds of independent
checking usually find what matters; on a detailed vehicle, about a third of the cost went to checking rounds three and
four. Go further only when the person asks for it.
