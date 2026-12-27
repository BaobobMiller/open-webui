<script lang="ts">
	import Switch from '$lib/components/common/Switch.svelte';
	import Tooltip from '$lib/components/common/Tooltip.svelte';
	import XMark from '$lib/components/icons/XMark.svelte';
	import Plus from '$lib/components/icons/Plus.svelte';
	import TTSVoiceInput from '$lib/components/workspace/Models/TTSVoiceInput.svelte';
	import type { i18n as i18nType } from 'i18next';
	import { getContext } from 'svelte';
	import type { Writable } from 'svelte/store';
	import { config } from '$lib/stores';
	import { themeBackground } from '$lib/utils/theme';
	import { isParameterConfigured, parameterSource, presentParameter, OVERRIDE_SOURCES, getParameterValue, compareParameter, parameterComparisonColors, type ProviderDefaultProfile } from './parameterDisplay';

	const i18n = getContext<Writable<i18nType>>('i18n');

	export let onChange: (params: any) => void = () => {};
	export let onParamChange: (key: string, value: unknown) => void = () => {};

	export let admin = false;
	// Allows parameters outside the built-in list (saved to params.custom_params).
	export let custom = false;
	// Retained for callers using the old layout API; all panels now adapt to their content.
	export let layout: 'stack' | 'grid' = 'stack';
	export let localSource = 'User Override';
	export let baseSourceSelection = false;
	export let selectedModelFileParams: string[] = [];
	export let nativeParams: Record<string, any> = {};
	export let nativeSources: Record<string, string> = {};
	export let providerProfile: ProviderDefaultProfile | null = null;
	export let adminParams: Record<string, any> = {};
	export let onSourceToggle: (key: string) => void = () => {};

	export let params: any = {};
	export let parameterSources: Record<string, string> = {};
	export let parameterRestrictions: Record<string, any> = {};
	export let parameterOptions: Record<string, any[]> = {};
	export let parameterWarnings: Record<string, string> = {};
	$: if (params) {
		onChange(params);
	}

	type ModelParam = {
		key: string;
		label: string;
		tip: string;
		placeholder?: string;
		kind: 'number' | 'bool' | 'text';
		initial: unknown;
		min?: number;
		max?: number;
		rangeStep?: number;
		step?: number | 'any';
		open?: boolean;
		suggestions?: string[];
		ollama?: boolean;
		adminOnly?: boolean;
	};

	// Model parameters. Full catalog by default; compact view shows configured overrides.
	let modelParams: ModelParam[] = [];
	$: modelParams = [
		{
			key: 'temperature',
			label: $i18n.t('settings.personal.general.parameters.temperature.label'),
			tip: $i18n.t('settings.personal.general.parameters.temperature.description'),
			kind: 'number',
			initial: 0.8,
			min: 0,
			max: 2,
			rangeStep: 0.05,
			step: 'any'
		},
		{
			key: 'max_tokens',
			label: $i18n.t('settings.personal.general.parameters.maxTokens.label'),
			tip: $i18n.t(
				'This option sets the maximum number of tokens the model can generate in its response. Increasing this limit allows the model to provide longer answers, but it may also increase the likelihood of unhelpful or irrelevant content being generated.'
			),
			kind: 'number',
			initial: 128,
			min: -2,
			max: 131072,
			rangeStep: 1,
			step: 1,
			open: true
		},
		{
			key: 'top_k',
			label: $i18n.t('settings.personal.general.parameters.topK.label'),
			tip: $i18n.t(
				'Reduces the probability of generating nonsense. A higher value (e.g. 100) will give more diverse answers, while a lower value (e.g. 10) will be more conservative.'
			),
			kind: 'number',
			initial: 40,
			min: 0,
			max: 1000,
			rangeStep: 1,
			step: 1
		},
		{
			key: 'top_p',
			label: $i18n.t('settings.personal.general.parameters.topP.label'),
			tip: $i18n.t(
				'Works together with top-k. A higher value (e.g., 0.95) will lead to more diverse text, while a lower value (e.g., 0.5) will generate more focused and conservative text.'
			),
			kind: 'number',
			initial: 0.9,
			min: 0,
			max: 1,
			rangeStep: 0.05,
			step: 'any'
		},
		{
			key: 'min_p',
			label: $i18n.t('settings.personal.general.parameters.minP.label'),
			tip: $i18n.t(
				'Alternative to the top_p, and aims to ensure a balance of quality and variety. The parameter p represents the minimum probability for a token to be considered, relative to the probability of the most likely token. For example, with p=0.05 and the most likely token having a probability of 0.9, logits with a value less than 0.045 are filtered out.'
			),
			kind: 'number',
			initial: 0,
			min: 0,
			max: 1,
			rangeStep: 0.05,
			step: 'any'
		},
		{
			key: 'frequency_penalty',
			label: $i18n.t('settings.personal.general.parameters.frequencyPenalty.label'),
			tip: $i18n.t(
				'Sets a scaling bias against tokens to penalize repetitions, based on how many times they have appeared. A higher value (e.g., 1.5) will penalize repetitions more strongly, while a lower value (e.g., 0.9) will be more lenient. At 0, it is disabled.'
			),
			kind: 'number',
			initial: 1.1,
			min: -2,
			max: 2,
			rangeStep: 0.05,
			step: 'any'
		},
		{
			key: 'presence_penalty',
			label: $i18n.t('settings.personal.general.parameters.presencePenalty.label'),
			tip: $i18n.t(
				'Sets a flat bias against tokens that have appeared at least once. A higher value (e.g., 1.5) will penalize repetitions more strongly, while a lower value (e.g., 0.9) will be more lenient. At 0, it is disabled.'
			),
			kind: 'number',
			initial: 0,
			min: -2,
			max: 2,
			rangeStep: 0.05,
			step: 'any'
		},
		{
			key: 'seed',
			placeholder: $i18n.t('Enter Seed'),
			label: $i18n.t('settings.personal.general.parameters.seed.label'),
			tip: $i18n.t('settings.personal.general.parameters.seed.description'),
			kind: 'number',
			initial: 0,
			step: 1,
			open: true,
			min: 0
		},
		{
			key: 'stop',
			placeholder: $i18n.t('Enter stop sequence'),
			label: $i18n.t('settings.personal.general.parameters.stopSequence.label'),
			tip: $i18n.t('settings.personal.general.parameters.stopSequence.description'),
			kind: 'text',
			initial: ''
		},
		{
			key: 'reasoning_effort',
			placeholder: $i18n.t('Enter reasoning effort'),
			label: $i18n.t('settings.personal.general.parameters.reasoningEffort.label'),
			tip: $i18n.t('settings.personal.general.parameters.reasoningEffort.description'),
			kind: 'text',
			initial: 'medium',
			suggestions: ['none', 'minimal', 'low', 'medium', 'high']
		},
		{
			key: 'logit_bias',
			placeholder: $i18n.t(
				'Enter comma-separated "token:bias_value" pairs (example: 5432:100, 413:-100)'
			),
			label: $i18n.t('settings.personal.general.parameters.logitBias.label'),
			tip: $i18n.t(
				'Boosting or penalizing specific tokens for constrained responses. Bias values will be clamped between -100 and 100 (inclusive). (Default: none)'
			),
			kind: 'text',
			initial: ''
		},
		{
			key: 'mirostat',
			label: $i18n.t('settings.personal.general.parameters.mirostat.label'),
			tip: $i18n.t('Enable Mirostat sampling for controlling perplexity.'),
			kind: 'number',
			initial: 0,
			min: 0,
			max: 2,
			rangeStep: 1,
			step: 1
		},
		{
			key: 'mirostat_eta',
			label: $i18n.t('settings.personal.general.parameters.mirostatEta.label'),
			tip: $i18n.t(
				'Influences how quickly the algorithm responds to feedback from the generated text. A lower learning rate will result in slower adjustments, while a higher learning rate will make the algorithm more responsive.'
			),
			kind: 'number',
			initial: 0.1,
			min: 0,
			max: 1,
			rangeStep: 0.05,
			step: 'any'
		},
		{
			key: 'mirostat_tau',
			label: $i18n.t('settings.personal.general.parameters.mirostatTau.label'),
			tip: $i18n.t(
				'Controls the balance between coherence and diversity of the output. A lower value will result in more focused and coherent text.'
			),
			kind: 'number',
			initial: 5,
			min: 0,
			max: 10,
			rangeStep: 0.5,
			step: 'any'
		},
		{
			key: 'repeat_last_n',
			label: $i18n.t('settings.personal.general.parameters.repeatLastN.label'),
			tip: $i18n.t('Sets how far back for the model to look back to prevent repetition.'),
			kind: 'number',
			initial: 64,
			min: -1,
			max: 128,
			rangeStep: 1,
			step: 1
		},
		{
			key: 'tfs_z',
			label: $i18n.t('settings.personal.general.parameters.tfsZ.label'),
			tip: $i18n.t(
				'Tail free sampling is used to reduce the impact of less probable tokens from the output. A higher value (e.g., 2.0) will reduce the impact more, while a value of 1.0 disables this setting.'
			),
			kind: 'number',
			initial: 1,
			min: 0,
			max: 2,
			rangeStep: 0.05,
			step: 'any'
		},
		{
			key: 'repeat_penalty',
			label: $i18n.t('settings.personal.general.parameters.repeatPenalty.label'),
			tip: $i18n.t(
				'Control the repetition of token sequences in the generated text. A higher value (e.g., 1.5) will penalize repetitions more strongly, while a lower value (e.g., 1.1) will be more lenient. At 1, it is disabled.'
			),
			kind: 'number',
			initial: 1.1,
			min: -2,
			max: 2,
			rangeStep: 0.05,
			step: 'any'
		},
		{
			key: 'think',
			placeholder: $i18n.t("e.g. 'low', 'medium', 'high'"),
			label: $i18n.t('settings.personal.general.parameters.think.label'),
			tip: $i18n.t('settings.personal.general.parameters.ollama.description'),
			kind: 'text',
			initial: true,
			suggestions: ['true', 'false', 'low', 'medium', 'high'],
			ollama: true
		},
		{
			key: 'format',
			placeholder: $i18n.t('e.g. "json" or a JSON schema'),
			label: $i18n.t('settings.personal.general.parameters.format.label'),
			tip: $i18n.t('The format to return a response in. Format can be json or a JSON schema.'),
			kind: 'text',
			initial: 'json',
			suggestions: ['json'],
			ollama: true
		},
		{
			key: 'num_keep',
			label: $i18n.t('settings.personal.general.parameters.numKeep.label'),
			tip: $i18n.t(
				'This option controls how many tokens are preserved when refreshing the context. For example, if set to 2, the last 2 tokens of the conversation context will be retained. Preserving context can help maintain the continuity of a conversation, but it may reduce the ability to respond to new topics.'
			),
			kind: 'number',
			initial: 24,
			min: -1,
			max: 10240000,
			rangeStep: 1,
			step: 1,
			open: true,
			ollama: true
		},
		{
			key: 'num_ctx',
			label: $i18n.t('settings.personal.general.parameters.numCtx.label'),
			tip: $i18n.t('Sets the size of the context window used to generate the next token.'),
			kind: 'number',
			initial: 2048,
			min: -1,
			max: 10240000,
			rangeStep: 1,
			step: 1,
			open: true,
			ollama: true
		},
		{
			key: 'num_batch',
			label: $i18n.t('settings.personal.general.parameters.numBatch.label'),
			tip: $i18n.t(
				'The batch size determines how many text requests are processed together at once. A higher batch size can increase the performance and speed of the model, but it also requires more memory.'
			),
			kind: 'number',
			initial: 512,
			min: 256,
			max: 8192,
			rangeStep: 256,
			step: 1,
			open: true,
			ollama: true
		},
		{
			key: 'use_mmap',
			label: $i18n.t('settings.personal.general.parameters.useMmap.label'),
			tip: $i18n.t(
				'Enable Memory Mapping (mmap) to load model data. This option allows the system to use disk storage as an extension of RAM by treating disk files as if they were in RAM. This can improve model performance by allowing for faster data access. However, it may not work correctly with all systems and can consume a significant amount of disk space.'
			),
			kind: 'bool',
			initial: true,
			ollama: true,
			adminOnly: true
		},
		{
			key: 'use_mlock',
			label: $i18n.t('settings.personal.general.parameters.useMlock.label'),
			tip: $i18n.t(
				"Enable Memory Locking (mlock) to prevent model data from being swapped out of RAM. This option locks the model's working set of pages into RAM, ensuring that they will not be swapped out to disk. This can help maintain performance by avoiding page faults and ensuring fast data access."
			),
			kind: 'bool',
			initial: true,
			ollama: true,
			adminOnly: true
		},
		{
			key: 'num_thread',
			label: $i18n.t('settings.personal.general.parameters.numThread.label'),
			tip: $i18n.t(
				'Set the number of worker threads used for computation. This option controls how many threads are used to process incoming requests concurrently. Increasing this value can improve performance under high concurrency workloads but may also consume more CPU resources.'
			),
			kind: 'number',
			initial: 2,
			min: 1,
			max: 256,
			rangeStep: 1,
			step: 1,
			ollama: true,
			adminOnly: true
		},
		{
			key: 'num_gpu',
			label: $i18n.t('settings.personal.general.parameters.numGpu.label'),
			tip: $i18n.t(
				'Set the number of layers, which will be off-loaded to GPU. Increasing this value can significantly improve performance for models that are optimized for GPU acceleration but may also consume more power and GPU resources.'
			),
			kind: 'number',
			initial: 0,
			min: 0,
			max: 256,
			rangeStep: 1,
			step: 1,
			ollama: true,
			adminOnly: true
		},
		{
			key: 'keep_alive',
			placeholder: $i18n.t("e.g. '30s','10m'. Valid time units are 's', 'm', 'h'."),
			label: $i18n.t('settings.personal.general.parameters.keepAlive.label'),
			tip: $i18n.t(
				'This option controls how long the model will stay loaded into memory following the request (default: 5m)'
			),
			kind: 'text',
			initial: '5m',
			suggestions: ['5m', '30m', '1h', '-1'],
			ollama: true,
			adminOnly: true
		}
	];

	// Name and value suggestions for provider parameters that are not built in.
	const customSuggestions: Record<string, string[]> = {
		service_tier: ['auto', 'default', 'flex', 'priority'],
		reasoning: ['{"effort":"low"}', '{"effort":"medium"}', '{"effort":"high"}'],
		verbosity: ['low', 'medium', 'high'],
		text: ['{"verbosity":"low"}', '{"verbosity":"medium"}', '{"verbosity":"high"}'],
		max_completion_tokens: [],
		max_output_tokens: [],
		parallel_tool_calls: ['true', 'false'],
		tool_choice: ['auto', 'none', 'required'],
		response_format: ['{"type":"text"}', '{"type":"json_object"}'],
		repetition_penalty: [],
		logprobs: ['true', 'false'],
		top_logprobs: [],
		prompt_cache_key: [],
		store: ['true', 'false'],
		provider: ['{"sort":"price"}', '{"sort":"throughput"}', '{"sort":"latency"}'],
		num_predict: []
	};

	const pickerId = `params-${Math.random().toString(36).slice(2)}`;

	let showOnlyChanges = false;
	$: available = modelParams.filter((param) => admin || !param.adminOnly);
	const makeChanged = (values: any, sources: Record<string, string>, local: string, restrictions: Record<string, any>, warnings: Record<string, string>, selected: string[]) =>
		(key: string) => !!restrictions[key] || !!warnings[key] || selected.includes(key) || OVERRIDE_SOURCES.includes(parameterSource(key, values, sources, local));
	$: changed = makeChanged(params, parameterSources, localSource, parameterRestrictions, parameterWarnings, selectedModelFileParams);
	$: visibleParams = showOnlyChanges ? available.filter((p) => changed(p.key)) : available;
	$: customParams = custom && admin ? Object.keys(params?.custom_params ?? {}) : [];
	// WebUI-specific controls are separately rendered but share the same display filter.
	$: coreParams = [
		{ key: 'stream_response', label: $i18n.t('settings.personal.general.parameters.streamChatResponse.label'), initial: platformDefaults.stream_response },
		...(admin ? [{ key: 'stream_delta_chunk_size', label: $i18n.t('settings.personal.general.parameters.streamDeltaChunkSize.label'), initial: platformDefaults.stream_delta_chunk_size }] : []),
		...(admin && $config?.features?.enable_context_compaction ? [{ key: 'compact_token_threshold', label: $i18n.t('settings.personal.general.parameters.contextCompactionThreshold.label'), initial: platformDefaults.compact_token_threshold }] : []),
		{ key: 'function_calling', label: $i18n.t('settings.personal.general.parameters.functionCalling.label'), initial: platformDefaults.function_calling },
		{ key: 'reasoning_tags', label: $i18n.t('settings.personal.general.parameters.reasoningTags.label'), initial: ['', ''] }
	];
	const customParameterOption = '__bao_add_custom_parameter__';
	let addingCustomFromPicker = false;
	$: nameOptions = [
		...coreParams.filter((param) => !parameterRestrictions[param.key] && !isParameterConfigured(params, param.key)).map((param) => ({ id: param.key, name: param.label, description: '' })),
		...available.filter((param) => !parameterRestrictions[param.key] && !isParameterConfigured(params, param.key)).map((param) => ({ id: param.key, name: labelOf(param), description: param.tip })),
		...(custom && admin ? [{ id: customParameterOption, name: $i18n.t('Add Custom Parameter'), description: '' }] : [])
	];
	$: reservedNames = new Set([...modelParams.map((param) => param.key), 'stream_response', 'stream_delta_chunk_size', 'compact_token_threshold', 'function_calling', 'reasoning_tags', 'custom_params', 'model_file_params']);
	$: customNameOptions = custom && admin
		? Object.keys(customSuggestions).filter((name) => !reservedNames.has(name) && !customParams.includes(name)).map((name) => ({ id: name, name }))
		: [];
	const suggestionItems = (options: string[]) =>
		options.map((option) => ({ id: option, name: option }));

	const isInherited = (key: string) => !!parameterSources[key] && parameterSources[key] !== localSource;
	let platformDefaults: Record<string, any> = {};
	let platformLimits: Record<string, { min?: number; max?: number }> = {};
	$: platformDefaults = $config?.parameter_profile?.defaults ?? {};
	$: platformLimits = $config?.parameter_profile?.limits ?? {};
	const makePresentation = (values: any, sources: Record<string, string>, local: string, restrictions: Record<string, any>, warnings: Record<string, string>, defaults: Record<string, any>, limits: Record<string, { min?: number; max?: number }>, profile: ProviderDefaultProfile | null) =>
		(key: string) => presentParameter(key, values, sources, local, restrictions, warnings, defaults, limits, profile?.options ?? {});
	$: presentationFor = makePresentation(params, parameterSources, localSource, parameterRestrictions, parameterWarnings, platformDefaults, platformLimits, providerProfile);
	const sourceName = (source: string) => source === 'Model File Default' ? 'Model File' : source;
	$: comparisonColors = parameterComparisonColors($themeBackground, ($config?.ui?.default_interface_settings?.parameterComparisonColors ?? {}) as Record<string, unknown>);
	const comparisonFor = (enabled: boolean, native: Record<string, any>, admin: Record<string, any>, values: Record<string, any>, restrictions: Record<string, any>, selected: string[], sources: Record<string, string>) =>
		(key: string) => {
			const nativeValue = getParameterValue(native, key);
			const adminValue = getParameterValue(admin, key);
			const both = nativeValue != null && adminValue != null;
			const localOverride = sources[key] === 'Admin Model Override';
			return {
				toggle: enabled && !restrictions[key] && (selected.includes(key) || both || localOverride),
				unavailable: enabled && selected.includes(key) && nativeValue == null,
				both,
				sourceOnly: enabled && (key === 'num_ctx' || adminValue != null || nativeValue != null || localOverride),
				direction: enabled && !restrictions[key] ? compareParameter(getParameterValue(values, key), nativeValue) : '',
				native: nativeValue,
				admin: adminValue
			};
		};
	$: comparison = comparisonFor(baseSourceSelection, nativeParams, adminParams, params, parameterRestrictions, selectedModelFileParams, parameterSources);
	const comparisonMark = (direction: string) => direction === 'below' ? ' ↓' : direction === 'above' ? ' ↑' : direction === 'different' ? ' ≠' : '';
	const comparisonColor = (direction: string, colors: { below: string; above: string }) => direction === 'below' || direction === 'above' ? colors[direction] : undefined;
	const valueText = (key: string, value: any) => {
		if (typeof value === 'boolean') return $i18n.t(value ? (key === 'stream_response' ? 'On' : 'Enabled') : (key === 'stream_response' ? 'Off' : 'Disabled'));
		if (key === 'function_calling' && typeof value === 'string') return $i18n.t(value === 'native' ? 'Native' : value === 'legacy' ? 'Legacy' : value);
		return typeof value === 'object' && value !== null ? JSON.stringify(value) : String(value ?? '');
	};
	const providerTip = (key: string, profile: ProviderDefaultProfile | null) => {
		const detail = profile?.options?.[key.startsWith('custom_params.') ? key.slice(14) : key];
		if (!detail) return '';
		const parts = [`Ollama v${profile?.version}: release-source initializer, separate from configured values sent by Platform 1.`];
		if (detail.kind === 'literal') parts.push(`Initial value: ${valueText(key, detail.value)}.`);
		if (detail.expression) parts.push(`Resolved by Ollama: ${detail.expression}.`);
		if (detail.fallback != null) parts.push(`Source fallback: ${detail.fallback} (not verified on this server).`);
		if (detail.environment) parts.push(`Server environment: ${detail.environment}.`);
		if (detail.runner) parts.push('The runner may resolve or adjust this setting at load time.');
		if (detail.kind === 'ignored') parts.push('The release source explicitly identifies this option as ignored.');
		if (detail.kind === 'unset') parts.push('No explicit value in the initializer.');
		return parts.join(' ');
	};
	const sourceTip = (source: string) => source === 'Not Configured' ? 'No known applicable default or configured override; no value is sent by Platform 1.' : source === 'Not Applicable' ? 'A verified model limitation prevents this parameter from being sent.' : source === 'Model File Default' ? 'Reported in the model file.' : source === 'Model Context Length' ? 'Context length declared by the model in Ollama show; selected explicitly as num_ctx, not the server runtime default.' : source === 'Ollama Default' ? 'Reported by Ollama or extracted from its exact release source.' : source === 'Provider Default' ? 'Reported by the provider.' : source === 'Platform Default' ? 'Applied by the platform when no override is configured.' : source === 'Model Capability' ? 'A verified model limitation affects this setting.' : 'Source of the current configured value.';

	// Size the shared right-hand cells from their actual contents, not their allocated width.
	function adaptiveColumns(node: HTMLElement) {
		const canvas = document.createElement('canvas');
		const ctx = canvas.getContext('2d');
		let frame = 0;
		const textWidth = (element: HTMLElement, text: string) => {
			const style = getComputedStyle(element);
			if (!ctx) return 0;
			ctx.font = [style.fontStyle, style.fontWeight, style.fontSize, style.fontFamily].join(' ');
			return ctx.measureText(text.trim()).width + (parseFloat(style.letterSpacing) || 0) * Math.max(0, text.trim().length - 1);
		};
		const measure = () => {
			frame = 0;
			if (!node.clientWidth) return;
			let labelWidth = 0;
			let cellWidth = 0;
			for (const label of node.querySelectorAll<HTMLElement>('.parameter-label')) {
				labelWidth = Math.max(labelWidth, textWidth(label, label.textContent ?? ''));
			}
			for (const cell of node.querySelectorAll<HTMLElement>('.parameter-status, .parameter-readout')) {
				const action = cell.querySelector('button');
				const actionWidth = action ? action.getBoundingClientRect().width + 4 : 0;
				cellWidth = Math.max(cellWidth, textWidth(cell, cell.textContent ?? '') + actionWidth);
			}
			for (const child of node.querySelectorAll<HTMLElement>('.parameter-child')) {
				const controls = Array.from(child.querySelectorAll<HTMLInputElement | HTMLSelectElement>('input:not([type=range]), select'));
				const controlsWidth = controls.reduce((width, control) => {
					const value = control instanceof HTMLSelectElement
						? control.selectedOptions[0]?.text ?? control.value
						: control.value || control.placeholder;
					const extra = control instanceof HTMLSelectElement || control.type === 'number' ? 24 : 8;
					return width + textWidth(control, value ?? '') + extra;
				}, 0) + Math.max(0, controls.length - 1) * 8;
				cellWidth = Math.max(cellWidth, controlsWidth);
				for (const toggle of child.querySelectorAll<HTMLElement>('.parameter-toggle')) {
					const label = toggle.querySelector('span');
					const control = toggle.querySelector('div');
					if (label && control) cellWidth = Math.max(cellWidth, textWidth(label, label.textContent ?? '') + control.getBoundingClientRect().width + 8);
				}
			}
			// A long value can use the full single-column row without overflowing the panel.
			const width = Math.ceil(Math.min(node.clientWidth, cellWidth + 8));
			const gap = parseFloat(getComputedStyle(node).columnGap) || 0;
			const required = labelWidth + width + 16;
			const columns = node.clientWidth >= 2 * required + gap ? '2' : '1';
			if (node.dataset.columns !== columns) node.dataset.columns = columns;
			const cellWidthStyle = `${width}px`;
			if (node.style.getPropertyValue('--parameter-cell-width') !== cellWidthStyle) node.style.setProperty('--parameter-cell-width', cellWidthStyle);
		};
		const schedule = () => { if (!frame) frame = requestAnimationFrame(measure); };
		const resize = new ResizeObserver(schedule);
		resize.observe(node);
		const mutation = new MutationObserver(schedule);
		mutation.observe(node, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['value', 'selected'] });
		node.addEventListener('input', schedule);
		node.addEventListener('change', schedule);
		document.fonts?.addEventListener('loadingdone', schedule);
		schedule();
		return { destroy() { resize.disconnect(); mutation.disconnect(); node.removeEventListener('input', schedule); node.removeEventListener('change', schedule); document.fonts?.removeEventListener('loadingdone', schedule); if (frame) cancelAnimationFrame(frame); } };
	}

	const labelOf = (param: ModelParam) => param.ollama
		? `${param.label} (${$i18n.t('settings.personal.general.parameters.ollama.label')})`
		: param.label;

	const setParam = (key: string, value: unknown) => {
		if (parameterRestrictions[key] || (value != null && parameterOptions[key]?.length && !parameterOptions[key].includes(value))) return;
		params = { ...params, [key]: value };
		onParamChange(key, value);
	};

	const setCustom = (value: Record<string, unknown>) => {
		params = { ...params, custom_params: value };
		onParamChange('custom_params', value);
	};

	// Reject a fraction in a step="1" field instead of keeping or rounding it ("32.767" is usually 32767).
	const setNumber = (key: string, event: Event) => {
		const input = event.currentTarget as HTMLInputElement;
		if (input.value === '' || input.validity.stepMismatch || input.validity.badInput) {
			input.value = `${params[key] ?? ''}`;
			return;
		}
		setParam(key, input.valueAsNumber);
	};

	// think accepts booleans as well as effort strings.
	const toValue = (key: string, raw: string) =>
		key === 'think' && (raw === 'true' || raw === 'false') ? raw === 'true' : raw;

	// Accept a typed display name ("Temperature") as well as the key.
	let newName = '';
	const addParam = (name: string) => {
		if (custom && admin && (name === customParameterOption || name.trim() === $i18n.t('Add Custom Parameter'))) {
			newName = '';
			newCustomName = '';
			customNameError = '';
			addingCustomFromPicker = true;
			return;
		}
		const normalized = name.trim().toLowerCase();
		const param = available.find((item) => item.key === normalized || labelOf(item).toLowerCase() === normalized)
			?? coreParams.find((item) => item.key === normalized || item.label.toLowerCase() === normalized);
		if (!param || parameterRestrictions[param.key] || isParameterConfigured(params, param.key) || (param.initial == null && !parameterOptions[param.key]?.length)) return;
		newName = '';
		setParam(param.key, parameterOptions[param.key]?.[0] ?? param.initial);
	};

	let newCustomName = '';
	let customNameError = '';
	const addCustomParam = (raw: string) => {
		if (!custom || !admin) return;
		const name = raw.trim();
		if (!name) return;
		if (name === customParameterOption || reservedNames.has(name) || Object.hasOwn(params?.custom_params ?? {}, name)) {
			customNameError = $i18n.t('Parameter already exists');
			return;
		}
		customNameError = '';
		newCustomName = '';
		setCustom({ ...(params?.custom_params ?? {}), [name]: '' });
		addingCustomFromPicker = false;
	};

	const customText = (name: string) => {
		const value = params?.custom_params?.[name];
		return typeof value === 'object' && value !== null ? JSON.stringify(value) : `${value ?? ''}`;
	};

	const rowLabelClass =
		'self-start font-normal underline decoration-dotted decoration-base-400/70 underline-offset-4 dark:decoration-base-500';
	const buttonClass =
		'py-0.5 text-xs flex items-center justify-center whitespace-nowrap rounded-sm transition shrink-0 outline-hidden font-normal text-base-900 dark:text-base-100';
	const inputClass =
		'text-sm w-full text-center bg-transparent outline-hidden outline-none font-normal text-base-900 dark:text-base-100';
