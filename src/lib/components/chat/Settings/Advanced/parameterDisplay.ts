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
				result[key] = { ...(result[key] ?? {}), ...value };
			} else result[key] = value;
		}
	}
	return result;
};
