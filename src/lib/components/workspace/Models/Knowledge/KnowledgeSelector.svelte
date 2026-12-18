<script lang="ts">
	import { onMount, onDestroy, getContext, createEventDispatcher, tick } from 'svelte';
	import { config, user } from '$lib/stores';
	import { searchNotes } from '$lib/apis/notes';
	import { searchKnowledgeBases, searchKnowledgeFiles } from '$lib/apis/knowledge';

	import { decodeString } from '$lib/utils';

	import ModelPickerPresentation from '../ModelPickerPresentation.svelte';
	import Spinner from '$lib/components/common/Spinner.svelte';
	import Search from '$lib/components/icons/Search.svelte';
	import Database from '$lib/components/icons/Database.svelte';
	import PageEdit from '$lib/components/icons/PageEdit.svelte';
	import DocumentPage from '$lib/components/icons/DocumentPage.svelte';

	const i18n = getContext<typeof import('$lib/i18n').default>('i18n');
	const dispatch = createEventDispatcher();

	export let onClose: Function = () => {};

	export let show = false;
	export let anchorElement: HTMLElement | null = null;
	export let align: 'start' | 'end' = 'start';
	export let selectedItems: any[] = [];
	export let inline = false;
	export let checkmarkSelection = false;
	let dropdown: ModelPickerPresentation;
	export const close = () => dropdown.close();
	export let disabled = false;
	let inputElement: HTMLInputElement | null = null;

	$: if (disabled && show) show = false;
	let query = '';
	let resultsMessage = '';
	let searchDebounceTimer: ReturnType<typeof setTimeout>;

	let noteItems: any[] = [];
	let knowledgeItems: any[] = [];
	let fileItems: any[] = [];

	let items: any[] = [];
	const sameItem = (a: any, b: any) =>
		a === b || (a.id != null && a.id === b.id && a.type === b.type);
	const matchesQuery = (item: any, search: string) =>
		!search.trim() || [item.name, item.id, item.description].some(
			(value) => typeof value === 'string' && value.toLowerCase().includes(search.trim().toLowerCase())
		);
	const category = (item: any) =>
		item.type || (item.legacy ? 'collection' : 'other');
	const groups = [
		{ key: 'note', label: 'Notes' },
		{ key: 'collection', label: 'Knowledge Base' },
		{ key: 'file', label: 'Files' },
		{ key: 'chat', label: 'Chats' },
		{ key: 'folder', label: 'Folders' },
		{ key: 'other', label: 'Other' }
	];
	$: availableItems = [...(canUseNotes ? noteItems : []), ...knowledgeItems, ...fileItems];
	$: checkedItems = checkmarkSelection
		? [...availableItems, ...selectedItems.filter((item) =>
			!availableItems.some((available) => sameItem(available, item)) && matchesQuery(item, query))]
		: [];
	$: checkedGroups = groups.map((group) => ({
		...group,
		items: checkedItems.filter((item) => group.key === 'other'
			? !groups.some((candidate) => candidate.key !== 'other' && candidate.key === category(item))
			: category(item) === group.key)
	})).filter((group) => group.items.length > 0);

	$: canUseNotes =
		($config?.features?.enable_notes ?? false) &&
		($user?.role === 'admin' || ($user?.permissions?.features?.notes ?? true));

	$: items = [...(canUseNotes ? noteItems : []), ...knowledgeItems, ...fileItems].filter(
		(item) =>
			!selectedItems.some((selected) => selected.id === item.id && selected.type === item.type)
	);

	const handleSearchInput = () => {
		clearTimeout(searchDebounceTimer);
		searchDebounceTimer = setTimeout(() => {
			getItems();
		}, 300);
	};

	onDestroy(() => {
		clearTimeout(searchDebounceTimer);
	});

	const getItems = async () => {
		await Promise.all([getNoteItems(), getKnowledgeItems(), getKnowledgeFileItems()]);
		await tick();
		const count = checkmarkSelection ? checkedItems.length : items.length;
		resultsMessage = !query
			? ''
			: count === 0
				? $i18n.t('No knowledge found')
				: count === 1
					? $i18n.t('1 item')
					: $i18n.t('{{count}} items', { count });
	};

	const getNoteItems = async () => {
		if (!canUseNotes) return;

		const res = await searchNotes(localStorage.token, query).catch(() => {
			return null;
		});

		if (res) {
			noteItems = res.items.map((note) => {
				return {
					...note,
					type: 'note',
					name: note.title
				};
			});
		}
	};

	const getKnowledgeItems = async () => {
		const res = await searchKnowledgeBases(localStorage.token, query).catch(() => {
			return null;
		});

		if (res) {
			knowledgeItems = res.items.map((note) => {
				return {
					...note,
					type: 'collection'
				};
			});
		}
	};

	const getKnowledgeFileItems = async () => {
		const res = await searchKnowledgeFiles(localStorage.token, query).catch(() => {
			return null;
		});

		if (res) {
			fileItems = res.items.map((file) => {
				return {
					...file,
					type: 'file',
					name: file.meta?.name || file.filename,
					description: file.description || ''
				};
			});
		}
	};

	onMount(async () => {
		getItems();
	});
</script>

<ModelPickerPresentation
	bind:this={dropdown}
	{inline}
	{anchorElement}
	{align}
	bind:show
	onOpenChange={async (state) => {
		if (disabled) {
			show = false;
			return;
		}
		if (state) {
			await tick();
			inputElement?.focus();
		} else {
			onClose();
			query = '';
			handleSearchInput();
		}
	}}
