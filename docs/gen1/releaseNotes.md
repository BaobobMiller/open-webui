# GEN 1 cumulative release notes

Baseline: Open WebUI v0.14.0, source revision f8e9e6cef585b4bb83029d717ac4bef47ddb2a28. This entry describes the cumulative GEN 1 changes from that baseline, not just changes in the last manufacturing run. Keep the existing upstream history separate.

### Changed

- **Settings navigation.** Personal settings are grouped under the account name, administrative settings under Admin. Personal, Data, System, AI and Capabilities groups can be expanded and collapsed using right-hand indicators; search reveals matching groups. The selected page breadcrumb identifies its scope. Personal Interface controls have their own page, separate from General. Existing authorization and legacy settings are retained.
- **Consistent structural presentation.** Settings, model sections, explanatory descriptions, prose paragraphs, lists and tables use common hierarchy and spacing rules. Descriptions sit immediately beneath their parent setting. Dependent controls are indented below their enabling setting. Corrections include Profile password and MFA, administrative General, Authentication, System Model, Events, Features, Code Execution, Documents and Web Search. These are initial structural repairs, not a completed appearance-customization system.
- **Application information and links.** About and Admin General share the version entry and right-aligned release-notes action. Community links are centered in their existing respective pages. About retains dependency notices, creator credit and a distinct copyright footer. Ordinary text hyperlinks use centrally defined bold, colored, underlined styling, with provisional light, dark and high-contrast palettes.
- **Model parameter display.** All permitted built-in parameters are visible initially. Show only changes is an alternative view, not a different configuration. Unset parameters remain Default; explicit zero and false values remain configured. Authorized users can add provider-specific Custom Parameters in the full view or through Add parameter in the compact view. Existing custom parameter storage is retained.

### Fixed

- **Browser-tool argument delivery.** Recover a same-target dispatch argument envelope before schema filtering, reproducing the Qwen 2.5 14B browser-tool failure reported against Build 38. Preserve legitimate envelope-shaped schemas and reject mismatched targets. Isolated execution regression coverage; actual browser navigation and model acceptance still pending.

- **Tool documentation and discovery.** Preserve authored tool descriptions, recognize reST, Google and NumPy parameter documentation, remove internal required parameters from public schemas, index parameter descriptions during keyword discovery, and clarify built-in web search and page retrieval guidance. Runtime acceptance pending.

- **Request-local tool discovery.** Clear previous deferred-tool manifests and metadata before resolving tools, replace the server-resolved registry even when empty, and exclude absent tools from deferred discovery. Discovery instructions discourage repeated calls to unavailable names. Explicit caller-supplied tool schemas remain unchanged. Runtime acceptance pending.

- **Tool failure evidence.** Preserve HTTP errors in non-inline HTML responses, retain a recognizable failure marker when structured error output is truncated, exclude failed tool results from citation generation, and communicate unavailable legacy tool requests as not executed. Runtime acceptance pending.

- **Tool execution failure classification.** Explicit negative success flags and MCP error flags are recognized even without explanatory text. Exceptions without a message retain their type, and native streaming and resumed approvals retain a recorded failure during result formatting. Completed execution does not certify objective achievement. Runtime acceptance pending.

- **Local Office document extraction — upstream backport.** Use the upstream DOCX and PPTX XML extraction implementations from dev revision b8a52ca31e5f, retaining the existing LangChain Document interface and file dispatch. Preserve other local loaders, external extraction options and existing dependencies. Manufacturing and document-level runtime verification are pending.

- **Tool reliability — upstream backports.** Retain the last browser session identifier during reconnection so native built-in registration is not lost, and recover interactive callbacks through a currently connected tab for the same user and saved chat. Preserve OpenAPI query/path schema types, constraints, enum values and resolved references. Recover a single accidentally nested dispatcher call without relaxing the target allowlist. Release the database session before saving and resuming a tool approval. These are targeted upstream corrections; broader tool-discovery and description improvements remain pending.

- **Release notes access and acknowledgment.** Both See what's new actions invoke the local release notes. The release-notes viewer uses a browser-native top-layer dialog, with a single visibility owner independent of nested settings overlays. Its existing content and version links are retained; every intentional dismissal path uses the same version acknowledgment. Saving failures are reported. Startup requests an unseen release when automatic notices are enabled; it must not cancel a manual request. Startup display is requested after initial application rendering. Component browser regression coverage checks startup-style opening, the shared version action in both settings contexts, repeat opening, dismissal, and return to settings. Full application desktop acceptance remains pending.
- **Development manufacturing.** Revision-specific wheels are built, unit-tested, packaged, verified and published with checksums and source manifests. The package contains these cumulative GEN 1 notes as well as the original Open WebUI release history and provisional manuals. Manufacturing success does not establish browser-level acceptance.

### Added

- **Local education.** The GEN 1 Development Standards Manual and initial Educational Manual accompany the package. They document settings navigation, structural presentation, parameter controls and development conventions. The full contextual help system, appearance editor, and tool invocation/governance repairs are not yet implemented.
