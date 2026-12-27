import type { OllamaConnectionStatus } from '$lib/apis/ollama';

export const isOllamaUnavailable = (status: OllamaConnectionStatus | null): status is OllamaConnectionStatus =>
	!!status?.enabled && status.reachable < status.total;

export const ollamaOutageKey = (status: OllamaConnectionStatus | null): string =>
	isOllamaUnavailable(status)
		? `${status.total - status.reachable}/${status.total}:${[...(status.failed_ports ?? [])].sort((a, b) => a - b).join(',')}`
		: '';

export const describeOllamaOutage = (status: OllamaConnectionStatus, t: (key: string) => string): string => {
	const summary = status.reachable === 0
		? t('Ollama disconnected. Checking for reconnection...')
		: `${t('Ollama connections unavailable')}: ${status.total - status.reachable}/${status.total}`;
	const ports = status.failed_ports ?? [];
	return ports.length ? `${summary} · ${t(ports.length === 1 ? 'Port' : 'Ports')}: ${ports.join(', ')}` : summary;
};
