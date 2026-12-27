// Shared presentation field registry. The CSS defaults remain in app.css.
// Only registered, validated values may be assigned to document properties.
export type PresentationValue = number | string;
export type PresentationValues = Record<string, PresentationValue>;
export type PresentationField = {
	key: string;
	label: string;
} & ({ unit: string; min: number; max: number; step: number; options?: never; color?: never; font?: never } |
	{ options: string[]; unit?: never; min?: never; max?: never; step?: never; color?: never; font?: never } |
	{ color: true; options?: never; unit?: never; min?: never; max?: never; step?: never; font?: never } |
	{ font: true; color?: never; options?: never; unit?: never; min?: never; max?: never; step?: never });

export const presentationGroups: { label: string; fields: PresentationField[] }[] = [
	{
		"label": "Page Content",
		"fields": [
			{
				"key": "nesting-indent",
				"label": "Nesting indentation",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "paragraph-first-line",
				"label": "Paragraph first-line indentation",
				"unit": "em",
				"min": 0,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "list-marker-space",
				"label": "List marker spacing",
				"unit": "em",
				"min": 0.5,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "settings-page-font-size",
				"label": "Settings page base text size",
				"unit": "rem",
				"min": 0.65,
				"max": 1.5,
				"step": 0.0125
			},
			{
				"key": "settings-caption-size",
				"label": "Settings small caption text size",
				"unit": "rem",
				"min": 0.5,
				"max": 1.25,
				"step": 0.0125
			}
		]
	},
	{
		"label": "Settings Page Header",
		"fields": [
			{
				"key": "page-heading-color",
				"label": "Text Color",
				"color": true
			},
			{
				"key": "page-heading-size",
				"label": "Text Size",
				"min": 0.65,
				"max": 1.75,
				"step": 0.025,
				"unit": "rem"
			},
			{
				"key": "page-heading-weight",
				"label": "Font Weight",
				"min": 300,
				"max": 800,
				"step": 50,
				"unit": ""
			},
			{
				"key": "page-heading-font-family",
				"label": "Font Family",
				"font": true
			},
			{
				"key": "page-header-background",
				"label": "Background Color",
				"color": true
			},
			{
				"key": "page-header-padding",
				"label": "Vertical Padding",
				"min": 0,
				"max": 1,
				"step": 0.025,
				"unit": "rem"
			}
		]
	},
	{
		"label": "Settings Page Footer / Action Bar",
		"fields": [
			{
				"key": "page-action-bar-background",
				"label": "Background Color",
				"color": true
			},
			{
				"key": "page-action-bar-color",
				"label": "Text Color",
				"color": true
			},
			{
				"key": "page-action-bar-padding",
				"label": "Vertical Padding",
				"min": 0,
				"max": 2,
				"step": 0.125,
				"unit": "rem"
			},
			{
				"key": "page-action-bar-font-size",
				"label": "Font Size",
				"min": 0.65,
				"max": 1.5,
				"step": 0.025,
				"unit": "rem"
			},
			{
				"key": "page-action-bar-font-family",
				"label": "Font Family",
				"font": true
			}
		]
	},
	{
		"label": "Section Headings",
		"fields": [
			{
				"key": "setting-heading-size",
				"label": "Heading text size",
				"unit": "rem",
				"min": 0.7,
				"max": 1.75,
				"step": 0.025
			},
			{
				"key": "setting-heading-weight",
				"label": "Heading weight",
				"unit": "",
				"min": 300,
				"max": 800,
				"step": 50
			},
			{
				"key": "setting-heading-decoration",
				"label": "Heading decoration",
				"options": [
					"underline",
					"none"
				]
			},
			{
				"key": "setting-heading-underline-offset",
				"label": "Heading underline offset",
				"unit": "rem",
				"min": 0,
				"max": 0.5,
				"step": 0.025
			},
			{
				"key": "setting-heading-gap",
				"label": "Heading spacing",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "setting-section-gap",
				"label": "Section spacing",
				"unit": "rem",
				"min": 0,
				"max": 4,
				"step": 0.125
			},
			{
				"key": "setting-compact-heading-gap",
				"label": "Compact heading spacing",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "setting-compact-section-gap",
				"label": "Compact section spacing",
				"unit": "rem",
				"min": 0,
				"max": 4,
				"step": 0.125
			},
			{
				"key": "setting-heading-color",
				"label": "Text Color",
				"color": true
			},
			{
				"key": "setting-heading-line-height",
				"label": "Line Height",
				"min": 1,
				"max": 2.5,
				"step": 0.05,
				"unit": ""
			},
			{
				"key": "setting-heading-font-family",
				"label": "Font Family",
				"font": true
			}
		]
	},
	{
		"label": "Setting Labels",
		"fields": [
			{
				"key": "setting-font-size",
				"label": "Settings text size",
				"unit": "rem",
				"min": 0.65,
				"max": 1.5,
				"step": 0.025
			},
			{
				"key": "sibling-gap",
				"label": "Sibling spacing",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "setting-row-height",
				"label": "Control and row height",
				"unit": "rem",
				"min": 1.5,
				"max": 4,
				"step": 0.125
			},
			{
				"key": "setting-row-gap",
				"label": "Row control spacing",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "setting-label-color",
				"label": "Text Color",
				"color": true
			},
			{
				"key": "setting-label-line-height",
				"label": "Line Height",
				"min": 1,
				"max": 2.5,
				"step": 0.05,
				"unit": ""
			},
			{
				"key": "setting-label-weight",
				"label": "Font Weight",
				"min": 300,
				"max": 800,
				"step": 50,
				"unit": ""
			},
			{
				"key": "setting-label-font-family",
				"label": "Font Family",
				"font": true
			}
		]
	},
	{
		"label": "Setting Descriptions",
		"fields": [
			{
				"key": "setting-description-size",
				"label": "Description text size",
				"unit": "rem",
				"min": 0.6,
				"max": 1.25,
				"step": 0.025
			},
			{
				"key": "description-gap",
				"label": "Description spacing",
				"unit": "rem",
				"min": 0,
				"max": 1,
				"step": 0.125
			},
			{
				"key": "setting-description-color",
				"label": "Text Color",
				"color": true
			},
			{
				"key": "setting-description-line-height",
				"label": "Line Height",
				"min": 1,
				"max": 2.5,
				"step": 0.05,
				"unit": ""
			},
			{
				"key": "setting-description-font-family",
				"label": "Font Family",
				"font": true
			},
			{
				"key": "setting-description-weight",
				"label": "Font Weight",
				"min": 300,
				"max": 800,
				"step": 50,
				"unit": ""
			}
		]
	},
	{
		"label": "Setting Controls",
		"fields": [
			{
				"key": "setting-control-radius",
				"label": "Input corner radius",
				"unit": "rem",
				"min": 0,
				"max": 1.5,
				"step": 0.125
			},
			{
				"key": "setting-control-padding",
				"label": "Input horizontal padding",
				"unit": "rem",
				"min": 0,
				"max": 1.5,
				"step": 0.125
			},
			{
				"key": "setting-select-padding-end",
				"label": "Select arrow space",
				"unit": "rem",
				"min": 1,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "setting-select-padding-start",
				"label": "Select start padding",
				"unit": "rem",
				"min": 0,
				"max": 1.5,
				"step": 0.125
			},
			{
				"key": "setting-control-color",
				"label": "Text Color",
				"color": true
			}
		]
	},
	{
		"label": "Expandable Sections",
		"fields": [
			{
				"key": "setting-disclosure-radius",
				"label": "Expandable row corner radius",
				"unit": "rem",
				"min": 0,
				"max": 1.5,
				"step": 0.125
			},
			{
				"key": "setting-disclosure-label-width",
				"label": "Expandable label width",
				"unit": "rem",
				"min": 4,
				"max": 14,
				"step": 0.5
			},
			{
				"key": "setting-disclosure-label-width-wide",
				"label": "Expandable label width (wide screen)",
				"unit": "rem",
				"min": 4,
				"max": 18,
				"step": 0.5
			},
			{
				"key": "setting-disclosure-padding-inline",
				"label": "Expandable row horizontal padding",
				"unit": "rem",
				"min": 0,
				"max": 1.5,
				"step": 0.125
			},
			{
				"key": "setting-disclosure-padding-block",
				"label": "Expandable row vertical padding",
				"unit": "rem",
				"min": 0,
				"max": 1.5,
				"step": 0.125
			}
		]
	},
	{
		"label": "Navigation Pane",
		"fields": [
			{
				"key": "navigation-font-size",
				"label": "Sidebar text size",
				"unit": "rem",
				"min": 0.65,
				"max": 1.3,
				"step": 0.0125
			},
			{
				"key": "navigation-row-height",
				"label": "Sidebar navigation row height",
				"unit": "rem",
				"min": 1.5,
				"max": 4,
				"step": 0.125
			},
			{
				"key": "navigation-chat-row-height",
				"label": "Conversation list row height",
				"unit": "rem",
				"min": 1.5,
				"max": 4,
				"step": 0.125
			},
			{
				"key": "navigation-section-height",
				"label": "Sidebar section heading height",
				"unit": "rem",
				"min": 1.25,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "navigation-padding-inline",
				"label": "Navigation horizontal padding",
				"unit": "rem",
				"min": 0.25,
				"max": 1.5,
				"step": 0.125
			},
			{
				"key": "navigation-radius",
				"label": "Navigation corner radius",
				"unit": "rem",
				"min": 0,
				"max": 1.5,
				"step": 0.125
			},
			{
				"key": "navigation-section-gap",
				"label": "Sidebar section spacing",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "navigation-primary-gap",
				"label": "Space below primary navigation",
				"unit": "rem",
				"min": 0,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "navigation-text-color",
				"label": "Text Color",
				"color": true
			}
		]
	},
	{
		"label": "Dialogs",
		"fields": [
			{
				"key": "modal-radius",
				"label": "Dialog corner radius",
				"unit": "rem",
				"min": 0,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "modal-border-width",
				"label": "Dialog border width",
				"unit": "px",
				"min": 0,
				"max": 5,
				"step": 1
			},
			{
				"key": "modal-width-xs",
				"label": "Extra-small dialog width",
				"unit": "rem",
				"min": 12,
				"max": 45,
				"step": 1
			},
			{
				"key": "modal-width-sm",
				"label": "Small dialog width",
				"unit": "rem",
				"min": 16,
				"max": 60,
				"step": 1
			},
			{
				"key": "modal-width-md",
				"label": "Medium dialog width",
				"unit": "rem",
				"min": 20,
				"max": 80,
				"step": 1
			},
			{
				"key": "modal-width-lg",
				"label": "Large dialog width",
				"unit": "rem",
				"min": 24,
				"max": 100,
				"step": 1
			},
			{
				"key": "modal-width-xl",
				"label": "Extra-large dialog width",
				"unit": "rem",
				"min": 30,
				"max": 120,
				"step": 1
			},
			{
				"key": "modal-width-2xl",
				"label": "2XL dialog width",
				"unit": "rem",
				"min": 36,
				"max": 140,
				"step": 1
			},
			{
				"key": "modal-width-3xl",
				"label": "3XL dialog width",
				"unit": "rem",
				"min": 42,
				"max": 160,
				"step": 1
			},
			{
				"key": "modal-confirm-width",
				"label": "Confirmation dialog width",
				"unit": "rem",
				"min": 16,
				"max": 60,
				"step": 1
			},
			{
				"key": "modal-content-padding",
				"label": "Dialog horizontal content padding",
				"unit": "rem",
				"min": 0.25,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "modal-header-padding",
				"label": "Dialog header top padding",
				"unit": "rem",
				"min": 0.25,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "modal-body-padding",
				"label": "Dialog body bottom padding",
				"unit": "rem",
				"min": 0.25,
				"max": 2,
				"step": 0.125
			}
		]
	},
	{
		"label": "Conversation",
		"fields": [
			{
				"key": "conversation-width",
				"label": "Conversation and settings content width",
				"unit": "rem",
				"min": 32,
				"max": 100,
				"step": 1
			},
			{
				"key": "reading-font-size",
				"label": "Conversation and composer text size",
				"unit": "rem",
				"min": 0.7,
				"max": 1.5,
				"step": 0.0125
			},
			{
				"key": "reading-line-height",
				"label": "Conversation line height",
				"unit": "",
				"min": 1.2,
				"max": 2.5,
				"step": 0.05
			},
			{
				"key": "reading-paragraph-gap",
				"label": "Response paragraph spacing",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "conversation-message-gap",
				"label": "Space between messages",
				"unit": "rem",
				"min": 0,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "conversation-message-padding",
				"label": "Conversation horizontal padding",
				"unit": "rem",
				"min": 0.25,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "reading-text-color",
				"label": "Text Color",
				"color": true
			}
		]
	},
	{
		"label": "Message Bubbles",
		"fields": [
			{
				"key": "conversation-bubble-radius",
				"label": "Message bubble corner radius",
				"unit": "rem",
				"min": 0,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "conversation-bubble-padding-inline",
				"label": "Message bubble horizontal padding",
				"unit": "rem",
				"min": 0.25,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "conversation-bubble-padding-block",
				"label": "Message bubble vertical padding",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			}
		]
	},
	{
		"label": "Composer",
		"fields": [
			{
				"key": "composer-paragraph-gap",
				"label": "Composer paragraph spacing",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "composer-radius",
				"label": "Composer corner radius",
				"unit": "rem",
				"min": 0,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "editor-button-padding",
				"label": "Editor button horizontal padding",
				"unit": "rem",
				"min": 0.25,
				"max": 2,
				"step": 0.125
			}
		]
	},
	{
		"label": "Workspace Collections",
		"fields": [
			{
				"key": "workspace-toolbar-height",
				"label": "Workspace toolbar height",
				"unit": "rem",
				"min": 1.5,
				"max": 4,
				"step": 0.125
			},
			{
				"key": "workspace-row-height",
				"label": "Workspace list row height",
				"unit": "rem",
				"min": 2,
				"max": 6,
				"step": 0.125
			},
			{
				"key": "workspace-header-height",
				"label": "Workspace column heading height",
				"unit": "rem",
				"min": 1,
				"max": 3,
				"step": 0.125
			},
			{
				"key": "workspace-row-gap",
				"label": "Workspace space between rows",
				"unit": "rem",
				"min": 0,
				"max": 1,
				"step": 0.125
			},
			{
				"key": "workspace-column-gap",
				"label": "Workspace column spacing",
				"unit": "rem",
				"min": 0.25,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "workspace-row-padding-inline",
				"label": "Workspace row horizontal padding",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "workspace-row-padding-block",
				"label": "Workspace row vertical padding",
				"unit": "rem",
				"min": 0,
				"max": 1.5,
				"step": 0.125
			},
			{
				"key": "workspace-row-radius",
				"label": "Workspace row corner radius",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "workspace-font-size",
				"label": "Workspace item and search text size",
				"unit": "rem",
				"min": 0.65,
				"max": 1.5,
				"step": 0.0125
			},
			{
				"key": "workspace-meta-font-size",
				"label": "Workspace column heading and detail text size",
				"unit": "rem",
				"min": 0.6,
				"max": 1.25,
				"step": 0.0125
			},
			{
				"key": "workspace-action-size",
				"label": "Workspace row action size",
				"unit": "rem",
				"min": 1,
				"max": 3,
				"step": 0.125
			}
		]
	},
	{
		"label": "Menus",
		"fields": [
			{
				"key": "menu-item-height",
				"label": "Menu item height",
				"unit": "rem",
				"min": 1,
				"max": 3,
				"step": 0.0625
			},
			{
				"key": "menu-font-size",
				"label": "Menu text size",
				"unit": "rem",
				"min": 0.65,
				"max": 1.5,
				"step": 0.0125
			},
			{
				"key": "menu-compact-font-size",
				"label": "Compact menu text size",
				"unit": "rem",
				"min": 0.6,
				"max": 1.25,
				"step": 0.0125
			},
			{
				"key": "menu-radius",
				"label": "Menu corner radius",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "menu-padding",
				"label": "Menu horizontal item padding",
				"unit": "rem",
				"min": 0,
				"max": 2,
				"step": 0.125
			},
			{
				"key": "menu-frame-padding",
				"label": "Menu frame padding",
				"unit": "rem",
				"min": 0,
				"max": 1,
				"step": 0.125
			}
		]
	}
];

