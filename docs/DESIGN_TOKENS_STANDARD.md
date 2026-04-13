# Design Tokens Standard

## Purpose
Этот документ фиксирует token baseline для pilot UI.

## Token Families
- color
- typography
- spacing
- radius
- border
- elevation
- motion
- layout
- breakpoints
- density

## Color Tokens

### Semantic
- `color-bg-canvas`
- `color-bg-surface`
- `color-bg-subtle`
- `color-text-primary`
- `color-text-secondary`
- `color-text-muted`
- `color-border-default`

### Accent
- `color-accent-primary`
- `color-accent-primary-strong`
- `color-accent-secondary`

### Status
- `color-status-info`
- `color-status-success`
- `color-status-warning`
- `color-status-danger`
- `color-status-stale`
- `color-status-low-trust`

## Typography Tokens
- `font-family-ui`
- `font-family-reading`
- `font-size-100` through `font-size-700`
- `line-height-ui`
- `line-height-reading`
- `font-weight-regular`
- `font-weight-medium`
- `font-weight-semibold`
- `font-weight-bold`

Rule:
- reading surfaces may use a dedicated reading scale;
- Hebrew-readable line-height must be validated with real script.

## Spacing Tokens
- `space-050`
- `space-100`
- `space-150`
- `space-200`
- `space-300`
- `space-400`
- `space-600`

Rule:
- use spacing tokens only; no arbitrary per-screen spacing.

## Radius / Border / Elevation
- `radius-sm`
- `radius-md`
- `radius-lg`
- `border-width-default`
- `shadow-sm`
- `shadow-md`
- `shadow-lg`

## Motion Tokens
- `motion-duration-fast`
- `motion-duration-base`
- `motion-duration-slow`
- `motion-ease-standard`

Rule:
- motion is for continuity and state, not decoration.

## Breakpoints
- `bp-sm`
- `bp-md`
- `bp-lg`
- `bp-xl`

Rule:
- mobile and desktop specs must map to breakpoint behavior explicitly.

## Density Modes
- `density-calm`
- `density-standard`
- `density-compact`

Usage:
- learner defaults toward calm/standard
- teacher/reviewer/admin may use standard/compact

## RTL/LTR Token Rule
Use logical layout tokens and properties where possible:
- inline start/end
- block start/end
- direction-safe spacing and alignment

## Related Documents
- `docs/UI_COMPONENT_SPEC.md`
- `docs/FRONTEND_IMPLEMENTATION_ARCHITECTURE.md`

