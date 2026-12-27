<script lang="ts">
	import { getContext, onMount } from 'svelte';
	import { getAccessToken, hasSession } from '$lib/stores/session';
	import { getOllamaConnectionStatus, type OllamaConnectionStatus } from '$lib/apis/ollama';
	import { socketLost, ollamaConnectionStatus } from '$lib/stores';
	import { toast } from 'svelte-sonner';
	import { describeOllamaOutage, isOllamaUnavailable, ollamaOutageKey } from '$lib/utils/connection-status';

	const i18n: any = getContext('i18n');
	let status: OllamaConnectionStatus | null = null;

	onMount(() => {
		let stopped = false;
		let timer: ReturnType<typeof setTimeout> | undefined;
		let pending: AbortController | null = null;
		const clear = () => { if (timer !== undefined) clearTimeout(timer); timer = undefined; };
		const check = async () => {
			clear();
			if (stopped || document.visibilityState !== 'visible' || pending || !hasSession()) return;
			if (!$socketLost) {
				const controller = new AbortController();
				pending = controller;
				const timeout = setTimeout(() => controller.abort(), 5000);
				try {
					const next = await getOllamaConnectionStatus(getAccessToken(), controller.signal);
					if (!stopped && !controller.signal.aborted && !$socketLost) {
						const previousKey = ollamaOutageKey(status);
						const nextKey = ollamaOutageKey(next);
						if (nextKey && previousKey !== nextKey) {
							toast.warning(describeOllamaOutage(next, (key) => $i18n.t(key)));
						} else if (previousKey && next.enabled && next.total > 0 && !nextKey) {
							toast.success($i18n.t('Ollama reconnected'));
						}
						status = next;
						ollamaConnectionStatus.set(next);
					}
				} catch {
					// An unavailable WebUI/API is not proof that its Ollama backend is down.
				} finally {
					clearTimeout(timeout);
					pending = null;
				}
			}
			if (!stopped && document.visibilityState === 'visible') {
				const unavailable = $socketLost || isOllamaUnavailable(status);
				timer = setTimeout(check, unavailable ? 5000 : 30000);
			}
		};
		const visibility = () => {
			clear();
			if (document.visibilityState === 'visible') void check();
			else pending?.abort();
		};
		document.addEventListener('visibilitychange', visibility);
		const unsubscribe = socketLost.subscribe((lost) => { if (!lost) void check(); });
		return () => {
			stopped = true;
			clear();
			pending?.abort();
			unsubscribe();
			ollamaConnectionStatus.set(null);
			document.removeEventListener('visibilitychange', visibility);
		};
	});

</script>