export const presentationFields = presentationGroups.flatMap((group) => group.fields);

export const presentationRecord = (value: unknown): Record<string, unknown> =>
	value && typeof value === 'object' && !Array.isArray(value)
		? (value as Record<string, unknown>)
		: {};

export const isPresentationValue = (field: PresentationField, value: unknown): value is PresentationValue =>
	field.font
		? typeof value === 'string' && (value === 'automatic' || /^[\p{L}\p{N} ,'"-]{1,120}$/u.test(value))
		: field.color
		? typeof value === 'string' && (value === 'automatic' || /^#[0-9a-f]{6}$/i.test(value))
		: field.options
		? typeof value === 'string' && field.options.includes(value)
		: typeof value === 'number' && Number.isFinite(value) && value >= field.min && value <= field.max;

export const readPresentationDefaults = (): PresentationValues => {
	if (typeof document === 'undefined') return {};
	const styles = getComputedStyle(document.documentElement);
	return Object.fromEntries(
		presentationFields.flatMap((field) => {
			const cssValue = styles.getPropertyValue(`--bao-default-${field.key}`).trim();
			const value = field.color || field.font ? 'automatic' : field.options ? cssValue : Number.parseFloat(cssValue);
			return isPresentationValue(field, value) ? [[field.key, value]] : [];
		})
	);
};

export const applyPresentation = (preferences: unknown) => {
	if (typeof document === 'undefined') return;
	const values = presentationRecord(preferences);
	for (const field of presentationFields) {
		const property = `--bao-${field.key}`;
		const value = values[field.key];
		if (isPresentationValue(field, value) && !((field.color || field.font) && value === 'automatic')) {
			document.documentElement.style.setProperty(property, field.options || field.color || field.font ? String(value) : `${value}${field.unit}`);
		} else {
			document.documentElement.style.removeProperty(property);
		}
	}
};

/** Keep legacy full-width preferences intact, with a bounded configurable percentage. */
export const normalizeWidescreenWidth = (value: unknown): number =>
	typeof value === 'number' && Number.isFinite(value) ? Math.max(25, Math.min(100, Math.round(value))) : 100;

export const applyWidescreenWidth = (value: unknown, enabled: boolean) => {
	if (typeof document === 'undefined') return;
	document.documentElement.style.setProperty('--bao-widescreen-width', `${normalizeWidescreenWidth(value)}%`);
	document.documentElement.classList.toggle('bao-widescreen-enabled', enabled);
};

/** Admin-controlled exposure of each Display setting. Ordinary preferences retain their old availability. */
export const defaultDisplayCustomization = new Set([
	'textScale', 'fontFamily', 'highContrastMode', 'showChatTitleInTab', 'widescreenMode', 'widescreenWidth', 'backgroundImageUrl',
	'presentation.reading-font-size', 'presentation.reading-line-height', 'presentation.paragraph-first-line'
]);
export const canCustomizeDisplay = (policy: unknown, key: string): boolean => {
	const value = presentationRecord(policy)[key];
	return typeof value === 'boolean' ? value : defaultDisplayCustomization.has(key);
};
export const filterDisplayOverrides = (settings: Record<string, any>, defaults: Record<string, any>) => {
	const next = { ...settings };
	const policy = defaults.displayCustomization;
	delete next.displayCustomization;
	for (const key of defaultDisplayCustomization) {
		if (!key.startsWith('presentation.') && !canCustomizeDisplay(policy, key)) delete next[key];
	}
	if (next.presentation && typeof next.presentation === 'object') {
		next.presentation = Object.fromEntries(Object.entries(next.presentation).filter(([key]) => canCustomizeDisplay(policy, 'presentation.' + key)));
	}
	return next;
};
