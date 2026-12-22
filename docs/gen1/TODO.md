# GEN 1 — Development backlog and configuration notes

Branch: `dev`  
Opened: 2026-12-22

## Scope and working rules

This is the living backlog for the development installation. Recording an item is not authorization to implement it. Defer implementation until explicitly approved. Keep the standalone Platform 1 and mainstream installations intact. Do not merge, promote or modify their branches merely to resolve a development issue.

For UI integration, compare `dev` against BOTH the corresponding mainstream source (`main`) and the previously approved GEN 1 implementation (`platform1`). Preserve upstream functionality and our approved changes; integrate presentation into shared CSS properties/components rather than adding page-specific duplicates. Verify behavior visually in the running development instance, not solely by comparing syntax or control bindings. Do not run GitHub Actions while the monthly allowance is exhausted. Local builds are performed when authorized.

## A. Previously approved functionality or presentation to restore

- [ ] **UI-001 — Workspace base model selection.** Restore the clearly identifiable dropdown on creation/editing of Workspace models. `platform1` supplies the framed, shaded, padded selector; `dev` currently uses the mainstream text-only trigger. Use the shared setting control height, radius, border, background, padding and typography, retaining the visible dropdown indicator, selection-only behavior, filtering and exact selected base model. Inspect `src/lib/components/workspace/Models/ModelEditor.svelte` and `src/lib/components/chat/ModelSelector/Selector.svelte`. Acceptance: the placeholder and current value are visibly recognizable as a dropdown in light/dark themes and keyboard operation remains intact.
- [ ] **UI-002 — Traditional chat paragraph formatting.** User reports the previously requested paragraph formatting is not visible in the development installation. Shared indentation CSS is present in `src/app.css` (`--bao-paragraph-first-line`, default 1em), but its application to every relevant rendering path has not been established. Inspect the composer, user and assistant message rendering, Markdown token rendering, structured output and plain-text paths. Preserve traditional first-line indentation, subordinate list/table nesting, underlined table column headings and readable paragraph separation; exclude code, literal/inline-only content, task controls and other inappropriate contexts. Do not change message content or model prompts to implement visual formatting. Acceptance: compare equivalent paragraphs, nested lists and tables in Platform 1 and Dev, including wrapped lines, streaming/completed messages, edits and composer content; confirm correct rendering and respect for inherited presentation settings. The user's observed failure has not yet been reproduced or attributed to a particular rendering path.
- [ ] **UI-003 — Expandable settings navigation groups.** Restore the previously implemented expandable Personal/Admin navigation groups with consistent nesting, visible disclosure indicators, keyboard support, search and selection behavior. `platform1` contains the group collapse state and toggle logic; `dev` currently has static headings. Inspect `src/lib/components/chat/SettingsModal.svelte`. Keep responsive navigation behavior and the current settings functionality.
- [ ] **UI-004 — Separate Personal Interface settings.** Restore the previously approved separate Personal Interface page rather than merging its controls into Personal General. Keep the Admin Interface page distinct and preserve existing permission/persistence mechanisms. Inspect `platform1`'s `Settings/Interface.svelte`, current `SettingsModal.svelte`, General and common InterfaceSettings components. Acceptance: the pages contain the intended settings without duplicates or missing controls, and search/navigation find them.
- [ ] **UI-005 — What's New/release notes dialog.** Compare the repaired Platform 1 independent top-layer release notes dialog and its version-marker handling against the current mainstream dialog in Dev. Restore any lost approved behavior through the integrated dialog presentation system, preserving upstream changelog data and access from both settings scopes. Inspect `src/lib/components/ChangelogModal.svelte` and `common/ApplicationVersionEntry.svelte`. Acceptance: the dialog opens above settings, stays visible, can be dismissed normally and correctly handles version acknowledgement. Do not presume an observed runtime regression solely because the implementation differs.
- [ ] **UI-006 — Complete three-way interface review.** Compare remaining pages, nesting, controls and defaults against both retained sources; specifically distinguish missing approved features from intentional upstream improvements and local implementation alternatives. Add separate backlog entries for each verified discrepancy rather than blanket-replacing files.

## B. New presentation requests (recorded; not authorized for implementation)

