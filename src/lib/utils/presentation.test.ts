import { afterEach, describe, expect, it, vi } from 'vitest';
import css from '../../app.css?raw';
import { applyPresentation, presentationFields, readPresentationDefaults } from './presentation';

const installStyles = () => {
	const defaults = new Map(
		[...css.matchAll(/^\s*(--bao-default-[\w-]+): ([^;]+);/gm)].map((match) => [match[1], match[2]])
	);
	const applied = new Map<string, string>();
	vi.stubGlobal('document', {
		documentElement: {
			style: {
				setProperty: (key: string, value: string) => applied.set(key, value),
				removeProperty: (key: string) => applied.delete(key)
			}
		}
	});
	vi.stubGlobal('getComputedStyle', () => ({
		getPropertyValue: (key: string) => defaults.get(key) ?? ''
	}));
	return applied;
};

afterEach(() => vi.unstubAllGlobals());

describe('shared presentation preferences', () => {
	it('uses unique registry fields and valid CSS defaults for each', () => {
		installStyles();
		const fields = presentationFields.map((field) => field.key);
		expect(new Set(fields).size).toBe(fields.length);
		expect(Object.keys(readPresentationDefaults())).toEqual(fields);
		for (const key of fields) {
			expect(css).toContain(`--bao-${key}: var(--bao-default-${key})`);
		}
	});

	it('applies only allowed values with their registered units and clears reset properties', () => {
		const applied = installStyles();
		applyPresentation(readPresentationDefaults());
		expect(applied.size).toBe(presentationFields.length);
		applyPresentation({
			'nesting-indent': 1.5,
			'modal-width-md': 60,
			'setting-heading-decoration': 'none',
			'setting-row-height': -1,
			'setting-font-size': 'url(https://example.com)',
			unregistered: 'red'
		});
		expect(Object.fromEntries(applied)).toEqual({
			'--bao-nesting-indent': '1.5rem',
			'--bao-setting-heading-decoration': 'none',
			'--bao-modal-width-md': '60rem'
		});
		applyPresentation(null);
		expect(applied.size).toBe(0);
	});
});