</script>

{#snippet rangeParam(param: ModelParam)}
	<div class="parameter-range flex mt-0.5 gap-x-2 gap-y-1">
		<div class="parameter-slider">
			<input
				type="range"
				aria-label={labelOf(param)}
				min={param.min}
				max={param.max}
				step={param.rangeStep}
				value={params[param.key]}
				on:input={(event) =>
					(params = { ...params, [param.key]: event.currentTarget.valueAsNumber })}
				on:change={() => onParamChange(param.key, params[param.key] ?? null)}
				class="w-full h-2 rounded-lg appearance-none cursor-pointer dark:bg-base-700"
			/>
		</div>
		<div class="parameter-range-cell">
			<input
				value={params[param.key]}
				on:change={(event) => setNumber(param.key, event)}
				type="number"
				aria-label={labelOf(param)}
				class="bg-transparent text-center w-full"
				min={param.min}
				max={param.open ? undefined : param.max}
				step={param.step ?? 'any'}
			/>
		</div>
	</div>
{/snippet}

{#snippet removableRow(key: string, label: string, tip: string, mono: boolean, onRemove: () => void)}
	{@const compare = comparison(key)}
	<Tooltip content={compare.unavailable ? $i18n.t('Selected model default unavailable; click to reset to the administrator default.') : compare.toggle ? `${$i18n.t('Admin Default')}: ${valueText(key, compare.admin)} · ${$i18n.t(sourceName(nativeSources[key] ?? 'Provider Default'))}: ${valueText(key, compare.native)}` : `${tip} ${providerTip(key, providerProfile)}`} placement="top-start" className="w-full inline-tooltip">
		<div class="parameter-heading">
			<span class="parameter-label {mono ? 'font-mono' : ''}">{label}</span>
			<div class="parameter-status flex items-center justify-center gap-1 whitespace-nowrap">
			{#if compare.toggle}
				<button type="button" class="text-xs" style:color={comparisonColor(compare.direction, comparisonColors)} on:click={() => onSourceToggle(key)}>{$i18n.t(sourceName(presentationFor(key).source))}{comparisonMark(compare.direction)}</button>
			{:else}
				<span class="text-xs" style:color={comparisonColor(compare.direction, comparisonColors)}>{$i18n.t(sourceName(presentationFor(key).source))}{comparisonMark(compare.direction)}</span>
			{/if}
			<button
				class="flex shrink-0 rounded-sm p-1 text-base-400 transition hover:text-base-700 dark:text-base-500 dark:hover:text-base-300"
				type="button"
				aria-label={`${$i18n.t('Remove')} ${label}`}
				on:click={onRemove}
			>
				<XMark className="size-3" strokeWidth="2" />
			</button></div>
		</div>
	</Tooltip>
{/snippet}

{#snippet defaultRow(key: string, label: string, tip: string, showValue: boolean, onClick: () => void, disabled: boolean = false)}
	{@const presentation = presentationFor(key)}
	{@const compare = comparison(key)}
	{@const value = presentation.notSent ? $i18n.t('Not Sent') : valueText(key, presentation.value)}
	{@const constrained = !presentation.notSent && params?.[key] != null && presentation.value !== params[key] && typeof presentation.value === 'number'}
	<Tooltip content={`${tip} ${$i18n.t(sourceTip(presentation.source))} ${providerTip(key, providerProfile)}${compare.unavailable ? ` ${$i18n.t('Selected model default unavailable; click to reset to the administrator default.')}` : compare.toggle && compare.both ? ` ${$i18n.t('Admin Default')}: ${valueText(key, compare.admin)} · ${$i18n.t(sourceName(nativeSources[key] ?? 'Provider Default'))}: ${valueText(key, compare.native)}. ${$i18n.t('Click to switch source.')}${nativeSources[key] === 'Model Context Length' ? ' ' + $i18n.t('Declared model context length, not the server default.') : ''}` : compare.toggle ? ' ' + $i18n.t('Click to reset to inherited settings.') : compare.sourceOnly ? ' ' + $i18n.t('No alternate model default is available.') : ''}${constrained ? ' ' + $i18n.t('The effective value is limited by the server configuration; the editable value below is the requested override.') : ''}`} placement="top-start" className="w-full inline-tooltip">
		<div class="parameter-heading">
			<span class="parameter-label {rowLabelClass}">{label}</span>
			<button class="parameter-status {buttonClass}" type="button" disabled={disabled || (compare.sourceOnly && !compare.toggle)} style:color={comparisonColor(compare.direction, comparisonColors)} aria-label={`${label}: ${$i18n.t(sourceName(presentation.source))} ${value}${comparisonMark(compare.direction)}`} on:click={() => compare.toggle ? onSourceToggle(key) : onClick()}>
				{$i18n.t(sourceName(presentation.source))}{comparisonMark(compare.direction)}
			</button>
		</div>
	</Tooltip>
	{#if showValue || presentation.notSent || constrained || !isParameterConfigured(params, key)}
		<div class="parameter-readout">{value}</div>
	{/if}
{/snippet}

{#snippet customParameterRows()}
	{#each (showOnlyChanges ? customParams.filter((name) => changed(`custom_params.${name}`)) : customParams) as name (name)}
		{@const options = customSuggestions[name] ?? []}
		<div>
			{@render removableRow(`custom_params.${name}`, name, '', true, () => {
				const { [name]: _, ...rest } = params.custom_params;
				setCustom(rest);
			})}
			{#if presentationFor(`custom_params.${name}`).notSent}<div class="parameter-readout">{$i18n.t('Not Sent')}</div>{/if}
			<div class="parameter-child">
			{#if options.length === 2 && options.includes('true') && options.includes('false')}
				<!-- Saved as text, as the old free-text field did. -->
				<div class="parameter-toggle flex items-center justify-center gap-2 mt-1 text-center">
					<span>
						{`${params.custom_params[name]}` === 'true' ? $i18n.t('Enabled') : $i18n.t('Disabled')}
					</span>
					<div class="flex justify-end">
						<Switch
							state={`${params.custom_params[name]}` === 'true'}
							on:change={(event) =>
								setCustom({ ...params.custom_params, [name]: event.detail ? 'true' : 'false' })}
							ariaLabel={name}
						/>
					</div>
				</div>
			{:else if options.length}
				<div
					class="parameter-value flex mt-0.5 text-sm"
					on:focusout={(event) => {
						const raw = (event.target as HTMLInputElement).value;
						if (raw !== undefined && raw !== customText(name)) setCustom({ ...params.custom_params, [name]: raw });
					}}
				>
					<TTSVoiceInput
						limit={null}
						showDescription
						popupClassName="max-w-[calc(100vw-1rem)] max-h-64 rounded-xl border border-base-200 bg-base-0 p-1 shadow-lg dark:border-base-800 dark:bg-base-850"
						id={`${pickerId}-custom-${name}`}
						value={customText(name)}
						voices={suggestionItems(options)}
						on:select={(event) => setCustom({ ...params.custom_params, [name]: event.detail.id })}
						placeholder={$i18n.t('Custom Parameter Value')}
					/>
				</div>
			{:else}
				<div class="flex mt-0.5 space-x-2">
					<input
						class={inputClass}
						type="text"
						autocomplete="off"
						placeholder={$i18n.t('Custom Parameter Value')}
						aria-label={name}
						value={customText(name)}
						on:change={(event) =>
							setCustom({ ...params.custom_params, [name]: event.currentTarget.value })}
					/>
				</div>
			{/if}
			</div>
		</div>
	{/each}
{/snippet}

{#snippet customParameterPicker()}
	<div class="flex items-center gap-2 py-0.5">
		<TTSVoiceInput
			limit={null}
			showDescription
			popupClassName="max-w-[calc(100vw-1rem)] max-h-64 rounded-xl border border-base-200 bg-base-0 p-1 shadow-lg dark:border-base-800 dark:bg-base-850"
			id={`${pickerId}-add-custom`}
			bind:value={newCustomName}
			voices={customNameOptions}
			placeholder={$i18n.t('Custom Parameter Name')}
			on:select={(event) => addCustomParam(event.detail.id)}
		/>
		<button type="button" class="bao-link-action shrink-0 text-xs" disabled={!newCustomName.trim()} on:click={() => addCustomParam(newCustomName)}>{$i18n.t('Add Custom Parameter')}</button>
	</div>
	{#if customNameError}<p role="alert" class="text-xs text-red-600 dark:text-red-400">{customNameError}</p>{/if}
{/snippet}

<div class="bao-setting-item-list">
	<div class="flex flex-wrap items-center justify-between gap-2 text-xs">
		<span class="text-base-800 dark:text-base-200">{$i18n.t('Parameter display')}</span>
		<div class="flex flex-wrap items-center gap-1" role="group" aria-label={$i18n.t('Parameter display')}>
			<button type="button" aria-pressed={!showOnlyChanges}
				class="rounded-md px-2 py-1 {!showOnlyChanges ? 'bg-base-200 dark:bg-base-700 font-medium' : 'text-base-500 dark:text-base-400'}"
				on:click={() => { showOnlyChanges = false; addingCustomFromPicker = false; customNameError = ''; }}>{$i18n.t('All parameters')}</button>
			<button type="button" aria-pressed={showOnlyChanges}
				class="rounded-md px-2 py-1 {showOnlyChanges ? 'bg-base-200 dark:bg-base-700 font-medium' : 'text-base-500 dark:text-base-400'}"
				on:click={() => { showOnlyChanges = true; newCustomName = ''; customNameError = ''; }}>{$i18n.t('Show only changes')}</button>
		</div>
	</div>
	<div class="bao-setting-description text-[0.6875rem] text-base-500 dark:text-base-400">
		{$i18n.t('Source labels identify the effective value. Not Sent means Platform 1 supplies no value for that parameter. Click a source to configure or reset an override.')}
	</div>
<div
	class="parameter-grid gap-x-5 pb-safe-bottom text-xs text-base-900 dark:text-base-100"
	use:adaptiveColumns
>
	<!-- Open WebUI's own settings use the same override filter. -->
	{#if !showOnlyChanges || changed('stream_response')}
	<div>
		{@render defaultRow(
			'stream_response', $i18n.t('settings.personal.general.parameters.streamChatResponse.label'),
			$i18n.t('settings.personal.general.parameters.streamChatResponse.description'),
			true,
			() =>
				setParam(
					'stream_response',
					(params?.stream_response ?? null) === null ? platformDefaults.stream_response : params.stream_response ? false : isInherited('stream_response') ? true : null
				)
		)}
	</div>

	{/if}
	{#if admin && (!showOnlyChanges || changed('stream_delta_chunk_size'))}
		<div>
			{@render defaultRow(
				'stream_delta_chunk_size', $i18n.t('settings.personal.general.parameters.streamDeltaChunkSize.label'),
				$i18n.t('settings.personal.general.parameters.streamDeltaChunkSize.description'),
				false,
				() =>
					setParam(
						'stream_delta_chunk_size',
						(params?.stream_delta_chunk_size ?? null) === null ? platformDefaults.stream_delta_chunk_size : (isInherited('stream_delta_chunk_size') ? params.stream_delta_chunk_size : null)
					)
			)}
			{#if (params?.stream_delta_chunk_size ?? null) !== null}
				<div class="parameter-child parameter-range-child">{@render rangeParam({
					key: 'stream_delta_chunk_size',
					label: $i18n.t('settings.personal.general.parameters.streamDeltaChunkSize.label'),
					tip: '',
					kind: 'number',
					initial: platformDefaults.stream_delta_chunk_size,
					min: 1,
					max: 128,
					rangeStep: 1,
					step: 1,
					open: true
				})}</div>
			{/if}
		</div>
	{/if}

	{#if admin && $config?.features?.enable_context_compaction && (!showOnlyChanges || changed('compact_token_threshold'))}
		<div>
			{@render defaultRow(
				'compact_token_threshold', $i18n.t('settings.personal.general.parameters.contextCompactionThreshold.label'),
				$i18n.t('settings.personal.general.parameters.contextCompactionThreshold.description'),
				false,
				() =>
					setParam(
						'compact_token_threshold',
						(params?.compact_token_threshold ?? null) === null ? platformDefaults.compact_token_threshold : (isInherited('compact_token_threshold') ? params.compact_token_threshold : null)
					)
			)}
			{#if (params?.compact_token_threshold ?? null) !== null}
				<div class="parameter-child flex mt-0.5 space-x-2">
					<input
						class={inputClass}
						type="number"
						min="1"
						step="1"
						placeholder={$i18n.t('Enter token threshold')}
						aria-label={$i18n.t(
							'settings.personal.general.parameters.contextCompactionThreshold.label'
						)}
						value={params.compact_token_threshold}
						on:change={(event) => setNumber('compact_token_threshold', event)}
					/>
				</div>
			{/if}
		</div>
	{/if}

	{#if !showOnlyChanges || changed('function_calling') || parameterRestrictions.function_calling}
	<div>
		{@render defaultRow(
			'function_calling', $i18n.t('settings.personal.general.parameters.functionCalling.label'),
			parameterRestrictions.function_calling?.reason ? `${parameterRestrictions.function_calling.source}: ${parameterRestrictions.function_calling.reason} ${$i18n.t('Legacy function calling was applied automatically.')}` : $i18n.t('settings.personal.general.parameters.functionCalling.description'),
			true,
			() =>
				setParam(
					'function_calling',
					(params?.function_calling ?? null) === null
						? platformDefaults.function_calling
						: params.function_calling === 'native'
							? 'legacy'
							: isInherited('function_calling') ? 'native' : null
				),
			!!parameterRestrictions.function_calling
		)}
	</div>

	{/if}
	{#if !showOnlyChanges || changed('reasoning_tags')}
	<div>
		{@render defaultRow(
			'reasoning_tags', $i18n.t('settings.personal.general.parameters.reasoningTags.label'),
			$i18n.t('settings.personal.general.parameters.reasoningTags.description'),
			!Array.isArray(params?.reasoning_tags),
			() =>
				setParam(
					'reasoning_tags',
					(params?.reasoning_tags ?? null) === null
						? ['', '']
						: Array.isArray(params.reasoning_tags)
							? true
							: params.reasoning_tags === true
								? false
								: isInherited('reasoning_tags') ? ['', ''] : null
				)
		)}
		{#if Array.isArray(params?.reasoning_tags) && params.reasoning_tags.length === 2}
			<div class="parameter-child flex mt-0.5 space-x-2">
				<div class=" flex-1">
					<input
						class={inputClass}
						type="text"
						aria-label={$i18n.t('Start Tag')}
						placeholder={$i18n.t('Start Tag')}
						value={params.reasoning_tags[0]}
						on:change={(event) =>
							setParam('reasoning_tags', [event.currentTarget.value, params.reasoning_tags[1]])}
						autocomplete="off"
					/>
				</div>
				<div class=" flex-1">
					<input
						class={inputClass}
						type="text"
						aria-label={$i18n.t('End Tag')}
						placeholder={$i18n.t('End Tag')}
						value={params.reasoning_tags[1]}
						on:change={(event) =>
							setParam('reasoning_tags', [params.reasoning_tags[0], event.currentTarget.value])}
						autocomplete="off"
					/>
				</div>
			</div>
		{/if}
	</div>

	{/if}
	<!-- In full view, unset parameters remain visible and are never enabled by rendering. -->
	{#each visibleParams as param (param.key)}
		<div class="bao-setting-item min-w-0">
			{#if parameterRestrictions[param.key]?.mode === 'omit'}
				{@render defaultRow(param.key, labelOf(param), `${parameterRestrictions[param.key].source}: ${parameterRestrictions[param.key].reason}`, true, () => {}, true)}
			{:else if !isParameterConfigured(params, param.key) && !(baseSourceSelection && param.key === 'num_ctx')}
				{@render defaultRow(param.key, labelOf(param), parameterWarnings[param.key] || param.tip, false, () => setParam(param.key, parameterOptions[param.key]?.[0] ?? param.initial))}
			{:else}
				{@render defaultRow(param.key, labelOf(param), parameterWarnings[param.key] || param.tip, false, () => setParam(param.key, isInherited(param.key) ? params[param.key] : null))}
				<div class="bao-nested parameter-child" class:parameter-range-child={param.kind === 'number' && param.max !== undefined}>
			{#if param.kind === 'bool'}
				<div class="parameter-toggle flex items-center justify-center gap-2 mt-1 text-center">
					<span>
						{params[param.key] ? $i18n.t('Enabled') : $i18n.t('Disabled')}
					</span>
					<div class="pe-2 flex justify-end">
						<Switch
							state={!!params[param.key]}
							on:change={(event) => setParam(param.key, event.detail)}
							ariaLabel={labelOf(param)}
						/>
					</div>
				</div>
			{:else if param.kind === 'number' && param.max !== undefined && isParameterConfigured(params, param.key)}
				{@render rangeParam(param)}
			{:else if param.kind === 'number'}
				<div class="flex mt-0.5 space-x-2">
					<input
						class={inputClass}
						type="number"
						min={param.min}
						step={param.step ?? 'any'}
						placeholder={param.placeholder ?? labelOf(param)}
						aria-label={labelOf(param)}
						value={params[param.key]}
						on:change={(event) => setNumber(param.key, event)}
						autocomplete="off"
					/>
				</div>
			{:else if parameterOptions[param.key]?.length}
				<select class={inputClass} aria-label={labelOf(param)} value={String(params[param.key])}
					on:change={(event) => setParam(param.key, toValue(param.key, event.currentTarget.value))}>
					{#each parameterOptions[param.key] as value}
						<option value={String(value)}>{String(value)}</option>
					{/each}
				</select>
			{:else if param.suggestions}
				<div
					class="parameter-value flex mt-0.5 text-sm"
					on:focusout={(event) => {
						const raw = (event.target as HTMLInputElement).value;
						if (raw !== undefined && raw !== String(params[param.key] ?? '')) setParam(param.key, toValue(param.key, raw));
					}}
				>
					<TTSVoiceInput
						limit={null}
						showDescription
						popupClassName="max-w-[calc(100vw-1rem)] max-h-64 rounded-xl border border-base-200 bg-base-0 p-1 shadow-lg dark:border-base-800 dark:bg-base-850"
						id={`${pickerId}-${param.key}`}
						value={`${params[param.key] ?? ''}`}
						voices={suggestionItems(param.suggestions)}
						on:select={(event) => setParam(param.key, toValue(param.key, event.detail.id))}
						placeholder={param.placeholder ?? labelOf(param)}
					/>
				</div>
			{:else}
				<div class="flex mt-0.5 space-x-2">
					<input
						class={inputClass}
						type="text"
						autocomplete="off"
						placeholder={param.placeholder ?? labelOf(param)}
						aria-label={labelOf(param)}
						value={params[param.key]}
						on:change={(event) =>
							setParam(param.key, toValue(param.key, event.currentTarget.value))}
					/>
				</div>
			{/if}
			</div>
			{/if}
		</div>
	{/each}
	{#if showOnlyChanges && custom && admin}
		{@render customParameterRows()}
	{/if}
</div>
	{#if !showOnlyChanges && custom && admin && providerProfile?.status === 'verified'}
		{@const extra = Object.entries(providerProfile.options).filter(([key]) => !reservedNames.has(key) && !customParams.includes(key))}
		{#if extra.length}
			<section class="bao-setting-item">
				<h3 class="text-xs font-medium">{$i18n.t('Additional Ollama Defaults')} · Ollama v{providerProfile.version}</h3>
				<div class="parameter-grid gap-x-5" use:adaptiveColumns>
					{#each extra as [key, detail] (key)}
						<div>
							<Tooltip content={providerTip(key, providerProfile)} placement="top-start" className="w-full inline-tooltip">
								<div class="parameter-heading"><span class="parameter-label font-mono">{key}</span><span class="parameter-status text-xs">{$i18n.t(detail.kind === 'ignored' ? 'Not Applicable' : detail.kind === 'unset' && !detail.runner ? 'Not Configured' : 'Ollama Default')}</span></div>
							</Tooltip>
							<div class="parameter-readout">{detail.kind === 'literal' ? valueText(key, detail.value) : $i18n.t('Not Sent')}</div>
						</div>
					{/each}
				</div>
			</section>
		{/if}
	{/if}
	{#if !showOnlyChanges && custom && admin}
		<section class="bao-setting-item">
			<h3 class="text-xs font-medium text-base-800 dark:text-base-200">{$i18n.t('Custom Parameters')}</h3>
			<p class="bao-setting-description text-[0.6875rem] text-base-500 dark:text-base-400">{$i18n.t('Add provider-specific parameters by name. Support depends on the model and provider.')}</p>
			<div class="bao-setting-children">
				<div class="parameter-grid gap-x-5" use:adaptiveColumns>{@render customParameterRows()}</div>
				{@render customParameterPicker()}
			</div>
		</section>
	{/if}
	{#if showOnlyChanges}
		{#if addingCustomFromPicker && custom && admin}
			<div class="bao-setting-item">
				{@render customParameterPicker()}
				<button type="button" class="self-end text-xs text-base-500 dark:text-base-400" on:click={() => { addingCustomFromPicker = false; newCustomName = ''; customNameError = ''; }} >{$i18n.t('Cancel')}</button>
			</div>
		{:else}
	<!-- svelte-ignore a11y_no_static_element_interactions -->
	<div
		class="flex items-center gap-2 py-0.5"
		on:keydown={(event) => {
			// Enter on typed text adds it; picking a suggestion is handled by on:select.
			if (event.key === 'Enter' && newName.trim()) {
				event.preventDefault();
				addParam(newName);
			}
		}}
	>
		<TTSVoiceInput
			limit={null}
			showDescription
			popupClassName="max-w-[calc(100vw-1rem)] max-h-64 rounded-xl border border-base-200 bg-base-0 p-1 shadow-lg dark:border-base-800 dark:bg-base-850"
			id={`${pickerId}-add`}
			bind:value={newName}
			voices={nameOptions}
			placeholder={$i18n.t('Add parameter')}
			on:select={(event) => addParam(event.detail.id)}
		/>
		<button
			type="button"
			class="flex shrink-0 rounded-sm p-1 text-base-400 transition hover:text-base-700 disabled:opacity-40 dark:text-base-500 dark:hover:text-base-300"
			aria-label={$i18n.t('Add parameter')}
			disabled={!newName.trim()}
			on:click={() => addParam(newName)}
		>
			<Plus className="size-3" strokeWidth="2" />
		</button>
	</div>
		{/if}
	{/if}
</div>

<style>
	.parameter-grid { display: grid; grid-template-columns: minmax(0, 1fr); row-gap: 1.25em; align-items: start; }
	.parameter-grid > :global(*) { min-width: 0; }
	.parameter-grid[data-columns="2"] { grid-template-columns: repeat(2, minmax(0, 1fr)); }
	.parameter-heading { display: flex; flex-wrap: wrap; align-items: baseline; column-gap: 0.75rem; row-gap: 0.125rem; width: 100%; }
	.parameter-label { flex: 1 1 auto; min-width: 0; max-width: 100%; overflow-wrap: anywhere; }
	.parameter-status, .parameter-readout, .parameter-child, .parameter-range-cell {
		width: var(--parameter-cell-width, auto);
		max-width: 100%;
		margin-inline-start: auto;
		text-align: center;
		box-sizing: border-box;
	}
	.parameter-status { flex-shrink: 0; }
	.parameter-readout { overflow-wrap: anywhere; }
	.parameter-child { padding-inline: 0; min-width: 0; }
	.parameter-range-child { width: 100%; }
	.parameter-range { flex-wrap: wrap; align-items: center; }
	.parameter-slider { flex: 1 1 3rem; min-width: 0; }
	.parameter-range-cell { flex-shrink: 0; }
	.parameter-value :global(input), .parameter-child :global(input:not([type=range])), .parameter-child :global(select) { text-align: center; min-width: 0; }
	.parameter-child :global(select) { text-align-last: center; }
</style>
