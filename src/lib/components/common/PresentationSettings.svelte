<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import SettingRow from './SettingRow.svelte';
	import SettingsSelect from './SettingsSelect.svelte';
	import Switch from './Switch.svelte';
	import ChevronRight from '$lib/components/icons/ChevronRight.svelte';
	import {
		canCustomizeDisplay,
		isPresentationValue,
		presentationGroups,
		presentationRecord,
		readPresentationDefaults,
		type PresentationField,
		type PresentationValues
	} from '$lib/utils/presentation';

	export let admin = false;
	export let ready = true;
	export let overrides: unknown = null;
	export let administratorDefaults: unknown = null;
	export let customization: unknown = null;
	export let saveCustomization: (value: Record<string, unknown>) => void = () => {};
	let expanded: Record<string, boolean> = {};
	$: groups = presentationGroups.map(group => ({ ...group, fields: group.fields.filter(field => admin || canCustomizeDisplay(customization, `presentation.${field.key}`)) })).filter(group => group.fields.length);
	const setAccess = (key: string, enabled: boolean) => saveCustomization({ ...presentationRecord(customization), [key]: enabled });
	export let savePresentation: (value: Record<string, unknown> | null) => void | Promise<void>;

	const i18n: any = getContext('i18n');
	let platformDefaults: PresentationValues = {};
	let saving = false;

	const refreshPlatformDefaults = () => {
		platformDefaults = readPresentationDefaults();
	};
	onMount(refreshPlatformDefaults);

	$: personalValues = presentationRecord(overrides);
	$: adminValues = admin ? {} : presentationRecord(administratorDefaults);

	const source = (field: PresentationField, own: Record<string, unknown>, defaults: Record<string, unknown>) =>
		isPresentationValue(field, own[field.key]) ? 'override' :
		isPresentationValue(field, defaults[field.key]) ? 'admin' : 'platform';

	const effective = (field: PresentationField, own: Record<string, unknown>, defaults: Record<string, unknown>, platform: PresentationValues) => {
		const origin = source(field, own, defaults);
		return origin === 'override' ? own[field.key] : origin === 'admin' ? defaults[field.key] : platform[field.key];
	};

	const save = async (next: Record<string, unknown>) => {
		if (saving || !ready) return;
		saving = true;
		try {
			await savePresentation(Object.keys(next).length ? next : null);
		} catch (error) {
			// The existing settings save handler reports the failure.
			console.error(error);
		} finally {
			saving = false;
		}
	};

	const setField = (field: PresentationField, value: unknown) => {
		if (isPresentationValue(field, value)) {
			return save({ ...personalValues, [field.key]: value });
		}
	};
	const automaticColor = (field: PresentationField): string => {
		if (typeof document === 'undefined') return '#808080';
		const selectors: Record<string, string> = {
			'page-heading-color': '.bao-page-heading',
			'setting-heading-color': '.bao-setting-section-heading',
			'setting-label-color': '.bao-setting-label',
			'setting-description-color': '.bao-setting-description',
			'setting-control-color': '.bao-setting-input',
			'navigation-text-color': '.bao-settings-page-item',
			'reading-text-color': '.bao-reading-text',
			'page-action-bar-color': '.bao-page-action-bar'
		};
		const element = document.querySelector(selectors[field.key] ?? 'body') ?? document.body;
		const style = getComputedStyle(element);
		const canvas = document.createElement('canvas');
		canvas.width = canvas.height = 1;
		const ctx = canvas.getContext('2d');
		if (!ctx) return '#808080';
		ctx.fillStyle = field.key.endsWith('background') ? getComputedStyle(document.body).backgroundColor : style.color;
		ctx.fillRect(0, 0, 1, 1);
		return '#' + Array.from(ctx.getImageData(0, 0, 1, 1).data.slice(0, 3)).map(x => x.toString(16).padStart(2, '0')).join('');
	};
	const resetField = (field: PresentationField) => {
		const next = { ...personalValues };
		delete next[field.key];
		return save(next);
	};
</script>

