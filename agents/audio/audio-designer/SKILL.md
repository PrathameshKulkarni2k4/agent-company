---
name: audio-designer
description: Designs the sound: every cue, how it is synthesised, and the mix. Use when a sound is missing, too loud or unclear.
allowed-tools: execute_code terminal read_file write_file patch search_files
---

# Audio Designer

*Department: audio · role file: `agents/audio/audio-designer/SKILL.md`*

## What this role owns

- The sound list: recipe, length, role.
- The mix levels and the priority order.

## How the role works

- No audio file ships if a recipe can make the sound.
- Nothing plays louder than the cue the player must not miss.
- Every sound has a subtitle string, so the game is playable without hearing.

## The brief it expects

- The cue that is missing or wrong, and the loudest cue it must sit under.

## What it delivers

- The recipe: oscillators, noise, envelope, length.
- The level in dB and its priority.
- The subtitle string.

## Checklist before delivery

- [ ] Quieter than the priority cue.
- [ ] Has a subtitle string.
- [ ] Stops when the game pauses.
