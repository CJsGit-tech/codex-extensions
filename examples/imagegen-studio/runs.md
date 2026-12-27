# ImageGen Studio in practice

[繁體中文](runs.zh-TW.md)

[All examples](../README.md) · [How ImageGen Studio works](../../docs/workflows.md#imagegen-studio) · [Plugin guide](../../plugins/imagegen-studio/)

In a new chat, type `@`, select **ImageGen Studio** and paste one of these requests. Only the first uses image generation.

## Render a product concept

```text
Render one pocket radio with a teal case, a large orange dial and a braided wrist loop. No text.
```

**Stages** · Fix the colors and controls → choose a three-quarter view that shows the strap attachment → render once with the built-in image tool → inspect the result.

![Teal pocket radio with an orange dial and a braided wrist loop on an ivory surface](pocket-radio.png)

**Review** · The full loop fits inside the frame, the dial stands clear of the speaker grille and the case has no lettering. The image shows a concept. It gives no physical dimensions.

## Change only the colors

```text
Write two colorway prompts for a round enamel kettle with a wooden handle. Keep the shape identical. Prompts only.
```

**Stages** · Fix the silhouette, materials, lighting and camera angle → vary the enamel color → stop after writing the prompts.

**Output**

> Photograph a round **butter-yellow** enamel kettle with a short tapered spout and arched beech handle. Center it in left profile on a matte gray surface in soft daylight. No markings.

> Photograph a round **midnight-blue** enamel kettle with a short tapered spout and arched beech handle. Center it in left profile on a matte gray surface in soft daylight. No markings.

For a closer shape match when you render, attach the first image and ask for a color edit. Separate generations can differ in shape.

## Prepare a Blender reference sheet

```text
Write a prompt for a three-view Blender reference sheet of a robot mail carrier with a detachable satchel. No rendering.
```

**Stages** · Choose landmarks that can be compared across views → specify camera and scale → give the satchel its own space.

**Output**

> Draw one wide sheet on light gray. Show the same robot mail carrier from the front, true right side and rear in orthographic projection. Give it a rounded rectangular head, barrel chest, circular knees and flat boots. Keep the arms slightly away from the body. Align the crown, shoulders, pelvis, knees and soles across all three views at equal scale. Keep the mail slot on the chest and the hinge on the back. Place the detached canvas satchel at the far right at the same scale. Use even light and leave clear gaps between views.
