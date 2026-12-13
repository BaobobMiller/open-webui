# GEN 1 Development Standards Manual

Initial working entry — 2026-12-11. Baseline: f8e9e6cef585b4bb83029d717ac4bef47ddb2a28. Contributors: Baobob Miller & ChatGPT.

## Settings interface hierarchy

The settings interface must communicate the authority under which the account is operating. Separate administrative pages from personal pages by a visible scope label and subordinate grouping. Preserve authorization checks, routes, search, keyboard navigation and existing settings when changing presentation.

### Engineering conventions

- Use descriptive names, expressing object, purpose and action where appropriate. Match surrounding language and framework conventions for existing code; avoid unrelated renaming.
- Indent subordinate blocks relative to their parents. Distinguish first-line paragraph indentation from whole-block indentation and list hanging indentation. Use logical CSS properties for bidirectional layouts.
- Preserve existing behavior unless the Project Director expressly authorizes removal. Installation defaults must not overwrite existing account settings.
- Review source, build and test changes before acceptance; report unverified behavior. The Project Director authorizes deviations from project standards.
- Maintain both manuals in the same commit as applicable changes. Use one authoritative educational opening summary, referenced by stable entry identifier for contextual help. Do not duplicate tooltip prose in source.
- Preserve approved interface designs; verify desktop, mobile, keyboard and accessibility behavior.

### Example: subordinate settings sections

The existing shared administrative and personal section components separate their headings from the settings container. Apply a logical inline-start indent only when a heading exists, preserving untitled layout and right-to-left behavior. Initial spacing follows the existing model settings convention; configurable formatting remains pending.

### Verification requirements

Check administrator and ordinary-user accounts, search, duplicate page names, selected page breadcrumbs, narrow viewports, keyboard focus and existing account configurations. Do not claim successful verification without executing the checks.

## Build, distribution and portability

Integrated manufacturing tools are permissible. Delivered GEN 1, GEN 2 and GEN 3 products must be portable; host prerequisites and relocation limitations must be documented. Independent peripheral services may retain their own compatible runtimes. Prefer GitHub-hosted builds and revision-controlled upgrade retrieval; retain local compilation as a fallback. Preserve application and data backups before deployment. Never silently overwrite existing settings. New account defaults are snapshots; personal reset restores current administrative defaults. Upgrade dependencies as their functionality is revised and verified, not indiscriminately.

The initial hosted build packages a wheel for the existing runtime, not a complete portable distribution. It includes both manuals, records a source commit and SHA-256, and publishes a development prerelease only after the frontend unit tests, build and package checks pass. Existing type-check diagnostics are retained as telemetry, not a release acceptance claim. Runtime acceptance remains separate.

Manufacturing correction (2026-12-12): initial run 49000243926 failed because Python 3.11.9 was unavailable on Ubuntu 26.04. Pin the manufacturing runner to Ubuntu 24.04 and use the supported Python 3.12 series (actual patch recorded in setup telemetry). This changes no operational runtime or dependency requirements.

## Project authority and enforceable mandates

The Project Director retains scope authority. Standing authorization permits ordinary engineering decisions and direct operations within approved scope. Material deviations, including reduced deliverables, require a reasoned proposal and explicit approval before implementation. Instance authorization can be relaxed by the Director as demonstrated reliability warrants; do not infer additional permission from a general instruction to proceed. Distinguish implemented, tested and accepted work. Child objects, including lists and descriptions, indent one layer from their immediate parent. Intermediate remote builds do not require user deployment; deliver coherent functional upgrades. Use direct pip installation from the verified revision-specific release for the next accepted deployment; automatic updating is deferred until a later approved round.

Mandates must be enforced at runtime wherever possible: authorization checks at action boundaries, explicit exception requests and approval, audit records, and deterministic validation of applicable outputs. Fine-tuning is complementary, not a guarantee of compliance. Establish GEN 1 feasibility during its AI development-team work; GEN 2 must incorporate fine-tuning mechanisms and enforceable mandates. This paragraph records requirements, not a claim that enforcement has been implemented.

