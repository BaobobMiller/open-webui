<script lang="ts">
	import DOMPurify from 'dompurify';

	import { getContext, tick } from 'svelte';

	import { WEBUI_NAME, config, settings, user, showChangelog } from '$lib/stores';
	import { activeNativeDialog } from '$lib/utils/modalPresentation';
	import { matchKeybinding, Shortcut } from '$lib/shortcuts';
	import { flyAndScale } from '$lib/utils/transitions';
	import { toast } from 'svelte-sonner';

	import { WEBUI_VERSION } from '$lib/constants';
	import { getChangelog } from '$lib/apis';

	import { updateUserSettings } from '$lib/apis/users';
	import XMark from '$lib/components/icons/XMark.svelte';

	const i18n = getContext('i18n');

	// The global request store is the sole owner of visibility. No nested show binding.
	let closing = false;

	type ChangelogEntry = {
		raw?: string;
	};
	type ChangelogVersion = {
		date: string;
		[section: string]: string | ChangelogEntry[];
	};

	let changelog: Record<string, ChangelogVersion> | null = null;
	let error = false;
	let loading = false;

	const init = async () => {
		if (changelog || loading || error) {
			return;
		}

		loading = true;
		try {
			changelog = await getChangelog();
			if (!changelog || !Object.keys(changelog).length) {
				changelog = null;
				error = true;
			}
		} catch (cause) {
			error = true;
			console.error('Could not load release notes:', cause);
		} finally {
			loading = false;
		}
	};

	const closeModal = async () => {
		if (!$showChangelog || closing) return;
		closing = true;
		const version = $config?.version;
		const accountId = $user?.id;
		const token = localStorage.token;
		// Close immediately, regardless of storage or network availability.
		showChangelog.set(false);
		if (!version || !accountId || !token || $settings?.version === version) return;
		const previousVersion = $settings?.version;
		settings.update((current) => ({ ...current, version }));
		try {
			const saved = await updateUserSettings(token, { ui: { version } });
			if (!saved) throw new Error('No acknowledgment returned by server');
			try { localStorage.version = version; } catch (cause) { console.warn('Could not update browser version marker:', cause); }
		} catch (cause) {
			console.error('Could not save release notes acknowledgment:', cause);
			// Roll back only our optimistic marker, and only for the same account/version.
			if ($user?.id === accountId && $settings?.version === version) {
				settings.update((current) => {
					const { version: _, ...remaining } = current;
					return previousVersion === undefined ? remaining : { ...remaining, version: previousVersion };
				});
			}
			toast.error($i18n.t('Could not save release notes acknowledgment.'));
		}
	};

	$: if ($showChangelog) {
		closing = false;
		error = false;
		void init();
	}

	// Browser top-layer dialogs do not compete with body-portaled settings
	// overlays or their CSS stacking order. Mount once per open request.
	const presentReleaseNotes = (node: HTMLDialogElement) => {
		let disposed = false;
		void tick().then(() => {
			if (disposed || !$showChangelog || !node.isConnected) return;
			activeNativeDialog.set(node);
			try {
				node.showModal();
			} catch (cause) {
				activeNativeDialog.set(null);
				console.error('Could not present release notes:', cause);
				toast.error($i18n.t('Could not load release notes.'));
				showChangelog.set(false);
			}
		});
		return {
			destroy() {
				disposed = true;
				if (node.open) node.close();
				activeNativeDialog.update((active) => active === node ? null : active);
			}
		};
	};

	const dismissOnKeyboard = (event: KeyboardEvent) => {
		if (event.isComposing || event.keyCode === 229) return;
		if (event.key === 'Escape' ||
			($settings?.keyboardShortcuts !== false && matchKeybinding(event) === Shortcut.CLOSE_MODAL)) {
			event.preventDefault();
			event.stopPropagation();
			void closeModal();
		}
	};

	const dismissOnBackdrop = (event: MouseEvent) => {
		const node = event.currentTarget as HTMLDialogElement;
		if (event.target !== node) return;
		const bounds = node.getBoundingClientRect();
		if (event.clientX < bounds.left || event.clientX > bounds.right ||
			event.clientY < bounds.top || event.clientY > bounds.bottom) {
			void closeModal();
		}
	};

	const formatDate = (date: string) => {
		if (!date) {
			return '';
		}

		const [year, month, day] = date.split('-');
		const months = [
			'Jan',
			'Feb',
			'Mar',
			'Apr',
			'May',
			'Jun',
			'Jul',
			'Aug',
			'Sep',
			'Oct',
			'Nov',
			'Dec'
		];
		const monthIndex = Number(month) - 1;

		return year && monthIndex >= 0 && monthIndex < months.length && day
			? `${months[monthIndex]} ${Number(day)}, ${year}`
			: date;
	};

	const getSectionEntries = (version: string, section: string) => {
		const entries = changelog?.[version]?.[section];
		return Array.isArray(entries) ? entries : [];
	};
</script>

