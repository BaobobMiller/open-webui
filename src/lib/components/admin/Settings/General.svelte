<script lang="ts">
	import { getAccessToken, clearAccessToken } from '$lib/stores/session';
	import DOMPurify from 'dompurify';

	import { getBackendConfig } from '$lib/apis';
	import { getAdminConfig, updateAdminConfig } from '$lib/apis/auths';
	import ApplicationVersionEntry from '$lib/components/common/ApplicationVersionEntry.svelte';
	import { config, WEBUI_NAME } from '$lib/stores';
	import { getChangedKeys } from '$lib/utils';
	import { onMount, getContext, tick } from 'svelte';
	import { toast } from 'svelte-sonner';
	import Events from './Events.svelte';
	import AdminSettingField from './AdminSettingField.svelte';
	import AdminSettingSection from './AdminSettingSection.svelte';
	import AdminSettingSaveButton from './AdminSettingSaveButton.svelte';

	const i18n: any = getContext('i18n');

	export let saveHandler: Function;

	let adminConfig: any = null;
	let saving = false;

	let savedConfig: Record<string, any> | null = null;

	export let dirty = false;
	$: dirty = getChangedKeys(savedConfig, settings).length > 0;
	$: settings = { WEBUI_URL: adminConfig?.WEBUI_URL };
	$: settingLabels = {
		WEBUI_URL: $i18n.t('settings.admin.general.webuiUrl.label')
	};
	const inputClass =
		'w-full h-7 rounded-lg border border-base-100/50 bg-base-50/40 px-2 text-xs text-base-700 outline-hidden transition-colors placeholder:text-base-300 focus:border-blue-400 dark:border-base-0/[0.04] dark:bg-base-0/[0.03] dark:text-base-300 dark:placeholder:text-base-700 dark:focus:border-blue-500';
	const updateHandler = async () => {
		if (saving) return;
		saving = true;
		try {
			const res = await updateAdminConfig(getAccessToken(), adminConfig);
			if (!res) throw new Error($i18n.t('Failed to update settings'));
			if (res.sessions_revoked) {
				clearAccessToken();
				window.location.href = '/auth?state=logout&form=signin';
				return;
			}
			savedConfig = structuredClone(settings);
			await config.set(await getBackendConfig());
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

		await tick();
		savedConfig = structuredClone(settings);
	});
</script>

<form
	class="flex h-full flex-col justify-between text-sm"
	on:submit|preventDefault={async () => {
		updateHandler();
	}}
>
	<div class="flex-1 min-h-0 overflow-y-auto scrollbar-hover pe-1.5">
		{#if adminConfig !== null}
			<AdminSettingSection title={$i18n.t('settings.admin.general.title')} first>
				<!-- $i18n.t('settings.admin.general.version.label') -->
				<ApplicationVersionEntry
					label={`${$WEBUI_NAME} ${$i18n.t('settings.personal.about.sections.version.title')}`}
					seeWhatsNewLabel={$i18n.t('settings.admin.general.seeWhatSNew.label')}
					checkUpdatesLabel={$i18n.t('settings.admin.general.checkForUpdates.label')}
				/>

				<div class="text-xs">
					<div class="flex items-start justify-between gap-4">
						<div class="min-w-0">
							<div class="text-base-800 dark:text-base-200">
								{$i18n.t('settings.admin.general.help.label')}
							</div>
							<div class="bao-setting-description text-base-500 dark:text-base-400">
								<!-- LICENSE covers this Open WebUI wordmark.
								Do not alter, remove, obscure, or replace it except as LICENSE permits:
								https://docs.openwebui.com/license. -->
								{$i18n.t('settings.admin.general.help.description')}
							</div>
						</div>

						<a
							class="shrink-0 text-base-500 transition-colors hover:text-base-900 dark:text-base-500 dark:hover:text-base-0"
							href="https://docs.openwebui.com/"
							target="_blank"
						>
							{$i18n.t('Documentation')}
						</a>
					</div>

					<div class="bao-link-row">
						<a
							class="hover:text-base-700 dark:hover:text-base-300"
							href="https://discord.gg/5rJgQTnV4s"
							target="_blank">Discord</a
						>
						<a
							class="hover:text-base-700 dark:hover:text-base-300"
							href="https://twitter.com/OpenWebUI"
							target="_blank">X</a
						>
						<a
							class="hover:text-base-700 dark:hover:text-base-300"
							href="https://github.com/open-webui/open-webui"
							target="_blank">GitHub</a
						>
					</div>
				</div>

				<div class="text-xs">
					<!-- LICENSE covers this Open WebUI license attribution.
					Do not alter, remove, obscure, or replace it except as LICENSE permits:
					https://docs.openwebui.com/license. -->
					<div class="text-base-800 dark:text-base-200">
						{$i18n.t('settings.admin.general.license.label')}
					</div>

					{#if $config?.license_metadata}
						<a
							href="https://docs.openwebui.com/enterprise"
							target="_blank"
							class="bao-nested block text-base-500"
						>
							<span class="capitalize text-base-1000 dark:text-base-0"
								>{$config?.license_metadata?.type} license</span
							>
							{$i18n.t('registered to')}
							<span class="capitalize text-base-1000 dark:text-base-0"
								>{$config?.license_metadata?.organization_name}</span
							>
							for
							<span class="text-base-1000 dark:text-base-0"
								>{$config?.license_metadata?.seats ?? 'Unlimited'} users.</span
							>
						</a>
						{#if $config?.license_metadata?.html}
							<div class="bao-setting-description text-base-500">
								{@html DOMPurify.sanitize($config?.license_metadata?.html)}
							</div>
						{/if}
					{:else}
						<a
							class="bao-nested block text-base-400 transition-colors hover:text-base-700 dark:text-base-600 dark:hover:text-base-300"
							href="https://docs.openwebui.com/enterprise"
							target="_blank"
						>
							{$i18n.t(
								'Upgrade to a licensed plan for enhanced capabilities, including custom theming and branding, and dedicated support.'
							)}
						</a>
					{/if}
				</div>
				<AdminSettingField
					label={$i18n.t('settings.admin.general.webuiUrl.label')}
					description={$i18n.t('settings.admin.general.webuiUrl.description')}
					forId="webui-url"
				>
					<input
						id="webui-url"
						class={inputClass}
						type="text"
						placeholder={`e.g.) "http://localhost:3000"`}
						bind:value={adminConfig.WEBUI_URL}
					/>
				</AdminSettingField>
			</AdminSettingSection>

			<Events />
		{/if}
	</div>

	<div class="flex justify-end pt-3 text-sm font-normal">
		<AdminSettingSaveButton {settings} {savedConfig} labels={settingLabels} disabled={saving} />
	</div>
</form>