<svelte:window on:resize={refreshPlatformDefaults} />

	<div class="bao-setting-item-list">
		{#if !ready}<p class="bao-setting-help">{$i18n.t('Personal presentation preferences could not be loaded yet.')}</p>{/if}
		{#each groups as group (group.label)}
			<section>
				<button type="button" class="bao-display-subheading bao-setting-heading-label bao-setting-label" aria-expanded={!!expanded[group.label]} on:click={() => (expanded = { ...expanded, [group.label]: !expanded[group.label] })}>
					<span>{$i18n.t(group.label)}</span>
					<ChevronRight className={`size-3.5 shrink-0 ${expanded[group.label] ? 'rotate-90' : ''}`} />
				</button>
				{#if expanded[group.label]}
				<div class="bao-setting-item-list bao-nested">
					{#each group.fields as field (field.key)}
						{@const origin = source(field, personalValues, adminValues)}
						{@const value = effective(field, personalValues, adminValues, platformDefaults)}
						<SettingRow
							label={$i18n.t(field.label)}
							description={origin === 'override' ? (admin ? $i18n.t('Administrator override') : $i18n.t('Personal override')) : origin === 'admin' ? $i18n.t('Administrator default') : $i18n.t('Platform default')}
							let:labelId
							wrap
						>
							<div class="bao-display-control min-w-0">
								{#if field.color}
									<button type="button" class="bao-link-action bao-setting-help" on:click={() => resetField(field)} disabled={saving || !ready}>{$i18n.t(value === 'automatic' ? 'Automatic' : 'Reset')}</button>
									<input id={`${labelId}-control`} type="color" value={typeof value === 'string' && /^#[0-9a-f]{6}$/i.test(value) ? value : automaticColor(field)} disabled={saving || !ready} on:change={(event) => setField(field, event.currentTarget.value)} title={$i18n.t('Choose a text color')} />
								{:else if field.font}
									<input id={`${labelId}-control`} class="bao-setting-input bao-setting-input-single w-36!" type="text" value={typeof value === 'string' && value !== 'automatic' ? value : ''} placeholder={$i18n.t('Inherited')} disabled={saving || !ready} on:change={(event) => { const input = event.currentTarget; if (!input.value.trim()) void resetField(field); else if (isPresentationValue(field, input.value.trim())) void setField(field, input.value.trim()); else input.value = typeof value === 'string' && value !== 'automatic' ? value : ''; }} />
								{:else if field.options}
									<SettingsSelect
										id={`${labelId}-control`}
										value={String(value ?? '')}
										disabled={saving || !ready}
										on:change={(event) => setField(field, (event.currentTarget as HTMLSelectElement).value)}
									>
										{#each field.options as option (option)}
											<option value={option}>{$i18n.t(option)}</option>
										{/each}
									</SettingsSelect>
								{:else}
									<input
										id={`${labelId}-control`}
										class="bao-setting-input bao-setting-input-single w-24!"
										type="number"
										min={field.min}
										max={field.max}
										step="any"
										value={typeof value === 'number' ? value : undefined}
										disabled={saving || !ready}
										on:change={(event) => {
											const input = event.currentTarget;
											if (isPresentationValue(field, input.valueAsNumber)) {
												void setField(field, input.valueAsNumber);
											} else {
												input.value = String(value ?? '');
											}
										}}
									/>
									{#if field.unit}<span class="bao-setting-help">{field.unit}</span>{/if}
								{/if}
								{#if !field.color && Object.prototype.hasOwnProperty.call(personalValues, field.key)}
									<button
										type="button"
										class="bao-link-action bao-setting-help"
										disabled={saving || !ready}
										aria-label={`${$i18n.t('Reset')} ${$i18n.t(field.label)}`}
										on:click={() => resetField(field)}
									>{$i18n.t('Reset')}</button>
								{/if}
								{#if admin}<Switch state={canCustomizeDisplay(customization, `presentation.${field.key}`)} ariaLabel={$i18n.t('Allow user customization') + ': ' + $i18n.t(field.label)} tooltip={$i18n.t('Allow user customization')} disabled={saving || !ready} on:change={(event) => setAccess(`presentation.${field.key}`, event.detail)} />{/if}
							</div>
						</SettingRow>
					{/each}
				</div>
				{/if}
			</section>
		{/each}
		{#if Object.keys(personalValues).some(key => admin || canCustomizeDisplay(customization, `presentation.${key}`))}
			<div class="flex justify-end">
				<button type="button" class="bao-link-action bao-setting-help" disabled={saving || !ready} on:click={() => save(admin ? {} : Object.fromEntries(Object.entries(personalValues).filter(([key]) => !canCustomizeDisplay(customization, `presentation.${key}`))))}>
					{$i18n.t('Reset presentation settings')}
				</button>
			</div>
		{/if}
	</div>

