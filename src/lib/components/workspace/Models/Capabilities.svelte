<script lang="ts">
	import { getContext } from 'svelte';
	import type { Writable } from 'svelte/store';
	import type { i18n as i18nType } from 'i18next';
	import { config, visibleControls } from '$lib/stores';
	import ModelSettingsSection from './ModelSettingsSection.svelte';
	import ModelSettingToggle from './ModelSettingToggle.svelte';
	import BuiltinTools from './BuiltinTools.svelte';

	const i18n: Writable<i18nType> = getContext('i18n');

	type Capability =
		| 'vision'
		| 'audio_input'
		| 'video_input'
		| 'file_upload'
		| 'file_context'
		| 'web_search'
		| 'image_generation'
		| 'video_generation'
		| 'code_interpreter'
		| 'terminal'
		| 'usage'
		| 'citations'
		| 'status_updates'
		| 'memory'
		| 'follow_up_generation'
		| 'title_generation'
		| 'tags_generation'
		| 'builtin_tools';
	let capabilityLabels: Record<Capability, { label: string; description: string; enabled?: boolean }>;
	$: capabilityLabels = {
		vision: {
			label: $i18n.t('settings.admin.models.capabilities.vision.label'),
			description: $i18n.t('settings.admin.models.capabilities.vision.description')
		},
		audio_input: {
			label: $i18n.t('settings.admin.models.capabilities.audioInput.label'),
			description: $i18n.t('settings.admin.models.capabilities.audioInput.description')
		},
		video_input: {
			label: $i18n.t('settings.admin.models.capabilities.videoInput.label'),
			description: $i18n.t('settings.admin.models.capabilities.videoInput.description')
		},
		file_upload: {
			label: $i18n.t('settings.admin.models.capabilities.fileUpload.label'),
			description: $i18n.t('settings.admin.models.capabilities.fileUpload.description')
		},
		file_context: {
			label: $i18n.t('settings.admin.models.capabilities.fileContext.label'),
			description: $i18n.t('settings.admin.models.capabilities.fileContext.description')
		},
		web_search: {
			label: $i18n.t('settings.admin.models.capabilities.webSearch.label'),
			description: $i18n.t('settings.admin.models.capabilities.webSearch.description'),
			enabled: $config?.features?.enable_web_search
		},
		image_generation: {
			label: $i18n.t('settings.admin.models.capabilities.imageGeneration.label'),
			description: $i18n.t('settings.admin.models.capabilities.imageGeneration.description'),
			enabled: $config?.features?.enable_image_generation
		},
		video_generation: {
			label: $i18n.t('settings.admin.models.capabilities.videoGeneration.label'),
			description: $i18n.t('settings.admin.models.capabilities.videoGeneration.description'),
			enabled: $config?.features?.enable_video_generation
		},
		code_interpreter: {
			label: $i18n.t('settings.admin.models.capabilities.codeInterpreter.label'),
			description: $i18n.t('settings.admin.models.capabilities.codeInterpreter.description'),
			enabled: $config?.features?.enable_code_interpreter
		},
		terminal: {
			label: $i18n.t('settings.admin.models.capabilities.terminal.label'),
			description: $i18n.t('settings.admin.models.capabilities.terminal.description')
		},
		usage: {
			label: $i18n.t('settings.admin.models.capabilities.usage.label'),
			description: $i18n.t('settings.admin.models.capabilities.usage.description')
		},
		citations: {
			label: $i18n.t('settings.admin.models.capabilities.citations.label'),
			description: $i18n.t('settings.admin.models.capabilities.citations.description')
		},
		status_updates: {
			label: $i18n.t('settings.admin.models.capabilities.statusUpdates.label'),
			description: $i18n.t('settings.admin.models.capabilities.statusUpdates.description')
		},
		memory: {
			label: $i18n.t('settings.admin.models.capabilities.memory.label'),
			description: $i18n.t('settings.admin.models.capabilities.memory.description'),
			enabled: $config?.features?.enable_memories
		},
		follow_up_generation: {
			label: $i18n.t('settings.admin.models.capabilities.followUpGeneration.label'),
			description: $i18n.t('settings.admin.models.capabilities.followUpGeneration.description'),
			enabled: $config?.features?.enable_follow_up_generation
		},
		title_generation: {
			label: $i18n.t('settings.admin.models.capabilities.titleGeneration.label'),
			description: $i18n.t('settings.admin.models.capabilities.titleGeneration.description'),
			enabled: $config?.features?.enable_title_generation
		},
		tags_generation: {
			label: $i18n.t('settings.admin.models.capabilities.tagsGeneration.label'),
			description: $i18n.t('settings.admin.models.capabilities.tagsGeneration.description'),
			enabled: $config?.features?.enable_tags_generation
		},
		builtin_tools: {
			label: $i18n.t('settings.admin.models.capabilities.builtinTools.label'),
			description: $i18n.t('settings.admin.models.capabilities.builtinTools.description')
		}
	};


	export let capabilities: Partial<Record<Capability, boolean>> = {};
	export let functionCalling: string | null = null;
	$: effectiveCapabilities = {
		...capabilities,
		file_context: capabilities.file_context ?? functionCalling === 'legacy'
	};

	export let defaultFeatureIds: string[] = [];
	export let builtinTools: Record<string, boolean> = {};
	export let disabled = false;
	// Model and administrator default editors present chat-start activation under Tools.
	// Keep the combined presentation for legacy consumers.
	export let displayMode: 'combined' | 'capabilities' | 'preauthorization' = 'combined';
	const featureKeys = [
		'web_search',
		'image_generation',
		'video_generation',
		'code_interpreter'
	] as const;
	$: hasMachine = $config?.features?.enable_machines || $config?.features?.tether;
	$: availableCapabilities = (Object.keys(capabilityLabels) as Capability[]).filter(
		(key) =>
			(key !== 'file_context' || capabilities.file_upload) &&
			(key !== 'terminal' || hasMachine) &&
			(capabilityLabels[key].enabled ?? true)
	);
	$: enabledCapabilityIds = availableCapabilities.filter((key) => effectiveCapabilities[key]);
	$: availableFeatures = featureKeys.filter((key) => enabledCapabilityIds.includes(key));
	$: visibleCapabilities = availableCapabilities.filter(
		(key) => $visibleControls[`model_editor.capabilities.${key}`]
	);
	// Show the section even when there are no eligible tools, but respect intentional control hiding.
	$: preauthorizationVisible = featureKeys.some((key) => $visibleControls[`model_editor.defaults.${key}`]);
	$: visibleDefaults = availableFeatures.filter(
		(key) => $visibleControls[`model_editor.defaults.${key}`]
	);
	const setDefault = (key: string, enabled: boolean) => {
		defaultFeatureIds = enabled
			? [...new Set([...defaultFeatureIds, key])]
			: defaultFeatureIds.filter((id) => id !== key);
	};
