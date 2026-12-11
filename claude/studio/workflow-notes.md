# Studio workflow notes

## Keyframe and prop pictures come from Gemini, never from fal (Tom, 2026-12-11 07:54 and 07:59)

Gemini generates 100% of all keyframes and prop stills. Claude never calls fal image generation (nano-banana-pro/edit or any other picture endpoint). Claude handles prep (720x1280 on #808080, alignment, `piccheck`), fal video bridges (minimax/h3-max/image-to-video), Bria matting and Battle 3 wiring. Free paste edits onto a picture Tom supplied stay allowed. This replaces the 12-08 CLAUDE.md line that made fal the paid route for a family move's pictures; fal video and Bria are unchanged. CLAUDE.md itself could not be edited from this session (the environment denies that path), so a session that can should copy this rule into it.
