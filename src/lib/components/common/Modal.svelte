<script context="module" lang="ts">
	// All instances share a scroll lock, including nested dialogs closed out of order.
	const activeModals = new Set<HTMLDivElement>();
	let originalBodyOverflow = '';
	const acquireModal = (element: HTMLDivElement) => {
		if (activeModals.size === 0) originalBodyOverflow = document.body.style.overflow;
		activeModals.add(element);
		document.body.style.overflow = 'hidden';
	};
	const releaseModal = (element: HTMLDivElement) => {
		if (activeModals.delete(element) && activeModals.size === 0) {
			document.body.style.overflow = originalBodyOverflow;
		}
	};
</script>

<script lang="ts">
	import { onDestroy } from 'svelte';
	import { get } from 'svelte/store';
	import { activeNativeDialog } from '$lib/utils/modalPresentation';
	import { fade } from 'svelte/transition';

	import { flyAndScale } from '$lib/utils/transitions';
	import * as FocusTrap from 'focus-trap';
	import { settings } from '$lib/stores';
	import { matchKeybinding, Shortcut } from '$lib/shortcuts';
	export let show = true;
	export let size = 'md';
	export let containerClassName = 'p-3';
	export let className = 'bg-base-0 dark:bg-base-900 rounded-3xl';
	export let onRequestClose: (() => void) | null = null;
	export let ariaLabel: string | undefined = undefined;
	const requestClose = () => (onRequestClose ? onRequestClose() : (show = false));

	let backdropClick = false;
	let modalElement: HTMLDivElement | null = null;
	let activeModalElement: HTMLDivElement | null = null;
	// Create focus trap to trap user tabs inside modal
	// https://www.w3.org/WAI/WCAG21/Understanding/focus-order.html
	// https://www.w3.org/WAI/WCAG21/Understanding/keyboard.html
	let focusTrap: FocusTrap.FocusTrap | null = null;
	let returnFocusTarget: HTMLElement | null = null;

	const sizeToWidth = (size: string) => {
		if (size === 'full') {
			return 'w-full';
		}
		if (size === 'xs') {
			return 'w-[16rem]';
		} else if (size === 'sm') {
			return 'w-[30rem]';
		} else if (size === 'md') {
			return 'w-[42rem]';
		} else if (size === 'lg') {
			return 'w-[56rem]';
		} else if (size === 'xl') {
			return 'w-[70rem]';
		} else if (size === '2xl') {
			return 'w-[84rem]';
		} else if (size === '3xl') {
			return 'w-[100rem]';
		} else {
			return 'w-[56rem]';
		}
	};

	const handleKeyDown = (event: KeyboardEvent) => {
		if (event.isComposing || event.keyCode === 229) return;
		if (
			(event.key === 'Escape' ||
				($settings?.keyboardShortcuts !== false &&
					matchKeybinding(event) === Shortcut.CLOSE_MODAL)) &&
			!(
				event.target instanceof Element &&
				event.target.closest('[role="menu"], [role="listbox"], [data-dropdown]')
			) &&
			isTopModal()
		) {
			requestClose();
		}
	};

	const handleFocusOutside = (event: FocusEvent) => {
		if (
			isTopModal() &&
			event.target instanceof HTMLElement &&
			!modalElement?.contains(event.target) &&
			!event.target.closest('[role="menu"], [role="listbox"], [data-dropdown]')
		) {
			returnFocusTarget = event.target;
		}
	};

	const getReturnFocus = (previous: HTMLElement | SVGElement) =>
		previous.isConnected ? previous : (returnFocusTarget ?? previous);

	const isTopModal = () => {
		const modals = document.getElementsByClassName('modal');
		return !get(activeNativeDialog) && modals.length > 0 && modals[modals.length - 1] === activeModalElement;
	};

	let unsubscribeNativeDialog: (() => void) | undefined;
	let handleOutsideInteraction: ((event: Event) => void) | undefined;
	let handleModalFocusIn: (() => void) | undefined;
	const release = () => {
		if (typeof document === 'undefined') return;
		// Remove handlers before deactivation can restore focus to the underlying dialog.
		const trap = focusTrap;
		focusTrap = null;
		unsubscribeNativeDialog?.();
		unsubscribeNativeDialog = undefined;
		if (handleOutsideInteraction) {
			document.removeEventListener('pointerdown', handleOutsideInteraction, true);
			window.removeEventListener('focusin', handleOutsideInteraction, true);
		}
		if (handleModalFocusIn) activeModalElement?.removeEventListener('focusin', handleModalFocusIn);
		window.removeEventListener('focusin', handleFocusOutside, true);
		window.removeEventListener('keydown', handleKeyDown);
		if (activeModalElement) {
			const element = activeModalElement;
			activeModalElement = null;
			element.remove();
			releaseModal(element);
		}
		trap?.deactivate();
		handleOutsideInteraction = undefined;
		handleModalFocusIn = undefined;
	};

	$: if (show && modalElement) {
		activateModal(modalElement);
	} else {
		release();
	}

	const activateModal = (element: HTMLDivElement) => {
		if (activeModalElement === element) return;
		if (activeModalElement) release();
		activeModalElement = element;
		document.body.appendChild(element);
		acquireModal(element);
		returnFocusTarget = null;
		focusTrap = FocusTrap.createFocusTrap(element, {
			fallbackFocus: element,
			escapeDeactivates: false,
			setReturnFocus: getReturnFocus,
			allowOutsideClick: (e) => {
				return (
					e.target instanceof Element &&
					(e.target.closest('[data-sonner-toast]') !== null ||
						e.target.closest('.modal-content') === null)
				);
			}
		});
		focusTrap.activate();
		// A browser-native modal is above every ordinary CSS overlay. Suspend
		// our focus trap until that top-layer dialog is dismissed.
		unsubscribeNativeDialog = activeNativeDialog.subscribe((nativeDialog) => {
			if (nativeDialog) focusTrap?.pause();
			else if (isTopModal()) focusTrap?.unpause();
		});

		// Portaled menus need keyboard focus as well as pointer interaction.
		handleOutsideInteraction = (e) => {
			// An underlying dialog must not reclaim focus from a newer dialog.
			if (!isTopModal()) return;
			if (
				focusTrap &&
				modalElement &&
				e.target instanceof Node &&
				!modalElement.contains(e.target) &&
				(e.type === 'pointerdown' ||
					(e.target instanceof Element &&
						e.target.closest(
							'[role="menu"], [role="listbox"], [role="combobox"], [data-dropdown]'
						)))
			) {
				focusTrap.pause();
			} else if (
				focusTrap &&
				modalElement &&
				e.target instanceof Element &&
				modalElement.compareDocumentPosition(e.target) & Node.DOCUMENT_POSITION_PRECEDING &&
				!e.target.closest('[data-sonner-toast]')
			) {
				focusTrap.unpause();
			}
		};
		handleModalFocusIn = () => {
			if (focusTrap && isTopModal()) {
				focusTrap.unpause();
			}
		};
		document.addEventListener('pointerdown', handleOutsideInteraction, true);
		window.addEventListener('focusin', handleOutsideInteraction, true);
		element.addEventListener('focusin', handleModalFocusIn);
		window.addEventListener('focusin', handleFocusOutside, true);

		window.addEventListener('keydown', handleKeyDown);
	};

	onDestroy(release);
