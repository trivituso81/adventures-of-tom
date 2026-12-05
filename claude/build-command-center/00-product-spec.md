# Build Command Center: product spec v1.0 (canonical, from Tom via ChatGPT, 2026-12-04)

This file is the one copy of the design requirements. Packages reference it by section name and never copy it.
Tom approved implementing it in the repo on 2026-12-04 ("i approve full repo access for you to assess and being implementing anything related to this").
Where this spec and the repo's older builds-plan.md disagree, this spec wins for what the screen shows; the plan's data rules (section 4 there) still hold.

# BUILD COMMAND CENTER: PRODUCT SPEC v1.0

## Objective

Transform the existing Builds modal from a chronological activity log into a real-time game development command center. Preserve existing functionality, data, release history and Kanban integrations.

## UX principles

- Live deployment and locally running build must be immediately identifiable.
- Surface actionable information before historical activity.
- Minimize navigation, scrolling and manual refresh.
- Preserve the game's dark RPG-inspired aesthetic.
- Separate build lifecycle, deployment status and testing status.

## Navigation

Replace Recent / In the works / Archive with:

- Overview: default landing page.
- Pipeline: queued, building, publishing, failed/blocked.
- My Tests: actionable testing, approvals and input requests.
- History: unified recent and archived builds.

Global search and filters available across all views.

## Persistent header

- Authoritative live build ID.
- Current device build ID.
- Explicit up-to-date / update available / unknown status.
- Live synchronization status and last successful sync.
- Manual refresh fallback.
- Explicit game update action when applicable.
- Never infer deployment status solely from build creation or device version.

## Synchronization

- Prefer existing real-time infrastructure, SSE or WebSockets.
- Target 1 to 2 s status propagation where supported.
- Fallback polling every 5 to 10 s while open.
- Immediately synchronize on reopening or foregrounding.
- Preserve scroll position, filters, expanded sections and selected records.
- Reconnect automatically; display stale/offline state honestly.
- Briefly highlight changed records.
- Refreshing metadata must never automatically reload the game or interrupt gameplay.

## Overview

Display in priority order:

1. Persistent live/device status.
2. Needs your attention: three highest-priority actionable items and total count.
3. Pipeline summary: building, queued, publishing.
4. Active build list.
5. Latest release activity.

Primary row content: concise human-readable change title.
Secondary: build ID, theme, timestamp and relevant status.
Provide direct access to related Kanban cards.

## Pipeline

- Distinct queued, building, publishing, failed/blocked sections.
- Accurate, explicitly scoped counts.
- Show elapsed time, build stage and failure reasons if available.
- No fabricated progress percentages.
- Expandable queues.
- Direct Kanban navigation.

## My Tests

- Actionable inbox rather than chronological build list.
- Distinguish gameplay tests, visual reviews, asset requests, approvals and other input.
- Group by feature/card where appropriate.
- Identify latest applicable test target; retain historical outcomes.
- Do not automatically discard valid outstanding tests.
- Display acceptance criteria when available.
- Support relevant test/upload/input actions, pass and request changes.
- Synchronize results with associated Kanban cards using existing workflows.

## History

- Combine recent and archive.
- Retain chronological grouping, housekeeping controls and complete records.
- Search build IDs, descriptions, themes and related cards.
- Filter by date, theme, deployment status and test status.
- Clearly identify the currently live and locally running builds.
- Expand older dates/months on demand.

## Build details

Desktop: contextual side panel.
Mobile: dedicated full-screen detail view.
Include build ID/copy, timestamps, lifecycle, deployment status, test status, release notes, related card, applicable acceptance criteria and actions.

## Visual system

- Canvas: #10151E
- Surface: #1B222E
- Gold accent: #C5A96B
- Primary text: #F0F1F4
- Live/success: #69D5A0
- Building: #E4C779
- Action required: #E6A16D
- Failed: #EA7D7D
- Serif headings, readable sans-serif body, monospace build IDs.
- Restrained borders, clear hierarchy, compact rows.
- Status conveyed by text/icon as well as color.
- Minimum 44px touch targets.
- Responsive layout; avoid nested modals.

## Implementation sequence

P0: Live/device visibility and synchronization.
P1: Overview, navigation and shared components.
P2: Pipeline and testing inbox.
P3: History and build details.
P4: Responsive polish and regression testing.

## Constraints

Reuse existing architecture, components, data and conventions wherever practical. No unnecessary framework changes, destructive migrations, duplicated sources of truth or unrelated refactoring. Preserve all existing capabilities.

## Acceptance criteria

- Live and device versions visible without navigation.
- Deployment status verified against authoritative data.
- Build changes appear automatically without game reload.
- Offline and reconnect states work.
- Active development visible on Overview.
- Test actions accessible in one tap from Overview.
- Related Kanban cards accessible directly.
- Counts reconcile with their defined scopes.
- Search works across history.
- Existing build records, release notes and test outcomes retained.
- Mobile and desktop layouts function correctly.
- Existing gameplay, save, approval and deployment workflows remain unaffected.