### Manufacturing dependency maintenance (2026-12-12)

Build 3 passed, but its artifact upload 4.6.2 and download 5.0.0 actions declared Node 20 and were forced onto Node 24. Replace only these actions with upload 6.0.0 and download 7.0.0. Their official action.yml files declare node24 and retain the inputs used by our workflow; minimum runner 2.327.1 is below the observed 2.338.2. Application Node 22.23.3 and operational dependencies remain unchanged. Verify artifact transfer and release publication in the next remote build. Address inherited diagnostics incrementally with the affected implementation, not by suppressing warnings or indiscriminately upgrading dependencies.

## BaoJack graphical interface framework and licensing

 The [Framework and Dependency Licensing Report](avaloniaLicensing/README.md) establishes the controlled Avalonia development baseline, mandatory telemetry opt-out, exclusion of commercial components, independent replacement policy and complete-license documentation requirements. Its [original license appendix](avaloniaLicensing/licenseAppendix.md) forms part of this manual. Development clearance is distinct from release clearance.

 Write human-facing documentation in explanatory prose with first-line indentation, subordinate hierarchy and underlined table headings. State established mandates in the present tense using **must**; distinguish explanations, proposals, verified implementation and outstanding verification. Preserve original legal texts verbatim.

## Autonomous manufacturing lifecycle (approved 2026-12-13)

 GEN 1 development agents must support asynchronous manufacturing and verification completion events, durable resumable execution, source-revision correlation, diagnostic evaluation and autonomous corrective iterations within authorized scope before returning control to the Project Director. GitHub workflow completion events are one supported integration target; provide status polling as a recovery mechanism when event delivery is unavailable. Preserve an execution checkpoint and audit record, prevent duplicate event processing, and distinguish completed, failed, cancelled, timed-out and unverified operations. Agents must not declare acceptance merely because a build completed: inspect warnings, test outcomes and artifacts. Director intervention is required for scope deviations or exhausted authorized recovery, not ordinary manufacturing completion. This is an approved GEN 1 implementation requirement, not a claim that current ChatGPT supports resumable turns.

## BaoJack user authority and presentation technology (approved 2026-12-13)

 BaoJack software must return control of appearance and functionality to the user. Make appearance attributes configurable, including density, typography, sizing, spacing, padding, corner curvature, colors, title placard, theme, positioning and display duration; expose functional configuration within platform capabilities and governing authorization boundaries. Provide meaningful customization tools and preserve user selections across restarts and upgrades. Factory appearance defaults are deliberately undecided until the Project Director can operate the real interface and experiment with customization; interim development values are not adopted branding standards. Document approved defaults after hands-on evaluation. Title bars must be visually identifiable as product branding placards, distinct from diagnostic and instructional content.

 Native Win32 is a last resort, not the default development technology. Prefer suitable approved alternatives for presentation and functionality; use native Windows APIs only where no suitable alternative meets the actual requirement. Record the necessity and scope of each native dependency. Remove superseded native GUI implementations and their exclusively presentation-related dependencies from delivered builds rather than retaining duplicate interfaces as dead weight. Preserve required OS integration, non-graphical native services, input and window-management capabilities. Do not replace essential native functionality merely to satisfy a superficial ban on API names. The Director has expressly authorized removal of the superseded Win32 presentation in BaoJack: --windowManager.

