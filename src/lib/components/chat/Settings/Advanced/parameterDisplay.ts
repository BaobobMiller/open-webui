// Platform 1 — parameter display is independent of model configuration.
// Creator(s): Baobob Miller & ChatGPT
export const isParameterConfigured = (params: Record<string, unknown> | null | undefined, key: string): boolean =>
	params?.[key] !== null && params?.[key] !== undefined;

export const filterParameterRows = <T extends { key: string }>(
	rows: T[], params: Record<string, unknown> | null | undefined, showOnlyChanges: boolean
): T[] => showOnlyChanges ? rows.filter((row) => isParameterConfigured(params, row.key)) : rows;

/** Count modified generation parameters without counting the separately edited prompt or presets. */
export const countModifiedParameters = (params: Record<string, unknown> | null | undefined): number =>
	Object.entries(params ?? {}).reduce((count, [key, value]) => {
		if (key === 'system' || key === 'model_controls') return count;
		if (key === 'model_file_params') return count + (Array.isArray(value) ? value.length : 0);
		if (key === 'custom_params') {
			return count + Object.keys(value ?? {}).filter((name) => name.trim()).length;
		}
		return count + (value != null && value !== '' ? 1 : 0);
	}, 0);

/** Generation parameters inherit per key; null removes a local override. */
export const mergeConfiguredParameters = (
	...layers: Record<string, any>[]
): Record<string, any> => {
	const result: Record<string, any> = {};
	for (const layer of layers) {
		for (const [key, value] of Object.entries(layer ?? {})) {
			if (value == null || key === 'model_file_params') continue;
			if (key === 'custom_params' && typeof value === 'object' && !Array.isArray(value)) {
				result[key] = { ...(result[key] ?? {}), ...Object.fromEntries(Object.entries(value).filter(([, entry]) => entry != null)) };
			} else result[key] = value;
		}
	}
	return result;
};

/** Apply verified provider constraints to display values, without saving over requested settings. */
export const resolveModelParameterDisplay = (
	values: Record<string, any>,
	native: Record<string, any>,
	restrictions: Record<string, any>,
	options: Record<string, any[]>
) => {
	const params = { ...values };
	const warnings: Record<string, string> = {};
	for (const [key, rule] of Object.entries(restrictions ?? {})) {
		if (rule.mode === 'omit') delete params[key];
		if (rule.mode === 'force') params[key] = rule.value;
	}
	for (const [key, allowed] of Object.entries(options ?? {})) {
		if (restrictions?.[key] || params[key] == null || allowed.includes(params[key])) continue;
		warnings[key] = 'The configured value is not supported by this model; the model default is used.';
		if (allowed.includes(native[key])) params[key] = native[key];
		else delete params[key];
	}
	return { params, warnings };
};

/** Source names describe provenance, not whether an override is stored locally. */
export const OVERRIDE_SOURCES = ['Admin Default', 'Admin Model Override', 'Workspace Override', 'User Override'];
export const parameterSource = (key: string, params: Record<string, any>, sources: Record<string, string>, localSource: string): string => {
	const value = key.startsWith('custom_params.') ? params?.custom_params?.[key.slice(14)] : params?.[key];
	return sources[key] ?? (value != null ? localSource : 'Not Configured');
};

export const resolveParameterSources = (
	nativeSources: Record<string, string>,
	...layers: { params: Record<string, any>; source: string }[]
): Record<string, string> => {
	const sources = { ...nativeSources };
	for (const { params, source } of layers) {
		for (const [key, value] of Object.entries(params ?? {})) {
			if (value == null) continue;
			if (key === 'custom_params' && typeof value === 'object') {
				for (const [name, customValue] of Object.entries(value)) {
					if (customValue != null) sources[`custom_params.${name}`] = source;
				}
			} else sources[key] = source;
		}
	}
	return sources;
};

/** Resolve the source and displayed effective value using the existing capability profile.
 * This never writes a default or correction back into configured parameters. */
export type ProviderDefaultDetail = { kind: 'literal' | 'expression' | 'unset' | 'ignored'; value?: any; expression?: string; fallback?: any; environment?: string; runner?: boolean; implicit?: boolean };
export type ProviderDefaultProfile = { status: string; version?: string; options: Record<string, ProviderDefaultDetail> };

