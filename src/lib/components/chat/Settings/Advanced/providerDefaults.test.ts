import { describe, expect, it } from 'vitest';
import { presentParameter, type ProviderDefaultDetail } from './parameterDisplay';

describe('release source defaults', () => {
	const defaults: Record<string, ProviderDefaultDetail> = {
		temperature: { kind: 'literal', value: 0.8 },
		min_p: { kind: 'literal', value: 0 },
		num_ctx: { kind: 'expression', fallback: 4096 },
		stop: { kind: 'unset' },
		use_mmap: { kind: 'unset', runner: true },
		ignored: { kind: 'ignored' }
	};
	const present = (key: string, params = {}, sources = {}, restrictions = {}) =>
		presentParameter(key, params, sources, 'Admin Model Override', restrictions, {}, {}, {}, defaults);
	it('displays literal initializers without inserting a request parameter', () => {
		const params = Object.freeze({});
		expect(present('temperature', params)).toEqual({ source: 'Provider Default', value: 0.8, notSent: false });
		expect(present('min_p', params)).toEqual({ source: 'Provider Default', value: 0, notSent: false });
		expect(params).toEqual({});
	});
	it('preserves model, administrator and capability decisions', () => {
		expect(present('temperature', { temperature: 0.4 }, { temperature: 'Model File Default' }).value).toBe(0.4);
		expect(present('temperature', { temperature: 0.2 }, { temperature: 'Admin Default' }).source).toBe('Admin Default');
		expect(present('temperature', {}, {}, { temperature: { mode: 'omit' } }).source).toBe('Not Applicable');
	});
	it('does not confuse environment fallback, unset, and ignored options', () => {
		expect(present('num_ctx')).toEqual({ source: 'Provider Default', value: undefined, notSent: true });
		expect(present('use_mmap').source).toBe('Provider Default');
		expect(present('stop').source).toBe('Not Configured');
		expect(present('ignored').source).toBe('Not Applicable');
		expect(present('unrecognized').source).toBe('Not Configured');
	});
});
