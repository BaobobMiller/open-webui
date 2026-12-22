<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import SettingRow from './SettingRow.svelte';
	import SettingsSelect from './SettingsSelect.svelte';
	import ModelSettingsSection from '$lib/components/workspace/Models/ModelSettingsSection.svelte';
	import {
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
	const resetField = (field: PresentationField) => {
		const next = { ...personalValues };
		delete next[field.key];
		return save(next);
	};
</script>

<svelte:window on:resize={refreshPlatformDefaults} />

<ModelSettingsSection
	heading
	label={$i18n.t('Presentation')}
	description={admin
		? $i18n.t('Set shared visual defaults for accounts on this platform.')
		: $i18n.t('Override visual defaults for your account. Reset individual properties to inherit the applicable defaults.')}
>
	<div class="bao-setting-item-list">
		{#if !ready}<p class="bao-setting-help">{$i18n.t('Personal presentation preferences could not be loaded yet.')}</p>{/if}
		{#each presentationGroups as group (group.label)}
			<ModelSettingsSection label={$i18n.t(group.label)}>
				<div class="bao-setting-item-list">
					{#each group.fields as field (field.key)}
						{@const origin = source(field, personalValues, adminValues)}
						{@const value = effective(field, personalValues, adminValues, platformDefaults)}
						<SettingRow
							label={$i18n.t(field.label)}
							description={origin === 'override' ? (admin ? $i18n.t('Administrator override') : $i18n.t('Personal override')) : origin === 'admin' ? $i18n.t('Administrator default') : $i18n.t('Platform default')}
							let:labelId
							wrap
						>
							<div class="flex min-w-0 items-center gap-2">
								{#if field.options}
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
								{#if Object.prototype.hasOwnProperty.call(personalValues, field.key)}
									<button
										type="button"
										class="bao-link-action bao-setting-help"
										disabled={saving || !ready}
										aria-label={`${$i18n.t('Reset')} ${$i18n.t(field.label)}`}
										on:click={() => resetField(field)}
									>{$i18n.t('Reset')}</button>
								{/if}
							</div>
						</SettingRow>
					{/each}
				</div>
			</ModelSettingsSection>
		{/each}
		{#if Object.keys(personalValues).length}
			<div class="flex justify-end">
				<button type="button" class="bao-link-action bao-setting-help" disabled={saving || !ready} on:click={() => save({})}>
					{$i18n.t('Reset presentation settings')}
				</button>
			</div>
		{/if}
	</div>
</ModelSettingsSection>
