import { describe, expect, it } from 'vitest';
import { filterParameterRows, isParameterConfigured, countModifiedParameters, resolveNativeSelections, nativeSelectionCandidates, toggleBaseParameterSource, compareParameter, parameterComparisonColors } from './parameterDisplay';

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
	it('switches admin and model sources without storing a copied number', () => {
		const admin = { num_ctx: 16384 };
		const candidate = nativeSelectionCandidates({}, {}, 40960);
		const initial = {};
		const selected = toggleBaseParameterSource(initial, 'num_ctx', admin, candidate.params);
		expect(selected).toEqual({ num_ctx: null, model_file_params: ['num_ctx'] });
		expect(resolveNativeSelections(admin, { num_ctx: 'Admin Default' }, selected.model_file_params, candidate.params, candidate.sources))
			.toEqual({ params: { num_ctx: 40960 }, sources: { num_ctx: 'Model Context Length' } });
		const reset = toggleBaseParameterSource(selected, 'num_ctx', admin, candidate.params);
		expect(reset).toEqual({ num_ctx: null, model_file_params: [] });
		expect(resolveNativeSelections(admin, { num_ctx: 'Admin Default' }, reset.model_file_params, candidate.params, candidate.sources).params).toEqual(admin);
		expect(initial).toEqual({});
	});
	it('uses explicit model file num_ctx before declared context capacity', () => {
		expect(nativeSelectionCandidates({ num_ctx: 8192 }, { num_ctx: 'Model File Default' }, 40960))
			.toEqual({ params: { num_ctx: 8192 }, sources: { num_ctx: 'Model File Default' } });
	});
	it('does not clone an administrator default if model metadata is absent, and resets manual overrides', () => {
		const admin = { num_ctx: 16384 };
		const local = {};
		expect(toggleBaseParameterSource(local, 'num_ctx', admin, {})).toBe(local);
		expect(toggleBaseParameterSource({ num_ctx: 12345 }, 'num_ctx', admin, {}))
			.toEqual({ num_ctx: null, model_file_params: [] });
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
