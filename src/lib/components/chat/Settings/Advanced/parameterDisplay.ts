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
			if (value == null) continue;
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
export const presentParameter = (
	key: string, params: Record<string, any>, sources: Record<string, string>,
	localSource: string, restrictions: Record<string, any>,
	warnings: Record<string, string>, defaults: Record<string, any>,
	limits: Record<string, { min?: number; max?: number }>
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
	if (value == null) return { source: 'Not Configured', value: undefined, notSent: true };
	const limit = limits[key];
	if (limit && typeof value === 'number') {
		const requested = key === 'compact_token_threshold' && value <= 0 ? defaults[key] : Math.trunc(value);
		const effective = Math.min(limit.max ?? Infinity, Math.max(limit.min ?? -Infinity, requested));
		if (effective !== value) source = 'Platform Default';
		value = effective;
	}
	return { source, value, notSent: false };
};
