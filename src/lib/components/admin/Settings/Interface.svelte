<script lang="ts">
	import { getAccessToken, clearAccessToken } from '$lib/stores/session';
	import { setAppFontFamily, setTextScale } from '$lib/utils/text-scale';
	import { themeBackground } from '$lib/utils/theme';
	import { parameterComparisonColors } from '$lib/components/chat/Settings/Advanced/parameterDisplay';
	import { v4 as uuidv4 } from 'uuid';

	import { getBackendConfig } from '$lib/apis';
	import { getUserSettings } from '$lib/apis/users';
	import { getAdminConfig, updateAdminConfig } from '$lib/apis/auths';
	import { setBanners, setInterfaceVisibility } from '$lib/apis/configs';
	import InterfaceSettings from '$lib/components/common/InterfaceSettings.svelte';
	import ModelSettingsSection from '$lib/components/workspace/Models/ModelSettingsSection.svelte';
	import LanguageModeSelect from '$lib/components/common/LanguageModeSelect.svelte';
	import Spinner from '$lib/components/common/Spinner.svelte';
	import Plus from '$lib/components/icons/Plus.svelte';
	import { banners as _banners, config, settings as userUiSettings } from '$lib/stores';
	import type { Banner } from '$lib/types';
	import { getChangedKeys } from '$lib/utils';
	import type { Visibility } from '$lib/utils/ui-visibility';
	import { CONTROL_LABELS, type ControlId } from '$lib/utils/ui-visibility';
	import { loadBundledResource, updateI18n } from '$lib/i18n';
	import { entriesToI18n, i18nToEntries, type I18nEntry } from '$lib/utils/translationDictionary';
	import { onMount, getContext, tick } from 'svelte';
	import { toast } from 'svelte-sonner';
	import Banners from './Interface/Banners.svelte';
	import VisibilitySettings from './Interface/Visibility.svelte';
	import I18nSettings from './I18nSettings.svelte';
	import AdminSettingSection from './AdminSettingSection.svelte';
	import AdminSettingSaveButton from './AdminSettingSaveButton.svelte';

	export let saveHandler: () => void;

	const i18n: any = getContext('i18n');

	let adminConfig: any = null;
	let defaultInterfaceSettings: Record<string, any> = {};
	let showUserUiDefaults = false;
	$: comparisonColors = parameterComparisonColors($themeBackground, defaultInterfaceSettings.parameterComparisonColors ?? {});
	const setComparisonColor = (key: 'below' | 'above', value?: string) => {
		const colors = { ...(defaultInterfaceSettings.parameterComparisonColors ?? {}) };
		if (value) colors[key] = value;
		else delete colors[key];
		const next = { ...defaultInterfaceSettings };
		if (Object.keys(colors).length) next.parameterComparisonColors = colors;
		else delete next.parameterComparisonColors;
		defaultInterfaceSettings = next;
	};
	$: configuredDefaults = Object.keys(defaultInterfaceSettings).length;
	let uiI18nEntries: I18nEntry[] = [];
	let saving = false;

	let banners: Banner[] = [];
	let bannerLocale = '';
	let visibility: Visibility = { ...($config?.ui?.visibility ?? {}) };

	let savedConfig: Record<string, any> | null = null;

	export let dirty = false;
	$: dirty = getChangedKeys(savedConfig, settings).length > 0;
	$: settings = {
		...Object.fromEntries(
			(Object.keys(CONTROL_LABELS) as ControlId[]).map((id) => [id, visibility[id] !== false])
		),
		DEFAULT_INTERFACE_SETTINGS: defaultInterfaceSettings,
		I18N: uiI18nEntries,
		BANNERS: banners
	};
	$: settingLabels = {
		...Object.fromEntries(
			Object.entries(CONTROL_LABELS).map(([id, label]) => [id, $i18n.t(label)])
		),
		I18N: $i18n.t('settings.admin.general.translations.uiTranslations.label'),
		DEFAULT_INTERFACE_SETTINGS: $i18n.t('Default Interface Settings'),
		BANNERS: $i18n.t('settings.admin.general.banners.label')
	};

	const saveDefaultInterfaceSettings = (updated: Record<string, any>) => {
		const next = { ...defaultInterfaceSettings, ...updated };
		if (updated.presentation === null) delete next.presentation;
		defaultInterfaceSettings = next;
	};

	const getDefaultInterfaceSettings = () => {
		const value = adminConfig?.DEFAULT_INTERFACE_SETTINGS;
		return value && typeof value === 'object' && !Array.isArray(value) ? value : {};
	};

	const updateHandler = async () => {
		if (saving) return;
		saving = true;
		try {
			const cleaned = entriesToI18n(uiI18nEntries, await loadBundledResource('en-US'));
			const [res, savedVisibility] = await Promise.all([
				updateAdminConfig(getAccessToken(), {
					...adminConfig,
					DEFAULT_INTERFACE_SETTINGS: defaultInterfaceSettings,
					I18N: cleaned
				}),
				setInterfaceVisibility(getAccessToken(), visibility)
			]);
			if (!res) throw new Error($i18n.t('Failed to update settings'));
			if (res.sessions_revoked) {
				clearAccessToken();
				window.location.href = '/auth?state=logout&form=signin';
				return;
			}
			visibility = savedVisibility;
			await updateI18n(res.I18N ?? cleaned);
			_banners.set(await setBanners(getAccessToken(), banners));
			await config.set(await getBackendConfig());
			if (JSON.stringify(savedConfig?.DEFAULT_INTERFACE_SETTINGS ?? {}) !== JSON.stringify(defaultInterfaceSettings)) {
				const effective = await getUserSettings(getAccessToken()).catch((error) => {
					console.error(error);
					return null;
				});
				if (effective) {
					userUiSettings.set(effective.ui ?? {});
					setTextScale(effective.ui?.textScale ?? 1);
					setAppFontFamily(effective.ui?.fontFamily ?? null);
				}
			}
			await tick();
			savedConfig = structuredClone(settings);
			saveHandler();
		} catch (error) {
			toast.error(
				error instanceof Error
					? error.message
					: Array.isArray(error)
						? error.map((entry) => entry.msg).join('\n')
						: String(error)
			);
		} finally {
			saving = false;
		}
	};

	onMount(async () => {
		adminConfig = await getAdminConfig(getAccessToken());
		defaultInterfaceSettings = getDefaultInterfaceSettings();
		uiI18nEntries = i18nToEntries(adminConfig.I18N ?? {});

		banners = [...$_banners];

		await tick();
		savedConfig = structuredClone(settings);
	});