## Common reader and window interaction (approved 2026-12-13)

 Use one shared BaoJack Reader across the product line and GEN 1 through GEN 3. The independent reader must support embedded, docked, floating and standalone hosts using the same rendering, navigation and reading-state implementation. Local manuals, loose books and platform KB connections are data-source adapters, not separate readers. The first working-source candidate is the BaoJack.Reader book-source contract and BookReaderView in BaobobMiller/BaoJack._--windowManager, feature/avalonia-interface, gui/reader (implementation commits 9950ce971024f67b6ecf553283e09afcd706691e and faf65223183647b87093d75c6f92f3fc798c38f4). Reuse and evolve that component in a single authoritative shared module rather than maintaining copies. Retain the established GEN 1 KB reader specification, including revision-aware entries, contextual tooltip links, history, bookmarks, annotations and passage discussion. The local adapter does not yet implement those KB features. The standalone reader may discover loose books, product manuals and configured KB connections from the application context. Manuals must teach user goals and workflows, not merely reproduce diagnostic or engineering references; separate GUI, keyboard and CLI instructions. All BaoJack window chrome must support edge/corner resizing and full unoccupied title-bar dragging. OEM proportional geometry is an initial preference, not a permanent limit on user resizing. Portable deployments keep only necessary user-facing files at root, with engines, provider dependencies, resources, documentation, licenses and user data in descriptive subordinate directories. Remove superseded program files on verified replacement while preserving user data.

## Avalonia platform standard (approved 2026-12-13)

 Implement the shared BaoJack Reader graphical interface in Avalonia. Reuse the same Avalonia reader across BaoJack products and platform generations, with interchangeable data-source adapters. Avalonia must become the standard graphical interface technology no later than Platform 2 (GEN 2), unless a demonstrably superior alternative is evaluated and approved by the Project Director. Earlier adoption in GEN 1 is permitted; the timing of its frontend migration remains a separate implementation decision. Continue to observe established dependency licensing and user-customization mandates.

## BaoJack Reader as an independent product (2026-12-13)

 Supersedes any interpretation of the common Reader as merely a shared source component. BaoJack Reader is a general-purpose digital reading product, built using Avalonia UI and independently manufacturable and versioned. Every BaoJack product requiring a reader ships the same canonical Reader implementation, not a fork, copied source variant or separately implemented viewer. Support standalone use and embedded or floating hosting through common presentation and reading services. Discover appropriate local books and manuals or connect to a configured platform KB using source adapters. Support many digital book and manual formats through format adapters, subject to verified technical capabilities and licensing approval; the existing Markdown and plain-text support is only the initial subset. Retain the established GEN 1 KB navigation, annotations, reading state and contextual interaction requirements. Avalonia UI becomes the standard BaoJack presentation framework no later than Platform 2 (GEN 2), unless a demonstrably better alternative satisfies project requirements and receives approval. This mandate does not require diverting the current windowManager correction pass into full independent Reader product development.

## Reader development sequencing clarification (2026-12-13)

 The independent BaoJack Reader is a required GEN 1 deliverable, not an ancillary detour. Its development and verification through the windowManager's manual-hosting environment is authorized GEN 1 implementation work. Develop one canonical Avalonia Reader product and shared presentation components; reuse them across applications and the platform KB rather than deferring the Reader or creating temporary product-specific substitutes. Coordinate Reader work with windowManager acceptance and preserve the established GEN 1 requirements. The previous instruction to defer full independent Reader development during the windowManager correction pass is superseded.

## Reader distribution and browser fallback (approved 2026-12-13)

 Maintain one authoritative independently versioned BaoJack Reader product and deliver compatible improvements and adaptations across the BaoJack software line. Products requiring reading facilities must discover and reuse a compatible installed Reader wherever possible. Small utilities may offer the Reader as an optional initial installation component; declining it must not disable access to manuals. Provide an explicit user-authorized later installation mechanism using the Reader's standalone GitHub repository and verified manufactured artifacts. Do not silently install or update the Reader. When no compatible Reader is available, render the requested supported markup or rich text to formatted HTML and open it in the user's default browser. Preserve semantic document hierarchy, paragraph formatting, tables, links and available navigation. Do not expose raw Markdown or substitute a text editor. Generate local browser content safely, escape untrusted text and sanitize active markup; preserve private/local data without uploading it to an external service. Reader installation, discovery, compatibility and update mechanisms must not require reinstalling the calling utility. Define a stable versioned invocation and data-source contract for product integration; preserve existing user preferences and reading state during upgrades. This is an approved requirement, not a claim that the independent installer, compatibility protocol or HTML fallback already exists.
