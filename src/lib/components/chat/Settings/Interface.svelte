<!--
==============================================================================
GEN 1 — Open WebUI
    Creator(s): Baobob Miller & ChatGPT
==============================================================================
Interface.svelte    src/lib/components/chat/Settings
(Rev. v0.1.0-alpha)
Creation: (2026-12-12)    Last Revision: (2026-12-12)
By: Baobob Miller & ChatGPT    By: Baobob Miller & ChatGPT

Description:
    Personal interface settings using the shared editor.
==============================================================================
-->
<script lang="ts">
	import { getContext } from 'svelte';
	import { toast } from 'svelte-sonner';
	import InterfaceSettings from '$lib/components/common/InterfaceSettings.svelte';

	const i18n: any = getContext('i18n');
	export let saveSettings: Function;
	export let personalSettingsValue: Record<string, any> = {};
	let interfaceSettings: InterfaceSettings;
</script>

<form id="tab-interface" class="flex flex-col h-full justify-between text-sm" on:submit|preventDefault={async () => {
	try {
		await interfaceSettings?.save();
		toast.success($i18n.t('Settings saved successfully!'));
	} catch (error) {
		toast.error(String(error));
	}
}}>
	<div class="flex-1 min-h-0 overflow-y-auto scrollbar-hover pe-1.5">
		<InterfaceSettings bind:this={interfaceSettings} {saveSettings} {personalSettingsValue} />
	</div>
	<div class="shrink-0 flex justify-end pt-3">
		<button type="submit" class="rounded-lg bg-base-900 px-2.5 h-7 text-xs text-base-0 dark:bg-base-100 dark:text-base-900">{$i18n.t('Save')}</button>
	</div>
</form>