</script>

{#snippet defaultToggles()}
	<div class="flex flex-col">
		{#each visibleDefaults as key}
			<ModelSettingToggle
				label={capabilityLabels[key].label}
				description={`${capabilityLabels[key].description}. ${$i18n.t('Start enabled in new chats')}.`}
				ariaLabel={`${$i18n.t('Start enabled in new chats')}: ${capabilityLabels[key].label}`}
				checked={defaultFeatureIds.includes(key)}
				{disabled}
				on:change={(e) => setDefault(key, e.detail)}
			/>
		{/each}
	</div>
{/snippet}

<div class="space-y-0.5">
	<!-- Previous DefaultFeatures labels retained for i18n extraction:
	{$i18n.t('settings.admin.models.defaultFeatures.title')}
	{$i18n.t('Choose which available features start enabled in new chats.')}
	{$i18n.t('Choose which features are available for this model.')}
	{$i18n.t('settings.admin.models.defaultFeatures.webSearch.label')}
	{$i18n.t('settings.admin.models.defaultFeatures.webSearch.description')}
	{$i18n.t('settings.admin.models.defaultFeatures.imageGeneration.label')}
	{$i18n.t('settings.admin.models.defaultFeatures.imageGeneration.description')}
	{$i18n.t('settings.admin.models.defaultFeatures.codeInterpreter.label')}
	{$i18n.t('settings.admin.models.defaultFeatures.codeInterpreter.description')}
	-->
	{#if displayMode !== 'preauthorization' && (visibleCapabilities.length > 0 || (displayMode === 'combined' && visibleDefaults.length > 0))}
		<ModelSettingsSection
			label={$i18n.t('settings.admin.models.capabilities.title')}
			description={displayMode === 'combined'
				? $i18n.t('Choose which features are available for this model, and which start enabled in new chats.')
				: $i18n.t('Choose which features are available for this model.')}
			summary={visibleCapabilities.filter((key) => effectiveCapabilities[key]).length === 0
				? $i18n.t('No Features Selected')
				: visibleCapabilities.filter((key) => effectiveCapabilities[key]).length === 1
				? $i18n.t('{{count}} Feature', { count: 1 })
				: $i18n.t('{{count}} Features', { count: visibleCapabilities.filter((key) => effectiveCapabilities[key]).length })}
		>
			{#if visibleCapabilities.length > 0}
				<div class="flex flex-col">
					{#each visibleCapabilities as key}
						<ModelSettingToggle
							label={capabilityLabels[key].label}
							description={capabilityLabels[key].description}
							checked={effectiveCapabilities[key]}
							on:change={(e) => (capabilities[key] = e.detail)}
							{disabled}
						/>
					{/each}
				</div>
			{/if}
			{#if displayMode === 'combined' && visibleDefaults.length > 0}
				<p
					class="mb-1 px-1 text-xs text-base-500 dark:text-base-400 {visibleCapabilities.length > 0
						? 'mt-3'
						: ''}"
				>
					{$i18n.t('Start enabled in new chats')}
				</p>
				{@render defaultToggles()}
			{/if}
		</ModelSettingsSection>
	{/if}

	{#if displayMode === 'preauthorization' && preauthorizationVisible}
		<ModelSettingsSection
			label={$i18n.t('Tool Preauthorization')}
			description={$i18n.t('Choose which available tools start enabled in new chats. Existing tool approvals and permissions still apply.')}
			summary={visibleDefaults.length === 0
				? $i18n.t('None Applicable')
				: visibleDefaults.every((key) => !defaultFeatureIds.includes(key))
					? $i18n.t('None Selected')
					: $i18n.t('{{count}} Enabled', { count: visibleDefaults.filter((key) => defaultFeatureIds.includes(key)).length })}
		>
			{#if visibleDefaults.length > 0}
				{@render defaultToggles()}
			{:else}
				<p class="px-1 py-1 text-xs text-base-500 dark:text-base-400">
					{$i18n.t('No tools are currently available for preauthorization. Enable an applicable feature in the system and model settings first.')}
				</p>
			{/if}
		</ModelSettingsSection>
	{/if}

	{#if displayMode === 'combined' && capabilities.builtin_tools}
		<BuiltinTools bind:builtinTools {capabilities} {disabled} />
	{/if}
</div>
