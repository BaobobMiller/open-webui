<script lang="ts">
	import { getAccessToken } from '$lib/stores/session';
	import { getOllamaVersion } from '$lib/apis/ollama';
	import { WEBUI_BASE_URL } from '$lib/constants';
	import { WEBUI_NAME, config } from '$lib/stores';
	import { onMount, getContext } from 'svelte';

	import ApplicationVersionEntry from '$lib/components/common/ApplicationVersionEntry.svelte';
	import UserSettingSection from './UserSettingSection.svelte';
	import NightSky from './About/NightSky.svelte';
	import SponsorNotice from '$lib/components/admin/Users/SponsorNotice.svelte';

	const i18n: any = getContext('i18n');

	let ollamaVersion = '';

	// Easter egg: five quick clicks on the logo let night fall.
	let night = false;
	const launch = () => {
		night =
			!!$config?.features?.enable_easter_eggs &&
			!window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	};

	// Settings search reads these keys from the locale file, which i18n:parse cannot see: $i18n.t('settings.personal.about.sections.community.title')
	const communityLinks = [
		['GitHub', 'https://github.com/open-webui/open-webui'],
		['Enterprise', 'https://docs.openwebui.com/enterprise'],
		['Careers', 'https://careers.openwebui.com/'],
		['Sponsor', 'https://github.com/sponsors/open-webui'],
		['Discord', 'https://discord.gg/5rJgQTnV4s'],
		['Reddit', 'https://www.reddit.com/r/OpenWebUI/'],
		['X', 'https://x.com/OpenWebUI']
	];

	// $i18n.t('Emoji graphics provided by')
	// $i18n.t('licensed under')
	const licenses = [
		...APP_LICENSES,
		{
			name: 'Twemoji',
			version: '',
			license: 'CC-BY-4.0',
			url: 'https://github.com/jdecked/twemoji'
		},
		{ name: 'Inter', version: '', license: 'OFL-1.1', url: 'https://github.com/rsms/inter' },
		{
			name: 'Vazirmatn',
			version: '',
			license: 'OFL-1.1',
			url: 'https://github.com/rastikerdar/vazirmatn'
		}
	].sort((a, b) => a.name.replace('@', '').localeCompare(b.name.replace('@', '')));

	onMount(async () => {
		ollamaVersion = await getOllamaVersion(getAccessToken()).catch((error) => {
			return '';
		});
	});
</script>

<div id="tab-about" class="relative flex flex-col h-full justify-between text-sm">
	<div class="flex-1 min-h-0 overflow-y-auto scrollbar-hover pe-1.5">
		<UserSettingSection title={$i18n.t('settings.personal.about.title')} first>
			<!-- LICENSE covers this Open WebUI About identifier.
			Do not alter, remove, obscure, or replace it except as LICENSE permits:
			https://docs.openwebui.com/license. -->
			<ApplicationVersionEntry
				label={`${$WEBUI_NAME} ${$i18n.t('settings.personal.about.sections.version.title')}`}
				seeWhatsNewLabel={$i18n.t('settings.personal.about.seeWhatSNew.label')}
				checkUpdatesLabel={$i18n.t('settings.personal.about.checkForUpdates.label')}
				showLicense
			/>

			{#if $config?.license_metadata}
				<!-- LICENSE covers this Open WebUI license attribution.
				Do not alter, remove, obscure, or replace it except as LICENSE permits:
				https://docs.openwebui.com/license. -->
				<div class="text-xs text-base-600 dark:text-base-400">
					{#if !$WEBUI_NAME.includes('Open WebUI')}
						<span>{$WEBUI_NAME}</span> -
					{/if}
					<span class="capitalize">{$config?.license_metadata?.type}</span>
					{$i18n.t('license purchased by')}
					<span class="capitalize">{$config?.license_metadata?.organization_name}</span>
				</div>
			{:else}
				<div class="bao-link-row text-xs">
					{#each communityLinks as [label, href], idx}
						{#if idx > 0}<span aria-hidden="true">·</span>{/if}
						<a class="hover:text-base-700 dark:hover:text-base-400" {href} target="_blank"
							>{label}</a
						>
					{/each}
				</div>
			{/if}
		</UserSettingSection>

		{#if ollamaVersion}
			<UserSettingSection title={$i18n.t('settings.personal.about.sections.ollamaVersion.title')}>
				<div class="text-xs text-base-600 dark:text-base-400">
					{ollamaVersion ?? 'N/A'}
				</div>
			</UserSettingSection>
		{/if}

		<UserSettingSection>
			<details class="text-xs">
				<summary
					class="w-fit cursor-pointer text-xs text-base-800 dark:text-base-200"
				>
					{$i18n.t('Third-party notices')}
				</summary>
				<div class="bao-nested flex flex-wrap gap-x-2.5 gap-y-0.5 text-xs">
					{#each licenses as { name, version, license, url }}
						<a class="hover:text-base-500" href={url} target="_blank"
							>{name}{version ? ` ${version}` : ''}{license ? ` · ${license}` : ''}</a
						>
					{/each}
				</div>
				<a
					class="bao-nested block w-fit text-xs hover:text-base-500"
					href="https://github.com/open-webui/open-webui"
					target="_blank"
					>{$i18n.t('Full license texts ship with Open WebUI and alongside each package.')}</a
				>
			</details>

			<div class="bao-setting-description text-xs text-base-500 dark:text-base-400">
				{$i18n.t('Created by')}
				<a href="https://github.com/tjbck" target="_blank">Tim J. Baek</a>
				<span aria-hidden="true">·</span>
				Per aspera ad astra
			</div>

			<footer class="bao-inline-footer text-xs text-base-500 dark:text-base-400">
				<!-- LICENSE covers this Open WebUI copyright attribution.
				Do not alter, remove, obscure, or replace it except as LICENSE permits:
				https://docs.openwebui.com/license. -->
				{$i18n.t('Copyright (c)')}
				{new Date().getFullYear()}
				<a href="https://openwebui.com" target="_blank" class="underline">Open WebUI Inc.</a>
				<a href="https://github.com/open-webui/open-webui/blob/main/LICENSE" target="_blank"
					>{$i18n.t('All rights reserved.')}</a
				>
			</footer>

			<!-- LICENSE covers this Open WebUI logo.
			Do not alter, remove, obscure, or replace it except as LICENSE permits:
			https://docs.openwebui.com/license. -->
			<!-- svelte-ignore a11y_click_events_have_key_events a11y_no_noninteractive_element_interactions -->
			<img
				src="{WEBUI_BASE_URL}/static/splash.png"
				alt="Open WebUI"
				class="relative z-[2] mt-8 -ms-1 size-10 opacity-10 dark:invert {night ? 'glow' : ''}"
				on:click={(e) => e.detail === 5 && launch()}
			/>
		</UserSettingSection>

		<SponsorNotice />
	</div>

	{#if night}
		<NightSky onDone={() => (night = false)} />
	{/if}
</div>

<style>
	/* The mark glows while night falls. */
	.glow {
		animation: glow 4s ease-in-out;
	}

	@keyframes glow {
		25%,
		75% {
			opacity: 0.9;
		}
	}
</style>