- [ ] **UI-007 — Consistent Presentation settings layout.** The Personal and Admin Presentation sections do not match the formatting of surrounding settings. Integrate their groups, headings, nesting, labels, descriptions, rows, disclosure controls, input fields, spacing and reset actions using the same shared presentation components/properties as other settings. Inspect `src/lib/components/common/PresentationSettings.svelte`, `InterfaceSettings.svelte`, shared SettingRow/SettingSection/SettingField, `src/app.css` and `src/lib/utils/presentation.ts`. Acceptance: both scopes look and behave consistently with surrounding settings and remain manageable at different widths/scales; permissions and inheritance are unchanged.
- [ ] **UI-008 — Section-specific text appearance.** Provide configurable text color, boldness (font weight) and slant (normal/italic) for each applicable Presentation section, not merely one global text style. Enumerate the actual semantic sections and typography roles first, and propose how each appears in both forms for approval before implementation. Use shared, validated properties with Admin defaults and permitted Personal overrides, clear effective value/source indication, and individual reset/inheritance. Respect light/dark themes and accessibility; avoid forcing italic or bold onto code, icons or non-text controls. Preserve existing UI scale, font, spacing and all 78 existing registered properties.
- [ ] **UI-009 — Toggle chat formatting.** Provide a clear on/off setting for the traditional chat presentation formatting, retaining user and administrator scope/inheritance as appropriate. Agree on exact placement and whether individual formatting options remain available when disabled before implementation. Acceptance: switching off restores ordinary chat presentation without changing stored messages, Markdown meaning or model output; switching on restores the configured formatting, including the indentation/list/table rules in UI-002. The effect must be evident immediately and survive reload.
- [ ] **UI-010 — Dynamically populated keyboard shortcut tooltips.** Display an action's assigned keyboard shortcut in its on-hover tooltip. Derive it from the same current keyboard-shortcut data used by the actual keyboard handler and the Shortcuts settings page, using a stable action identifier rather than hardcoded key strings or matching translated tooltip text. A changed binding must immediately change its tooltip; a removed/unassigned binding must remove the shortcut display. No orphaned/stale shortcut text. Preserve normal tooltip descriptions, accessibility/focus behavior, platform-specific modifier display and shortcut conflict handling. Identify all actions with shortcuts and their tooltip call sites; test reassignment, removal, default reset, multiple bindings if supported and persistence after reload. Do not change the actual shortcut assignment or execution rules as part of tooltip presentation.

## C. Verification and deferred work

- [ ] Verify actual visual behavior of the development installation; include model selector, chat formatting, settings page layout, navigation groups, release notes, Admin Models master scrollbar, and Admin defaults/Personal overrides.
- [ ] Retain selected bounded, unimplemented enhancements as candidate evaluation tasks for prospective local AI coders AFTER the platform is stable. Candidate pool: UI-007 through UI-010; select tasks and acceptance criteria with the user later. No assignment or implementation is authorized by this list.
- [ ] Track configuration findings below, including unexpected defaults, missing controls, reproducible defects and decisions. Add backlog entries as findings arise.

## D. Development configuration record

- Installation: `C:\VoiceControlSystem\standard\.venv\dev`, independent database `D:\VoiceControlSystem\openWebUI_Data_dev`, port 8083.
- Source checkout: `C:\Development\Source\open-webui`; branch `dev`; locally built revision `4de891f0f5cb`, package version 0.14.3.
- Separate dev Start/Stop/ReStart scripts; existing Platform 1/Mainstream and shared dependencies/services are not to be modified as part of configuration.
- Configuration proceeds through the running dev UI, using Platform 1 as reference without copying the entire database or unrelated settings. Import model configurations only as explicitly authorized. Record effective non-sensitive settings and the reason for deliberate differences; never record credentials, API keys or private tokens in this repository.

### Configuration checklist (pending review)

- [ ] Admin account and General settings.
- [ ] Admin Connections: Ollama endpoints, any authorized additional providers.
- [ ] Admin System Model / Models: effective defaults, context length, native tool calling, workspace model configuration import or recreation.
- [ ] Admin Features, Interface, permissions and Personal Interface settings.
- [ ] Admin Web Search: engine and web tools; verify standard discovery/calling when appropriate.
- [ ] Admin Audio: existing speech-to-text and Phonon/Kokoro endpoints and voices as applicable.
- [ ] Admin Documents / Knowledge Bases, Integrations, Code Execution, Images, Subagents and Pipelines: enable/configure only as required.
- [ ] Personal settings, shortcuts, model access and chat preferences.
- [ ] Representative functional tests once configuration is complete.