</script>

{#if adminConfig !== null}
	<form
		class="flex h-full flex-col justify-between text-sm"
		on:submit|preventDefault={() => {
			updateHandler();
		}}
	>
		<div class="flex-1 min-h-0 overflow-y-auto scrollbar-hover pe-1.5">
			<VisibilitySettings bind:visibility />

			<AdminSettingSection title={$i18n.t('settings.admin.general.sections.ui.title')}>
				<ModelSettingsSection
					bind:open={showUserUiDefaults}
					label={$i18n.t('Default Interface Settings')}
					description={$i18n.t('Set system-wide interface defaults for every account. Personal settings override these defaults.')}
					summary={configuredDefaults ? `${configuredDefaults} ${$i18n.t('settings configured')}` : $i18n.t('Default')}
				>
						<div class="bao-setting-item-list">
							<InterfaceSettings
								settingsValue={defaultInterfaceSettings}
								saveSettings={saveDefaultInterfaceSettings}
							/>
							<div class="bao-setting-item">
								<div class="bao-setting-label">{$i18n.t('Model parameter comparison colors')}</div>
								<p class="bao-setting-description text-xs">{$i18n.t('Automatic colors adapt to the background selected in General settings.')}</p>
								<div class="bao-setting-children">
								{#each [{ key: 'below', label: 'Below model default' }, { key: 'above', label: 'Above model default' }] as item}
									<div class="bao-setting-row">
										<span class="bao-setting-label">{$i18n.t(item.label)}</span>
										<div class="flex items-center gap-2">
											<button type="button" class="text-xs text-base-500" on:click={() => setComparisonColor(item.key as 'below' | 'above')}>{$i18n.t(defaultInterfaceSettings.parameterComparisonColors?.[item.key] ? 'Reset' : 'Automatic')}</button>
											<input type="color" class="size-6 cursor-pointer bg-transparent p-0" aria-label={$i18n.t(item.label)} value={comparisonColors[item.key as 'below' | 'above']} on:input={(event) => setComparisonColor(item.key as 'below' | 'above', event.currentTarget.value)} />
										</div>
									</div>
								{/each}
								</div>
							</div>
							{#if configuredDefaults > 0}
								<div class="bao-setting-field-spaced flex justify-end">
									<button
										class="text-[0.6875rem] text-base-500 transition-colors hover:text-base-900 dark:text-base-400 dark:hover:text-base-0"
										type="button"
										on:click={() => (defaultInterfaceSettings = {})}
									>
										{$i18n.t('Clear')}
									</button>
								</div>
							{/if}
						</div>
				</ModelSettingsSection>

				<div class="bao-setting-item">
					<div class="bao-setting-item-row bao-setting-row">
						<div class="bao-setting-label">
							{$i18n.t('settings.admin.general.banners.label')}
						</div>
						<div class="flex shrink-0 items-center gap-1">
							{#if banners.length > 0}
								<LanguageModeSelect bind:value={bannerLocale} className="w-fit" />
							{/if}
							<button
								class="flex size-6 items-center justify-end text-base-400 dark:text-base-600"
								type="button"
								aria-label={$i18n.t('settings.admin.general.addBanner.label')}
								on:click={() => {
									if (banners.length === 0 || banners[banners.length - 1]?.content !== '') {
										banners = [
											...banners,
											{
												id: uuidv4(),
												type: '',
												title: '',
												content: '',
												dismissible: true,
												timestamp: Math.floor(Date.now() / 1000)
											}
										];
									}
								}}
							>
								<Plus className="size-3.5" />
							</button>
						</div>
					</div>
					<p class="bao-setting-description bao-setting-help">
						{$i18n.t('Create announcements shown to users in the app.')}
					</p>
					{#if banners.length}<div class="bao-setting-children"><Banners bind:banners locale={bannerLocale} /></div>{/if}
				</div>

				<fieldset id="ui-i18n-settings" disabled={saving} class="min-w-0">
					<I18nSettings bind:entries={uiI18nEntries} />
				</fieldset>
			</AdminSettingSection>
		</div>

		<div class="flex justify-end pt-3 text-sm font-normal bao-page-action-bar">
			<AdminSettingSaveButton {settings} {savedConfig} labels={settingLabels} disabled={saving} />
		</div>
	</form>
{:else}
	<div class="flex h-full w-full items-center justify-center">
		<Spinner className="size-5" />
	</div>
{/if}
