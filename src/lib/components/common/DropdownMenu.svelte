<script lang="ts">
	export let className = '';
	export let style = '';
</script>

<div
	class={`app-dropdown-menu bao-menu-frame border border-base-100 dark:border-base-800 z-50 bg-base-0 dark:bg-base-850 dark:text-base-0 shadow-lg ${className} high-contrast:max-md:[&>button]:min-h-9 high-contrast:max-md:[&>a]:min-h-9 [&>button_svg]:size-3.5 [&>a_svg]:size-3.5 [&>hr]:my-0.5 [&>hr]:mx-1`}
	{style}
>
	<slot />
</div>
