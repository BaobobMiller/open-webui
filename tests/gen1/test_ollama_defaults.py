import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from open_webui.utils.ollama_defaults import (
    OllamaDefaultProfiles, extract_environment_defaults, extract_options, normalize_version,
)

SOURCE = '''
type Options struct {
    Runner
    Temperature float32 `json:"temperature,omitempty"`
    NumPredict int `json:"num_predict,omitempty"`
    MinP float32 `json:"min_p,omitempty"`
    Stop []string `json:"stop,omitempty"`
}
type Runner struct {
    NumCtx int `json:"num_ctx,omitempty"`
    NumGPU int `json:"num_gpu,omitempty"`
    UseMMap *bool `json:"use_mmap,omitempty"`
    Ignored bool `json:"ignored,omitempty"` // Deprecated: This option is ignored
}
func DefaultOptions() Options {
    return Options{
        Temperature: 0.8, // comment with braces {}
        NumPredict: -1,
        Runner: Runner{NumCtx: int(envconfig.ContextLength()), NumGPU: -1, UseMMap: nil},
    }
}
'''
ENV = '''
var (
    ContextLength = Uint("OLLAMA_CONTEXT_LENGTH", 4096)
)
func KeepAlive() (keepAlive time.Duration) {
    keepAlive = 5 * time.Minute
    if s := Var("OLLAMA_KEEP_ALIVE"); s != "" { keepAlive = 0 }
    return keepAlive
}
'''


class ExtractTests(unittest.TestCase):
    def test_literals_zeros_unset_and_expressions(self):
        options = extract_options(SOURCE)
        self.assertEqual(options['temperature']['value'], 0.8)
        self.assertEqual(options['max_tokens']['value'], -1)
        self.assertEqual(options['min_p'], {'kind': 'literal', 'value': 0, 'implicit': True})
        self.assertEqual(options['stop']['kind'], 'unset')
        self.assertEqual(options['num_ctx']['kind'], 'expression')
        self.assertNotIn('value', options['num_ctx'])
        self.assertEqual(options['num_gpu']['value'], -1)
        self.assertTrue(options['num_gpu']['runner'])
        self.assertEqual(options['use_mmap']['kind'], 'unset')
        self.assertEqual(options['ignored']['kind'], 'ignored')

    def test_source_change_no_version_table(self):
        newer = SOURCE.replace('Temperature: 0.8', 'Temperature: 0.6')
        self.assertEqual(extract_options(newer)['temperature']['value'], 0.6)

    def test_unrecognized_code_is_not_executed_or_guessed(self):
        changed = SOURCE.replace('return Options{', 'x := 7; return Options{')
        with self.assertRaises(ValueError):
            extract_options(changed)
        changed = SOURCE.replace('Temperature: 0.8', 'Temperature: unknown()')
        self.assertEqual(extract_options(changed)['temperature']['kind'], 'expression')
        changed = SOURCE.replace('NumPredict: -1', 'Unknown: -1')
        with self.assertRaises(ValueError):
            extract_options(changed)

    def test_environment_fallback_is_not_effective_value(self):
        defaults = extract_environment_defaults(ENV, extract_options(SOURCE))
        self.assertEqual(defaults['num_ctx']['fallback'], 4096)
        self.assertEqual(defaults['keep_alive']['fallback'], '5m')
        self.assertNotIn('value', defaults['num_ctx'])
        self.assertNotIn('value', defaults['keep_alive'])

    def test_version_restriction(self):
        self.assertEqual(normalize_version('v0.13.5'), '0.13.5')
        self.assertEqual(normalize_version('0.13.5-rc1'), '0.13.5-rc1')
        for invalid in ('main', '../main', '0.13.5+custom', '0.1.2/foo', None):
            self.assertIsNone(normalize_version(invalid))


class ConfigStub:
    def __init__(self):
        self.values = {}

    async def get(self, key, default):
        return self.values.get(key, default)

    async def upsert(self, values):
        self.values.update(values)


class CacheTests(unittest.IsolatedAsyncioTestCase):
    async def test_cache_is_per_version_and_persistent(self):
        config = ConfigStub()
        cache = OllamaDefaultProfiles()

        async def fetch(session, version, path):
            if path == 'envconfig/config.go':
                return ENV.encode()
            return SOURCE.replace('Temperature: 0.8', 'Temperature: 0.6' if version == '1.2.4' else 'Temperature: 0.8').encode()

        with patch('open_webui.utils.ollama_defaults._fetch_source', side_effect=fetch) as loader:
            one, two = await asyncio.gather(cache.profile('1.2.3', config), cache.profile('1.2.3', config))
            self.assertEqual(one, two)
            self.assertEqual(loader.call_count, 2)
            self.assertEqual(one['options']['temperature']['value'], 0.8)
            new = await cache.profile('1.2.4', config)
            self.assertEqual(new['options']['temperature']['value'], 0.6)
            persisted = await OllamaDefaultProfiles().profile('1.2.3', config, offline=True)
            self.assertEqual(persisted, one)
            self.assertEqual(loader.call_count, 4)

    async def test_version_per_connection_and_refresh(self):
        cache = OllamaDefaultProfiles()
        read = AsyncMock(side_effect=[{'version': '1.2.3'}, {'version': '1.2.4'}, {'version': '1.2.5'}])
        self.assertEqual(await cache.version('a', read), '1.2.3')
        self.assertEqual(await cache.version('a', read), '1.2.3')
        self.assertEqual(await cache.version('b', read), '1.2.4')
        self.assertEqual(await cache.version('a', read, refresh=True), '1.2.5')

    async def test_failure_does_not_substitute_other_release_or_retry_continuously(self):
        cache = OllamaDefaultProfiles()
        config = ConfigStub()
        with patch('open_webui.utils.ollama_defaults._fetch_source', side_effect=ValueError('unavailable')) as loader:
            for _ in range(2):
                result = await cache.profile('1.2.3', config)
                self.assertEqual(result['status'], 'unavailable')
                self.assertEqual(result['options'], {})
            self.assertEqual(loader.call_count, 1)
            self.assertEqual((await cache.profile('1.2.4', config, offline=True))['status'], 'unavailable')
            self.assertEqual(loader.call_count, 1)
            self.assertEqual(config.values, {})
