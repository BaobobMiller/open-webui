<script>
	import { getAccessToken } from '$lib/stores/session';
	import { getContext, onMount, tick } from 'svelte';
	import { countModifiedParameters, mergeConfiguredParameters, resolveModelParameterDisplay, resolveParameterSources } from '$lib/components/chat/Settings/Advanced/parameterDisplay';
	import ModelSettingsSection from '$lib/components/workspace/Models/ModelSettingsSection.svelte';
	import { toast } from 'svelte-sonner';

	const i18n = getContext('i18n');

	import { config as appConfig, tools, baseModels } from '$lib/stores';
	import { DEFAULT_CAPABILITIES } from '$lib/constants';
	import { getModelsConfig, setModelsConfig, setDefaultPromptSuggestions } from '$lib/apis/configs';
	import { getBackendConfig } from '$lib/apis';
	import { getTools } from '$lib/apis/tools';
	import { getModelParameterDefaults } from '$lib/apis/models';
	import { getLanguages } from '$lib/i18n';
	import { resolveLocalizedPromptSuggestions } from '$lib/utils/localizedContent';

	import AdvancedParams from '$lib/components/chat/Settings/Advanced/AdvancedParams.svelte';
	import Capabilities from '$lib/components/workspace/Models/Capabilities.svelte';
	import ToolsSelector from '$lib/components/workspace/Models/ToolsSelector.svelte';
	import MachineSelector from '$lib/components/workspace/Models/MachineSelector.svelte';
	import LanguageModeSelect from '$lib/components/common/LanguageModeSelect.svelte';
	import LocalizedPromptSuggestions from '$lib/components/workspace/Models/LocalizedPromptSuggestions.svelte';
	import { metaMachineIdOf } from '$lib/utils/machines';

	export let initHandler = () => {};
	export let dirty = false;

	let config = null;
	let loading = false;
	let expanded = false;
	let showCapabilities = false;
	let showParameters = false;
	let showPromptSuggestions = false;
	let savedSnapshot = '';

	let defaultCapabilities = {};
	let defaultFeatureIds = [];
	let toolIds = [];
	let machineId = '';
	let defaultParams = {};
	let previewModelId = '';
	let previewProfile = null;
	let previewLoading = false;
	let previewRequest = 0;
	const loadPreview = async (id, refresh = false) => {
		const request = ++previewRequest;
		previewProfile = null;
		previewLoading = !!id;
		if (!id) return;
		try {
			const profile = await getModelParameterDefaults(getAccessToken(), null, id, refresh);
			if (request === previewRequest) previewProfile = profile;
		} catch (error) {
			if (request === previewRequest) toast.error($i18n.t('Unable to load model parameter defaults.'));
		} finally {
			if (request === previewRequest) previewLoading = false;
		}
	};
	$: previewResolved = resolveModelParameterDisplay(
		mergeConfiguredParameters(previewProfile?.native ?? {}, defaultParams ?? {}),
		previewProfile?.native ?? {}, previewProfile?.restrictions ?? {}, previewProfile?.options ?? {}
	);
	$: previewParams = previewResolved.params;
	$: previewSources = resolveParameterSources(previewProfile?.native_sources ?? {}, { params: defaultParams, source: 'Admin Default' });
	let builtinTools = {};
	let promptSuggestions = [];
	let useDefaultPromptSuggestions = false;
	let promptSuggestionsI18n = {};
	let languages = [];
	let editingLocale = '';

	$: configuredParams = Object.entries(defaultParams ?? {}).filter(
		([_, value]) => value !== null && value !== '' && value !== undefined
	);
	$: hasMachine =
		$appConfig?.features?.enable_machines || $appConfig?.features?.enable_direct_integrations;
	$: enabledCapabilities = Object.entries(defaultCapabilities ?? {}).filter(([_, value]) => value);
	$: modifiedParamCount = countModifiedParameters(defaultParams);
	$: translatedPromptLocales = Object.entries(promptSuggestionsI18n ?? {})
		.filter(([_, value]) => Array.isArray(value?.suggestion_prompts))
		.map(([locale]) => locale);
	$: editingLocaleLabel = languages.find((language) => language.code === editingLocale)?.title;

	const getSnapshot = () =>
		JSON.stringify({
			defaultCapabilities,
			defaultFeatureIds,
			toolIds,
			machineId,
			defaultParams: Object.fromEntries(configuredParams),
			builtinTools,
			promptSuggestions: useDefaultPromptSuggestions
				? null
				: promptSuggestions.filter((p) => p.content !== ''),
			promptSuggestionsI18n
		});

	const updateDirty = async () => {
		await tick();
		dirty = savedSnapshot !== '' && getSnapshot() !== savedSnapshot;
	};

	$: (toolIds, machineId, updateDirty());

	const resetPromptSuggestions = () => {
		useDefaultPromptSuggestions = true;
		promptSuggestions = resolveLocalizedPromptSuggestions(null, {});
		updateDirty();
	};

	const init = async () => {
		loading = true;
		config = await getModelsConfig(getAccessToken());

		const savedMeta = config?.DEFAULT_MODEL_METADATA;
		if (savedMeta && Object.keys(savedMeta).length > 0) {
			defaultCapabilities = { ...DEFAULT_CAPABILITIES, ...(savedMeta.capabilities ?? {}) };
			defaultFeatureIds = savedMeta.defaultFeatureIds ?? [];
			builtinTools = savedMeta.builtinTools ?? {};
			toolIds = savedMeta.toolIds ?? [];
			machineId = metaMachineIdOf(savedMeta) ?? '';
		} else {
			defaultCapabilities = { ...DEFAULT_CAPABILITIES };
			defaultFeatureIds = [];
			builtinTools = {};
			toolIds = [];
			machineId = '';
		}

		await tools.set((await getTools(getAccessToken()).catch(() => null)) ?? []);

		defaultParams = config?.DEFAULT_MODEL_PARAMS ?? {};
		useDefaultPromptSuggestions = $appConfig?.default_prompt_suggestions == null;
		promptSuggestions = resolveLocalizedPromptSuggestions(
			$appConfig?.default_prompt_suggestions,
			{}
		);
		promptSuggestionsI18n = $appConfig?.default_prompt_suggestions_i18n ?? {};
		languages = await getLanguages();
		savedSnapshot = getSnapshot();
		dirty = false;
		loading = false;
	};

	export const save = async () => {
		if (loading || !dirty) {
			return true;
		}

		const metadata = {
			capabilities: defaultCapabilities,
			...(defaultFeatureIds.length > 0 ? { defaultFeatureIds } : {}),
			...(Object.keys(builtinTools).length > 0 ? { builtinTools } : {}),
			...(toolIds.length > 0 ? { toolIds } : {}),
			...(machineId ? { machineId } : {})
		};

		config = await getModelsConfig(getAccessToken());

		const res = await setModelsConfig(getAccessToken(), {
			DEFAULT_MODELS: config?.DEFAULT_MODELS ?? null,
			DEFAULT_PINNED_MODELS: config?.DEFAULT_PINNED_MODELS ?? null,
			MODEL_ORDER_LIST: config?.MODEL_ORDER_LIST ?? [],
			DEFAULT_MODEL_METADATA: metadata,
			DEFAULT_MODEL_PARAMS: Object.fromEntries(configuredParams)
		}).catch((error) => {
			toast.error(`${error}`);
			return null;
		});

		if (res) {
			config = res;
			promptSuggestions = promptSuggestions.filter((p) => p.content !== '');
			const suggestionsRes = await setDefaultPromptSuggestions(
				getAccessToken(),
				useDefaultPromptSuggestions ? null : promptSuggestions,
				promptSuggestionsI18n
			);
			promptSuggestions = suggestionsRes?.suggestions ?? promptSuggestions;
			promptSuggestionsI18n = suggestionsRes?.i18n ?? promptSuggestionsI18n;
			await appConfig.set(await getBackendConfig());
			savedSnapshot = getSnapshot();
			dirty = false;

			toast.success($i18n.t('Models configuration saved successfully'));
			initHandler();
			return true;
		} else {
			toast.error($i18n.t('Failed to save models configuration'));
			return false;
		}
	};

	onMount(async () => {
		await init();
	});