>
	<slot />
	<div
		slot="content"
		class="flex flex-col text-base-900 dark:text-base-100 {inline ? 'w-full min-w-0' : 'w-96 max-w-[calc(100vw-2rem)] rounded-xl border border-base-200 bg-base-0 p-1 shadow-lg dark:border-base-800 dark:bg-base-850'}"
	>
		<div class="flex items-center gap-2 px-2 py-1">
			<Search className="size-3.5 text-base-500" />
			<div class="sr-only" aria-live="polite" aria-atomic="true">{resultsMessage}</div>
			<input
				bind:this={inputElement}
				bind:value={query}
				on:input={handleSearchInput}
				class="min-w-0 w-full bg-transparent py-0.5 text-xs placeholder:text-base-500 dark:placeholder:text-base-400 outline-hidden"
				aria-label={checkmarkSelection ? $i18n.t('Search Knowledgebase') : $i18n.t('Search knowledge')}
				placeholder={checkmarkSelection ? $i18n.t('Search Knowledgebase') : $i18n.t('Search knowledge')}
			/>
		</div>
		<div class={inline ? 'min-w-0' : 'max-h-72 overflow-y-auto'}>

			{#if checkmarkSelection}
				{#if checkedGroups.length === 0}
					<div class="px-3 py-4 text-xs leading-5 text-base-500 dark:text-base-400">
						{$i18n.t('No knowledge found')}
						{#if !query}<p>{$i18n.t('Upload files or add sources in the Knowledge workspace.')}</p>{/if}
					</div>
				{:else}
					{#each checkedGroups as group (group.key)}
						<div class="min-w-0">
							<div class="px-2 py-1 text-[0.6875rem] text-base-500 dark:text-base-400">{$i18n.t(group.label)}</div>
							<div class="bao-nested flex min-w-0 flex-col">
								{#each group.items as item}
									{@const selectedIndex = selectedItems.findIndex((selected) => sameItem(selected, item))}
									{@const selected = selectedIndex >= 0}
									<div class="flex min-w-0 items-center gap-1">
										<button type="button" {disabled} aria-pressed={selected}
											class="flex min-h-7 min-w-0 flex-1 items-center gap-2 rounded-xl px-2 py-1 text-start text-xs hover:bg-base-50 dark:hover:bg-base-800"
											title={selected && selectedItems[selectedIndex]?.status === 'error' ? selectedItems[selectedIndex]?.error : item.description || item.name || item.id}
											on:click={() => {
												if (disabled) return;
												if (selected) dispatch('deselect', selectedIndex);
												else dispatch('select', item);
												inputElement?.focus();
											}}>
											<span class="flex size-3.5 shrink-0 items-center justify-center" aria-hidden="true">
												{#if selected}
													<svg class="size-3.5 shrink-0 text-base-500 dark:text-base-400" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
														<path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="m5 12 4.7 4.5 9.3-9" />
													</svg>
												{/if}
											</span>
											<span class="min-w-0 truncate">{decodeString(item.name || item.id || '')}</span>
											{#if selected && selectedItems[selectedIndex]?.status === 'uploading'}
												<Spinner className="size-3.5 shrink-0" />
												<span class="min-w-0 truncate text-base-400">{$i18n.t('Uploading')}</span>
											{:else if selected && selectedItems[selectedIndex]?.status === 'error'}
												<span class="min-w-0 truncate text-base-400">{$i18n.t('Failed')}</span>
											{/if}
										</button>
										{#if selected}
											<button type="button" {disabled} aria-label={$i18n.t('Edit')} title={$i18n.t('Edit')}
												class="flex size-5 shrink-0 items-center justify-center text-base-400 dark:text-base-500"
												on:click={() => { if (!disabled) dispatch('edit', selectedIndex); }}>
												<PageEdit className="size-3.5" />
											</button>
										{/if}
									</div>
								{/each}
							</div>
						</div>
					{/each}
				{/if}
			{:else}
			{#if selectedItems.length && $$slots.selected}
				<div class="px-2 py-1 text-[0.6875rem] text-base-500 dark:text-base-400">
					{$i18n.t('Selected')}
				</div>
				<slot name="selected" />
			{/if}
			{#if items.length === 0 && (query || !selectedItems.length || !$$slots.selected)}
				<div class="px-3 py-4 text-xs leading-5 text-base-500 dark:text-base-400">
					{$i18n.t('No knowledge found')}
					{#if !query}<p>
							{$i18n.t('Upload files or add sources in the Knowledge workspace.')}
						</p>{/if}
				</div>
			{:else}
				{#each items as item, i}
					{#if i === 0 || item.type !== items[i - 1].type}
						<div class="px-2 py-1 text-[0.6875rem] text-base-500 dark:text-base-400">
							{item.type === 'note'
								? $i18n.t('Notes')
								: item.type === 'collection'
									? $i18n.t('Knowledge')
									: $i18n.t('Files')}
						</div>
					{/if}
					<button
						type="button"
						{disabled}
						class="flex min-h-7 w-full items-center gap-2 rounded-xl px-2 py-1 text-start text-xs hover:bg-base-50 dark:hover:bg-base-800"
						on:click={() => {
							if (!disabled) dispatch('select', item);
							inputElement?.focus();
						}}
					>
						<span class="shrink-0 text-base-500">
							{#if item.type === 'note'}<PageEdit
									className="size-3.5"
								/>{:else if item.type === 'collection'}<Database
									className="size-3.5"
								/>{:else}<DocumentPage className="size-3.5" />{/if}
						</span>
						<span class="truncate">{decodeString(item.name)}</span>
					</button>
				{/each}
			{/if}
			{/if}
		</div>
		<div
			class="mt-1 flex items-center justify-between gap-3 px-2 py-1.5 text-xs text-base-500 dark:text-base-400"
		>
			<slot name="actions" />
		</div>
	</div>
</ModelPickerPresentation>
