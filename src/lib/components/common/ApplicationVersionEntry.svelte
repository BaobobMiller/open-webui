<!-- ============================================================================== -->
<!-- Next Gen Edge-Capable AI — GEN 1                                                 -->
<!--     Creator(s): Baobob Miller & ChatGPT                                           -->
<!-- ============================================================================== -->
<!-- ApplicationVersionEntry.svelte           src/lib/components/common               -->
<!-- (Rev. v1.0.0-alpha)                                                               -->
<!-- Creation: (2026-12-14)                     Last Revision: (2026-12-14)             -->
<!-- By: Baobob Miller & ChatGPT                By: Baobob Miller & ChatGPT             -->
<!-- Description: Shared version and release actions for both settings scopes.         -->
<!-- ============================================================================== -->
<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import { getVersionUpdates } from '$lib/apis';
	import { getAccessToken } from '$lib/stores/session';
	import { WEBUI_BUILD_CHANNEL, WEBUI_VERSION } from '$lib/constants';
	import { config, settings, showChangelog } from '$lib/stores';
	import { compareVersion } from '$lib/utils';
	import BuildVersion from './BuildVersion.svelte';

	export let label: string;
	export let seeWhatsNewLabel: string;
	export let checkUpdatesLabel: string;
	export let showLicense = false;

	const i18n: any = getContext('i18n');
	let updateAvailable: boolean | null = null;
	let version: { current: string; latest: string | null } = {
		current: WEBUI_VERSION,
		latest: ''
	};
	$: canCheckUpdates = WEBUI_BUILD_CHANNEL === 'main' && $config?.features?.enable_version_update_check;

	const checkForVersionUpdates = async () => {
		updateAvailable = null;
		version = await getVersionUpdates(getAccessToken()).catch(() => ({
			current: WEBUI_VERSION,
			latest: null
		}));
		if (version.latest) updateAvailable = compareVersion(version.latest, version.current);
	};

	onMount(() => {
		if (canCheckUpdates) void checkForVersionUpdates();
	});
</script>

<div class="bao-setting-item text-xs">
	<div class="bao-version-row">
		<div class="min-w-0 text-base-800 dark:text-base-200">{label}</div>
		<button
			type="button"
			class="bao-link-action bao-version-action {($settings?.highContrastMode ?? false) ? 'inline-flex min-h-6 items-center' : ''}"
			on:click={() => showChangelog.set(true)}
		>{seeWhatsNewLabel}</button>
	</div>
	<div class="bao-nested bao-version-row">
		<div class="min-w-0 flex flex-wrap items-center gap-x-1 text-base-500 dark:text-base-400">
			<BuildVersion />
			{#if canCheckUpdates}
				{#if version.latest === null}
					<span>{$i18n.t('Could not check for updates')}</span>
				{:else if updateAvailable === null}
					<span>{$i18n.t('Checking for updates...')}</span>
				{:else}
					<a class={($settings?.highContrastMode ?? false) ? 'inline-flex min-h-6 items-center' : ''} href="https://github.com/open-webui/open-webui/releases/tag/v{version.latest}" target="_blank" rel="noopener noreferrer">
						{updateAvailable ? `(v${version.latest} ${$i18n.t('available!')})` : $i18n.t('(latest)')}
					</a>
				{/if}
			{/if}
		</div>
		{#if canCheckUpdates}
			<button type="button" class="bao-link-action bao-version-action {($settings?.highContrastMode ?? false) ? 'inline-flex min-h-6 items-center' : ''}" on:click={checkForVersionUpdates}>{checkUpdatesLabel}</button>
		{/if}
	</div>
	{#if showLicense}
		<div class="bao-setting-description text-base-500 dark:text-base-400">
			{$i18n.t('Released under the')}
			<a href="https://github.com/open-webui/open-webui/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">Open WebUI License</a>
		</div>
	{/if}
</div>
