<!-- Browser regression fixture only: real application components and stores, no replacement UI. -->
<script lang="ts">
  import { onMount, setContext, tick } from 'svelte';
  import { writable } from 'svelte/store';
  import { config, settings, user, showChangelog } from '$lib/stores';
  import { WEBUI_VERSION } from '$lib/constants';
  import Modal from '$lib/components/common/Modal.svelte';
  import ChangelogModal from '$lib/components/ChangelogModal.svelte';
  import ApplicationVersionEntry from '$lib/components/common/ApplicationVersionEntry.svelte';

  setContext('i18n', writable({ t: (key: string) => key }));
  const query = new URLSearchParams(location.search);
  const startup = query.get('startup') === '1';
  config.set({ version: WEBUI_VERSION, features: { enable_version_update_check: false } } as any);
  user.set({ id: 'regression-account', role: 'admin' } as any);
  settings.set({ version: query.has('seen') ? WEBUI_VERSION : 'previous', showChangelog: !query.has('disabled') } as any);
  localStorage.token = 'regression-fixture';
  let settingsOpen = false;
  onMount(async () => {
    await tick();
    if (startup && $user?.role === 'admin' && ($settings?.showChangelog ?? true) &&
      $config?.version && $settings?.version !== $config.version) showChangelog.set(true);
  });
</script>
<button type="button" data-testid="open-settings" on:click={() => (settingsOpen = true)}>Open settings fixture</button>
<Modal show={settingsOpen} onRequestClose={() => (settingsOpen = false)} ariaLabel="Settings fixture" size="lg">
  <div class="p-4" data-testid="personal-about">
    <ApplicationVersionEntry label="Open WebUI version" seeWhatsNewLabel="See what's new" checkUpdatesLabel="Check for updates" />
  </div>
  <div class="p-4" data-testid="admin-general">
    <ApplicationVersionEntry label="Open WebUI version" seeWhatsNewLabel="See what's new" checkUpdatesLabel="Check for updates" />
  </div>
  <button type="button" on:click={() => (settingsOpen = false)}>Close settings fixture</button>
</Modal>
<ChangelogModal />