{#if $showChangelog}
	<!-- svelte-ignore a11y_click_events_have_key_events -->
	<dialog
		use:presentReleaseNotes
		data-bao-release-notes
		aria-label={`${$i18n.t("What's New in")} ${$WEBUI_NAME}`}
		aria-modal="true"
		class="bao-release-notes-dialog bg-base-0 dark:bg-base-900 rounded-3xl overflow-hidden border border-base-0 dark:border-base-850 shadow-3xl"
		on:cancel={(event) => { event.preventDefault(); void closeModal(); }}
		on:keydown={dismissOnKeyboard}
		on:click={dismissOnBackdrop}
	>
	<div class="flex max-h-[80vh] flex-col" in:flyAndScale>
		<div
			class="flex shrink-0 items-start justify-between gap-4 px-4 pb-2.5 pt-3 dark:text-base-0 text-base-1000"
		>
			<div class="min-w-0">
				<!-- LICENSE covers this Open WebUI release identifier.
				Do not alter, remove, obscure, or replace it except as LICENSE permits:
				https://docs.openwebui.com/license. -->
				<h2 class="text-sm font-medium m-0 truncate">
					{$i18n.t("What's New in")}
					{$WEBUI_NAME}
				</h2>
				<div class="mt-1 flex items-center gap-2 text-xs text-base-500 dark:text-base-400">
					<span>{$i18n.t('Release Notes')}</span>
					<span class="h-1 w-1 rounded-full bg-base-300 dark:bg-base-700"></span>
					<span>v{WEBUI_VERSION}</span>
				</div>
			</div>

			<button
				class="flex h-8 shrink-0 items-center justify-center rounded-xl text-base-400 transition hover:text-base-700 dark:text-base-500 dark:hover:text-base-200 px-0"
				type="button"
				on:click={closeModal}
				aria-label={$i18n.t('Close')}
			>
				<XMark className={'size-4'} />
			</button>
		</div>

		<div
			class="min-h-0 flex-1 overflow-y-auto px-4 py-2 text-base-700 scrollbar-hidden dark:text-base-100"
		>
			{#if changelog}
				<div class="space-y-4">
					{#each Object.keys(changelog) as version}
						<section class="pe-1">
							<div class="mb-2">
								<h3 class="m-0 text-sm font-normal text-base-950 dark:text-base-0">v{version}</h3>
								<div class="mt-0.5 text-[0.6875rem] text-base-400 dark:text-base-500">
									{formatDate(changelog[version].date)}
								</div>
							</div>

							{#each Object.keys(changelog[version]).filter((section) => section !== 'date') as section}
								<div class="mb-3 w-full">
									<div
										class="mb-2 text-[0.6875rem] font-normal uppercase tracking-wide {section ===
										'added'
											? 'text-blue-600 dark:text-blue-300'
											: section === 'fixed'
												? 'text-green-600 dark:text-green-300'
												: section === 'changed'
													? 'text-yellow-700 dark:text-yellow-300'
													: section === 'removed'
														? 'text-red-600 dark:text-red-300'
														: 'text-base-500 dark:text-base-400'}"
									>
										{section}
									</div>

									<div class="space-y-2 text-[0.8125rem] leading-relaxed" role="list">
										{#each getSectionEntries(version, section) as entry}
											<div class="flex gap-2.5" role="none">
												<span
													class="mt-[0.6em] h-1 w-1 shrink-0 rounded-full bg-base-300 dark:bg-base-700"
													aria-hidden="true"
												></span>
												<div
													role="none"
													class="min-w-0 markdown-prose-sm list-none !max-w-none !text-[0.8125rem] text-base-600 dark:text-base-300 [&_*]:!my-0 [&_b]:!font-normal [&_strong]:!font-normal"
												>
													<!-- eslint-disable-next-line svelte/no-at-html-tags -->
													{@html DOMPurify.sanitize(entry?.raw)}
												</div>
											</div>
										{/each}
									</div>
								</div>
							{/each}
						</section>
					{/each}
				</div>
			{:else if error}
				<div class="flex flex-col items-center justify-center gap-3 py-16 text-center">
					<p class="text-sm text-base-500 dark:text-base-400">
						{$i18n.t('Could not load release notes.')}
					</p>
					<button
						type="button"
						on:click={() => {
							error = false;
							init();
						}}
						class="text-sm font-normal text-base-700 transition hover:text-base-1000 dark:text-base-300 dark:hover:text-base-0"
					>
						{$i18n.t('Retry')}
					</button>
				</div>
			{:else}
				<div
					class="flex items-center justify-center py-16 text-sm text-base-400 dark:text-base-500"
				>
					{$i18n.t('Loading release notes...')}
				</div>
			{/if}
		</div>

		<div class="flex shrink-0 justify-end px-4 pb-3.5 pt-1.5 text-xs">
			<button
				type="button"
				on:click={closeModal}
				class="font-normal text-base-600 transition hover:text-base-950 dark:text-base-400 dark:hover:text-base-0"
			>
				<span class="relative">{$i18n.t("Okay, Let's Go!")}</span>
			</button>
		</div>
	</div>
	</dialog>
{/if}

<style>
	.bao-release-notes-dialog {
		position: fixed;
		inset: 0;
		margin: auto;
		padding: 0;
		width: min(70rem, calc(100% - 1.5rem));
		max-width: calc(100% - 1.5rem);
		max-height: calc(100dvh - 1.5rem);
		color: inherit;
	}
	.bao-release-notes-dialog::backdrop {
		background: rgb(0 0 0 / 45%);
	}
	:global(.dark) .bao-release-notes-dialog::backdrop {
		background: rgb(0 0 0 / 60%);
	}
	:global(html:has(dialog[data-bao-release-notes][open])) {
		overflow: hidden;
	}
</style>
