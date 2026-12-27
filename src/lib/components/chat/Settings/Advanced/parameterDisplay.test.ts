import { describe, expect, it } from 'vitest';
import { filterParameterRows, isParameterConfigured, countModifiedParameters, resolveNativeSelections, compareParameter, parameterComparisonColors } from './parameterDisplay';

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

describe('administrator source selection', () => {
	it('uses live model-file values and preserves the administrator fallback on failed inspection', () => {
		const values = { num_ctx: 16384 };
		const sources = { num_ctx: 'Admin Default' };
		expect(resolveNativeSelections(values, sources, ['num_ctx'], { num_ctx: 40960 }, { num_ctx: 'Model File Default' }))
			.toEqual({ params: { num_ctx: 40960 }, sources: { num_ctx: 'Model File Default' } });
		expect(resolveNativeSelections(values, sources, ['num_ctx'], {}, {})).toEqual({ params: values, sources });
		expect(values.num_ctx).toBe(16384);
	});
	it('compares numeric values and treats non-numeric differences separately', () => {
		expect(compareParameter(16384, 40960)).toBe('below');
		expect(compareParameter(40960, 16384)).toBe('above');
		expect(compareParameter(0, 0)).toBe('');
		expect(compareParameter(false, true)).toBe('different');
	});
	it('selects background-aware colors and accepts administrator overrides', () => {
		expect(parameterComparisonColors('#ffffff')).not.toEqual(parameterComparisonColors('#121212'));
		expect(parameterComparisonColors('#121212', { below: '#123456' }).below).toBe('#123456');
	});
});