### Configuration session notes

2026-12-22 — Backlog opened following first visual review of the local development installation. No UI implementation changes authorized in this session. Record configuration decisions and new findings incrementally here.

2026-12-22 — Admin settings configuration review

**Admin > General**
- [ ] **UI-011 — Release notes link wording.** Change "See what's new" to "What's New". Preserve the link's functionality; coordinate with UI-005.

**Admin > Authentication**
- [ ] **UI-012 — Browser Session Max Age.** Move the term "Browser Session Max Age" out of the explanatory description into an on-hover tooltip as requested; rewrite the visible explanation using natural, properly formatted complete sentences. Explain the actual session duration behavior and units without inventing semantics.
- [ ] **UI-013 — Pending User Overlay Title.** Replace "Leave empty for default" with the actual effective default title, following the precedent of Admin Contact Email. Resolve the actual default from the application source, including localization or fallback behavior as applicable.
- [ ] **UI-014 — Pending User Overlay Content.** Apply the same effective-default disclosure to the overlay content. Do not modify either default while correcting its explanation.

**Admin > Users / Groups**
- Skipped for this configuration pass; not marked complete.

**Admin > Features**
- [ ] **UI-015 — Feature explanations and hover tooltips.** Review the feature settings individually. Supply informative on-hover explanations where the visible descriptions are insufficient: what the feature actually does, who or what participates, what it enables and any relevant prerequisites or consequences. Use complete, natural sentences and the shared tooltip system. In particular, investigate Teams: establish whether members are human accounts, AI agents or both, which items may be shared, the purpose of the feature, and how it differs from Groups and multi-agent functionality. Evaluate whether "Teams" is an accurate English label before proposing a rename; do not assume a different term or change behavior. 
- Programmatic Tool Calling: under discussion; configuration choice pending.

**Admin > Features > Tool Search — source comparison**
- [ ] **TOOLS-001 — Restore approved discovery chain without losing upstream ranking engines.** Verified 2026-12-22: `dev` and `main` have identical `backend/open_webui/utils/tool_search.py` blobs (a90776ca15d9f6b5b00f51ae0e80c87f46834dc4). `platform1` retains the approved three-tool chain and all four ranking engines. In `dev`, `learn_tool_usage` is absent, `search_tools` returns full schemas for deferred tools only, the count parameter and 5/20 limits have returned, and wildcard list/name matching is absent. Compare `backend/open_webui/tools/builtin.py` as well as `utils/tool_search.py` and dependent integration points. Preserve approved exact descriptions and separate discovery, usage learning and execution; restore complete wildcard inventory, exact-name lookup and abbreviated results (including deferred flag), and relevance ranking without arbitrary count limits. Retain upstream functionality and approvals. Do not copy whole files indiscriminately or implement without authorization. Verify actual model-visible registrations and raw results for direct and deferred standard/custom tools. The source regression is confirmed; the specific reason for the currently missing runtime search_tools is not yet established: registration is conditional on Tool Search being enabled, native calling, qualifying deferred tools and no conflicting names.
- [ ] **UI-016 — Explain tool search engines and deferral settings.** Distinguish the common discovery tool chain from the selectable keyword/capability ranking backend. Explain BM25, Embeddings, Decisions API and Structured Outputs, including dependencies, local vs configured remote processing, threshold behavior, and exact-name/wildcard bypass in the approved chain. Explain that the deferral threshold (default 400 serialized schema characters) is not the separate 100-character abbreviated listing limit; describe Always Loaded Tools, Defer Built-in Tools and List Deferred Tools and their consequences. Use the shared settings/tooltip system; no behavior change authorized.

- [ ] **TOOLS-002 — Proposed Structured Outputs model-source options (pending approval).** Add optional “Use Local System Model” and “Use External System Model” choices alongside the existing explicit model selection. Resolve the configured `system_model.default` and `system_model.external` at search time, rather than copying model IDs. Display the effective model, handle unconfigured/unavailable model explicitly without silently switching providers, preserve current explicit model selections and the existing permissions, and consider how System Model parameters should apply before implementation. No implementation authorized.
