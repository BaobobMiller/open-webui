import { describe, expect, it } from 'vitest';
import { filterParameterRows, isParameterConfigured, countModifiedParameters } from './parameterDisplay';

describe('model parameter display', () => {
	const rows = [{ key: 'unset' }, { key: 'zero' }, { key: 'disabled' }, { key: 'empty' }, { key: 'missing' }];
	const params = Object.freeze({ unset: null, zero: 0, disabled: false, empty: '' });
	it('shows the full permitted catalog by default without populating unset values', () => {
		expect(filterParameterRows(rows, params, false)).toEqual(rows);
		expect(params).toEqual({ unset: null, zero: 0, disabled: false, empty: '' });
	});
	it('shows only explicit overrides, including zero, false and empty strings', () => {
		expect(filterParameterRows(rows, params, true).map((row) => row.key)).toEqual(['zero', 'disabled', 'empty']);
	});
	it('handles absent configuration and restores the same catalog when switching back', () => {
		expect(filterParameterRows(rows, undefined, true)).toEqual([]);
		expect(filterParameterRows(rows, params, false)).toEqual(rows);
		expect(isParameterConfigured(params, 'missing')).toBe(false);
	});
});

describe('modified parameter summary', () => {
	it('counts explicit zero and false, custom names, and omits empty or separate settings', () => {
		const params = Object.freeze({
			system: 'prompt', model_controls: { preset: {} }, temperature: 0, think: false,
			unset: null, blank: '', custom_params: { custom: 0, '  ': false, another: false }
		});
		expect(countModifiedParameters(params)).toBe(4);
		expect(countModifiedParameters(undefined)).toBe(0);
		expect(countModifiedParameters({ custom_params: null })).toBe(0);
	});
});