</script>

<div class="shrink-0 -mx-1">
	<ModelSettingsSection
		heading
		bind:open={expanded}
		label={$i18n.t('settings.admin.models.defaults.modelDefaults.label')}
		description={$i18n.t(
			'Set default capabilities, parameters, and prompt suggestions for models. Individual model settings can override these defaults.'
		)}
	>
		{#if loading}
			<div class="py-1 text-xs text-base-500 dark:text-base-400">{$i18n.t('Loading...')}</div>
		{:else}
			<div class="bao-setting-item-list">
				<ModelSettingsSection
					bind:open={showCapabilities}
					label={$i18n.t('settings.admin.models.defaults.modelCapabilities.label')}
					description={$i18n.t(
						'Set default capabilities, enabled features, and built-in tools for models. Individual models can override these settings.'
					)}
					summary={enabledCapabilities.length === 0 ? $i18n.t('No Features Selected') : $i18n.t('{{count}} Configured', { count: enabledCapabilities.length })}
				>
						<div
							class="max-h-[24rem] overflow-y-auto pb-2 pe-1 scrollbar-hover"
							on:click={updateDirty}
							on:change={updateDirty}
						>
							<Capabilities
								bind:capabilities={defaultCapabilities}
								functionCalling={defaultParams.function_calling}
								bind:defaultFeatureIds
								bind:builtinTools
							/>
						</div>
				</ModelSettingsSection>

				<ToolsSelector bind:selectedToolIds={toolIds} tools={$tools ?? []} />

				{#if defaultCapabilities.terminal && hasMachine}
					<MachineSelector
						bind:machineId
						description={$i18n.t(
							'Choose the machine selected by default for chats with models that do not set their own.'
						)}
					/>
				{/if}

				<ModelSettingsSection
					bind:open={showParameters}
					label={$i18n.t('settings.admin.models.defaults.modelParameters.label')}
					description={$i18n.t(
						'Set default generation parameters for models, such as temperature and token limits. Individual models can override these settings.'
					)}
					summary={modifiedParamCount ? $i18n.t('{{count}} Modified', { count: modifiedParamCount }) : $i18n.t('Default')}
				>
						<div
							class="max-h-[24rem] overflow-y-auto pb-2 pe-1 scrollbar-hover"
							on:click={updateDirty}
							on:change={updateDirty}
							on:input={updateDirty}
						>
							<AdvancedParams admin={true} custom={true} localSource="Admin Default" bind:params={defaultParams} />
						</div>
						<div class="mt-2 space-y-2">
							<label class="text-xs font-medium" for="model-defaults-preview">{$i18n.t('Preview global defaults on a base model')}</label>
							<select id="model-defaults-preview" class="w-full text-xs bg-transparent border border-base-300 dark:border-base-600 rounded-md p-1" bind:value={previewModelId} on:change={() => loadPreview(previewModelId)}>
								<option value="">{$i18n.t('Select a base model')}</option>
								{#each ($baseModels ?? []).filter((model) => !model.preset && model.owned_by === 'ollama') as model}
									<option value={model.id}>{model.name ?? model.id}</option>
								{/each}
							</select>
							{#if previewLoading}
								<p class="text-xs">{$i18n.t('Loading model parameters…')}</p>
							{:else if previewProfile}
								{#if previewProfile.inspection_status === 'unavailable'}
									<div class="flex items-center justify-between gap-2 text-xs text-base-500">
										<span>{$i18n.t('Unable to retrieve provider-reported model defaults.')}</span>
										<button type="button" class="bao-link-action shrink-0" on:click={() => loadPreview(previewModelId, true)}>{$i18n.t('Retry')}</button>
									</div>
								{/if}
								<fieldset disabled class="min-w-0 max-h-[24rem] overflow-y-auto">
									<AdvancedParams admin={true} custom={true} localSource="Admin Default" params={previewParams}
										parameterSources={previewSources} parameterRestrictions={previewProfile.restrictions ?? {}}
										providerProfile={previewProfile.provider_profile ?? null} parameterOptions={previewProfile.options ?? {}} parameterWarnings={previewResolved.warnings} />
								</fieldset>
							{/if}
						</div>
				</ModelSettingsSection>

				<ModelSettingsSection
					bind:open={showPromptSuggestions}
					label={$i18n.t('settings.admin.models.defaults.promptSuggestions.label')}
					description={$i18n.t(
						'Set the starter prompts shown in new chats when a model uses default prompt suggestions.'
					)}
					summary={useDefaultPromptSuggestions ? $i18n.t('Default') : promptSuggestions.length === 1 ? $i18n.t('{{count}} Prompt', { count: 1 }) : $i18n.t('{{count}} Prompts', { count: promptSuggestions.length })}
				>
						<div
							class="max-h-[24rem] space-y-2 overflow-y-auto pb-2 pe-1 scrollbar-hover"
							on:click={updateDirty}
							on:change={updateDirty}
							on:input={updateDirty}
						>
							<LocalizedPromptSuggestions
								bind:promptSuggestions
								bind:localizedPromptSuggestions={promptSuggestionsI18n}
								locale={editingLocale}
								localeLabel={editingLocaleLabel}
								onChange={() => {
									if (!editingLocale) useDefaultPromptSuggestions = false;
									updateDirty();
								}}
							>
								<svelte:fragment slot="label">
									{#if !editingLocale && !useDefaultPromptSuggestions}
										<button
											type="button"
											class="shrink-0 px-1 py-0.5 text-xs text-base-500 transition hover:text-base-700 dark:text-base-400 dark:hover:text-base-200"
											on:click={resetPromptSuggestions}
										>
											{$i18n.t('Reset to Defaults')}
										</button>
									{/if}
								</svelte:fragment>
								<LanguageModeSelect
									slot="language"
									bind:value={editingLocale}
									{languages}
									translatedLocales={translatedPromptLocales}
									className="w-fit max-w-[10rem]"
								/>
							</LocalizedPromptSuggestions>
						</div>
				</ModelSettingsSection>
			</div>
		{/if}
	</ModelSettingsSection>
</div>
