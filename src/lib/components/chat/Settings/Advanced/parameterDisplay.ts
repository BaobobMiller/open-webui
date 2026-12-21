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
