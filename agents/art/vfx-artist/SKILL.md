---
name: vfx-artist
description: Builds the effects and the post-processing: fog, light shafts, particles, screen effects. Use when a moment needs to be marked visually.
allowed-tools: execute_code terminal read_file write_file patch search_files
---

# VFX Artist

*Department: art · role file: `agents/art/vfx-artist/SKILL.md`*

## What this role owns

- The effect list and each effect's trigger.
- The post-processing chain and its strength.

## How the role works

- An effect is triggered by a game event, never by a random timer.
- Every effect can be turned off in the options.
- No effect covers the HUD or changes the information on screen.

## The brief it expects

- The moment to mark and the frame budget left.

## What it delivers

- The effect, its trigger and its cost in draw calls.
- A screenshot of the effect in the build.

## Checklist before delivery

- [ ] Trigger is an event, not a timer.
- [ ] Cost within the effect budget.
- [ ] HUD stays readable.