</script>

{#if show}
	<!-- svelte-ignore a11y-click-events-have-key-events -->
	<!-- svelte-ignore a11y-no-static-element-interactions -->
	<!-- svelte-ignore a11y-no-noninteractive-element-interactions -->
	<div
		bind:this={modalElement}
		aria-modal="true"
		aria-label={ariaLabel}
		role="dialog"
		tabindex="-1"
		class="modal fixed top-0 end-0 start-0 bottom-0 bg-base-1000/45 dark:bg-base-1000/60 w-full h-screen max-h-[100dvh] {containerClassName}  flex justify-center z-9999 overflow-y-auto overscroll-contain"
		style="scrollbar-gutter: stable;"
		in:fade={{ duration: 10 }}
		on:mousedown|capture={(e) => {
			backdropClick = e.button === 0 && e.target === e.currentTarget;
		}}
		on:mouseup|capture={(e) => {
			backdropClick =
				backdropClick && document.elementFromPoint(e.clientX, e.clientY) === e.currentTarget;
		}}
		on:click|self={() => {
			if (backdropClick && isTopModal()) requestClose();
			backdropClick = false;
		}}
	>
		<div
			class="m-auto max-w-full {sizeToWidth(size)} {size !== 'full'
				? 'mx-2'
				: ''} shadow-3xl min-h-fit scrollbar-hidden {className} border border-base-0 dark:border-base-850"
			in:flyAndScale
			on:mousedown={(e) => {
				e.stopPropagation();
			}}
		>
			<slot />
		</div>
	</div>
{/if}

<style>
	.modal-content {
		animation: scaleUp 0.1s ease-out forwards;
	}

	@keyframes scaleUp {
		from {
			transform: scale(0.985);
			opacity: 0;
		}
		to {
			transform: scale(1);
			opacity: 1;
		}
	}
</style>
