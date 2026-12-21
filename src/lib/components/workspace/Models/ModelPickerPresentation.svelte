<!-- ============================================================================== -->
<!-- GEN 1 — Model configuration picker presentation                                -->
<!--     Creator(s): Baobob Miller & ChatGPT                                        -->
<!-- ============================================================================== -->
<!-- ModelPickerPresentation.svelte                                workspace/Models -->
<!-- (Rev. v0.1.1-alpha)                                                            -->
<!-- Creation: (2026-12-16)                             Last Revision: (2026-12-16) -->
<!-- By: Baobob Miller & ChatGPT                        By: Baobob Miller & ChatGPT -->
<!--                                                                                -->
<!-- Description:                                                                   -->
<!--     Present existing selection content in an expanded model configuration row  -->
<!--     or retain the existing anchored dropdown for other callers.                -->
<!-- ============================================================================== -->
<script lang="ts">
	import Dropdown from '$lib/components/common/Dropdown.svelte';
	import { tick } from 'svelte';

	export let inline = false;
	export let show = false;
	export let anchorElement: HTMLElement | null = null;
	export let align: 'start' | 'end' = 'start';
	export let onOpenChange: (state: boolean) => void = () => {};

	let dropdown: Dropdown;
	let previousShow = show;
	$: if (inline && previousShow !== show) {
		previousShow = show;
		onOpenChange(show);
	}

	export const close = () => {
		if (inline) {
			show = false;
			// Return keyboard focus to the row after closing an in-page picker.
			void tick().then(() => anchorElement?.closest('button')?.focus());
		} else dropdown?.close();
	};
</script>

{#if inline}
	<div class="min-w-0">
		<slot />
		{#if show}
			<div class="bao-nested pb-2 pt-1">
				<slot name="content" />
			</div>
		{/if}
	</div>
{:else}
	<Dropdown bind:this={dropdown} bind:show {anchorElement} {align} {onOpenChange}>
		<slot />
		<svelte:fragment slot="content"><slot name="content" /></svelte:fragment>
	</Dropdown>
{/if}