export const presentParameter = (
	key: string, params: Record<string, any>, sources: Record<string, string>,
	localSource: string, restrictions: Record<string, any>,
	warnings: Record<string, string>, defaults: Record<string, any>,
	limits: Record<string, { min?: number; max?: number }>,
	providerDefaults: Record<string, ProviderDefaultDetail> = {}
): { source: string; value: any; notSent: boolean } => {
	const rule = restrictions[key];
	if (rule?.mode === 'omit') return { source: 'Not Applicable', value: undefined, notSent: true };
	let value = key.startsWith('custom_params.') ? params?.custom_params?.[key.slice(14)] : params?.[key];
	let source = parameterSource(key, params, sources, localSource);
	if (rule?.mode === 'force') return { source: 'Model Capability', value: rule.value, notSent: false };
	if (warnings[key]) return { source: 'Model Capability', value, notSent: value == null };
	if (value == null && defaults[key] != null) {
		value = defaults[key];
		source = 'Platform Default';
	}
	if (value == null) {
		const detail = providerDefaults[key.startsWith('custom_params.') ? key.slice(14) : key];
		if (detail?.kind === 'ignored') return { source: 'Not Applicable', value: undefined, notSent: true };
		if (detail?.kind === 'literal') return { source: 'Ollama Default', value: detail.value, notSent: false };
		if (detail?.kind === 'expression' || (detail?.kind === 'unset' && detail.runner)) return { source: 'Ollama Default', value: undefined, notSent: true };
		return { source: 'Not Configured', value: undefined, notSent: true };
	}
	const limit = limits[key];
	if (limit && typeof value === 'number') {
		const requested = key === 'compact_token_threshold' && value <= 0 ? defaults[key] : Math.trunc(value);
		const effective = Math.min(limit.max ?? Infinity, Math.max(limit.min ?? -Infinity, requested));
		if (effective !== value) source = 'Platform Default';
		value = effective;
	}
	return { source, value, notSent: false };
};

export const getParameterValue = (params: Record<string, any>, key: string) =>
	key.startsWith('custom_params.') ? params?.custom_params?.[key.slice(14)] : params?.[key];

/** Model metadata is a selectable alternative, not an automatically applied num_ctx. */
export const nativeSelectionCandidates = (native: Record<string, any>, sources: Record<string, string>, contextLength: number | null) => {
	if (native.num_ctx != null || !Number.isInteger(contextLength) || contextLength == null || contextLength <= 0) return { params: native, sources };
	return { params: { ...native, num_ctx: contextLength }, sources: { ...sources, num_ctx: 'Model Context Length' } };
};

/** Source clicks change provenance only. A numeric/text edit creates the local value separately. */
export const toggleBaseParameterSource = (local: Record<string, any>, key: string, admin: Record<string, any>, native: Record<string, any>) => {
	const selected = new Set<string>(local.model_file_params ?? []);
	if (selected.has(key)) selected.delete(key);
	else if (getParameterValue(local, key) != null) { /* Reset an explicit local override to inheritance. */ }
	else if (getParameterValue(admin, key) != null && getParameterValue(native, key) != null) selected.add(key);
	else return local; // No alternate source: never clone an inherited value.
	if (key.startsWith('custom_params.')) {
		const customParams = { ...(local.custom_params ?? {}) };
		delete customParams[key.slice(14)];
		return { ...local, custom_params: customParams, model_file_params: [...selected] };
	}
	return { ...local, [key]: null, model_file_params: [...selected] };
};

export const resolveNativeSelections = (values: Record<string, any>, sources: Record<string, string>, selected: string[], native: Record<string, any>, nativeSources: Record<string, string>) => {
	const params = mergeConfiguredParameters(values);
	const resolvedSources = { ...sources };
	for (const key of selected ?? []) {
		const value = getParameterValue(native, key);
		if (value == null) continue;
		if (key.startsWith('custom_params.')) params.custom_params = { ...(params.custom_params ?? {}), [key.slice(14)]: value };
		else params[key] = value;
		resolvedSources[key] = nativeSources[key] ?? 'Provider Default';
	}
	return { params, sources: resolvedSources };
};

export const compareParameter = (value: any, native: any): 'below' | 'above' | 'different' | '' => {
	if (value == null || native == null || JSON.stringify(value) === JSON.stringify(native)) return '';
	if (typeof value === 'number' && typeof native === 'number') return value < native ? 'below' : value > native ? 'above' : '';
	return 'different';
};

const luminance = (hex: string) => {
	const value = /^#[0-9a-f]{6}$/i.test(hex) ? hex : '#ffffff';
	const rgb = [1, 3, 5].map((index) => parseInt(value.slice(index, index + 2), 16) / 255)
		.map((channel) => channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4);
	return rgb[0] * 0.2126 + rgb[1] * 0.7152 + rgb[2] * 0.0722;
};
export const parameterComparisonColors = (background: string, custom: Record<string, unknown> = {}) => {
	const bg = luminance(background);
	const choose = (candidates: string[]) => candidates.find((color) => {
		const fg = luminance(color);
		return (Math.max(bg, fg) + 0.05) / (Math.min(bg, fg) + 0.05) >= 4.5;
	}) ?? (bg > 0.179 ? '#000000' : '#ffffff');
	const valid = (value: unknown): value is string => typeof value === 'string' && /^#[0-9a-f]{6}$/i.test(value);
	return {
		below: valid(custom.below) ? custom.below : choose(['#b45309', '#fbbf24', '#78350f', '#fef3c7']),
		above: valid(custom.above) ? custom.above : choose(['#1d4ed8', '#60a5fa', '#1e3a8a', '#dbeafe'])
	};
};
